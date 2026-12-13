#!/usr/bin/env python3
"""Control de entrega por plan (hook Stop de Claude Code).

Adaptación del patrón ecc:delivery-gate (Everything Claude Code): solo
comprobaciones deterministas, solo biblioteca estándar, sin red ni APIs.

Impide que la sesión se detenga mientras el plan activo de SU rama tenga
casillas abiertas que se pueden hacer sin el sí del propietario. El plan de
la rama `claude/x` vive en `planes/claude/x.md` (así dos sesiones en ramas
distintas nunca se empujan con el plan de la otra). Deja parar cuando:
  - la sesión está en main/master, sin rama, o su plan no existe;
  - la línea «Estado:» del plan no dice ACTIVO;
  - no quedan casillas «- [ ]», o todas las abiertas dicen «espera A-…»
    (es decir, esperan una entrada de APROBACIONES.md);
  - Claude ya siguió una vez por este hook (stop_hook_active), o la entrada
    no se puede leer: nunca bucle;
  - corre en CI / GitHub Actions (no alarga corridas que puedan costar);
  - PLAN_GATE_OFF=1 en el entorno (receptores automáticos);
  - cualquier error inesperado (falla abierta: nunca atrapa la sesión).

Salida 2 = bloquea una vez y le dice a Claude cuál es la siguiente casilla.
Detalle: docs/TRABAJO_CONTINUO.md. Pruebas: test_plan_gate.py (al lado).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

CASILLA_ABIERTA = re.compile(r"^\s*[-*]\s+\[ \]\s+(.*\S)\s*$")
ESPERA = re.compile(r"espera\s+A-\d{8}-\d{4}", re.IGNORECASE)
ESTADO = re.compile(r"^\s*(?:[-*#>]+\s*)?\**Estado\**\s*:\s*\**\s*([A-ZÁÉÍÓÚ_]+)\b",
                    re.IGNORECASE)
CERCO = re.compile(r"^\s*(```|~~~)")
MAX_BYTES = 1_000_000


def _permitir() -> None:
    sys.exit(0)


RAMAS_SIN_PLAN = {"main", "master"}


def _leer(ruta: Path, limite: int = MAX_BYTES) -> str:
    if ruta.stat().st_size > limite:
        raise ValueError("archivo demasiado grande")
    return ruta.read_text(encoding="utf-8-sig", errors="replace")


def buscar_raiz(inicio: Path) -> Path:
    for carpeta in (inicio, *inicio.parents):
        if (carpeta / ".git").exists():
            return carpeta
    return inicio


def rama_actual(raiz: Path) -> str:
    """Lee la rama de .git/HEAD sin ejecutar git. '' si no hay rama."""
    git = raiz / ".git"
    if git.is_file():  # worktree: «gitdir: <ruta>»
        linea = _leer(git, 4096).strip()
        if not linea.startswith("gitdir:"):
            return ""
        git = (raiz / linea[len("gitdir:"):].strip()).resolve()
    head = git / "HEAD"
    if not head.is_file():
        return ""
    contenido = _leer(head, 4096).strip()
    prefijo = "ref: refs/heads/"
    return contenido[len(prefijo):] if contenido.startswith(prefijo) else ""


def ruta_plan(raiz: Path, rama: str) -> Path | None:
    partes = rama.split("/")
    if (not rama or rama in RAMAS_SIN_PLAN
            or any(p in ("", ".", "..") or "\\" in p or ":" in p for p in partes)):
        return None
    plan = raiz.joinpath("planes", *partes[:-1], partes[-1] + ".md")
    base = (raiz / "planes").resolve()
    destino = plan.resolve()
    if base not in destino.parents:  # enlaces simbólicos fuera de planes/: no se leen
        return None
    return plan


def evaluar(raiz: Path, rama: str | None = None) -> tuple[int, str]:
    """Devuelve (código, mensaje). Código 2 = bloquear; 0 = dejar parar."""
    rama = rama_actual(raiz) if rama is None else rama
    plan = ruta_plan(raiz, rama)
    if plan is None or not plan.is_file():
        return 0, ""
    texto, dentro = [], False
    for linea in _leer(plan).splitlines():  # se ignora lo que está en bloques ```
        if CERCO.match(linea):
            dentro = not dentro
        elif not dentro:
            texto.append(linea)
    estado = ""
    for linea in texto:
        m = ESTADO.match(linea)
        if m:
            estado = m.group(1).upper()
            break
    if estado != "ACTIVO":
        return 0, ""
    abiertas = [m.group(1) for m in map(CASILLA_ABIERTA.match, texto) if m]
    hacibles = [c for c in abiertas if not ESPERA.search(c)]
    if not hacibles:
        return 0, ""
    return 2, (
        f"Tu plan ({plan.relative_to(raiz)}) está ACTIVO y quedan {len(hacibles)} casilla(s) que no esperan "
        f"al propietario. Siguiente: «{hacibles[0][:160]}». Continúa con "
        "superpowers:executing-plans y verifica con "
        "superpowers:verification-before-completion antes de marcarla [x]. "
        "Si esa casilla necesita el sí del propietario, escribe la entrada en "
        "APROBACIONES.md, añade «(espera A-AAAAMMDD-HHMM)» a la casilla y sigue "
        "con las demás. Si el plan terminó o el propietario lo pausó, cambia "
        "«Estado:» a TERMINADO o PAUSADO."
    )


def main() -> None:
    try:
        if (os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS")
                or os.environ.get("PLAN_GATE_OFF") == "1"):
            _permitir()
        crudo = sys.stdin.read()
        try:
            datos = json.loads(crudo)
        except ValueError:
            _permitir()  # sin datos legibles no se ve stop_hook_active: no bloquear
        if not isinstance(datos, dict) or datos.get("stop_hook_active"):
            _permitir()
        raiz = buscar_raiz(Path(os.environ.get("CLAUDE_PROJECT_DIR")
                                or datos.get("cwd") or os.getcwd()))
        codigo, mensaje = evaluar(raiz)
    except SystemExit:
        raise
    except Exception:  # falla abierta: un error del hook nunca atrapa la sesión
        _permitir()
    if codigo == 2:
        print(mensaje, file=sys.stderr)
        sys.exit(2)
    _permitir()


if __name__ == "__main__":
    main()
