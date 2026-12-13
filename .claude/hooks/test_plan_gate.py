#!/usr/bin/env python3
"""Pruebas del control de entrega por plan.
Uso, desde la raíz del repo: python3 -I .claude/hooks/test_plan_gate.py"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HOOK = Path(__file__).with_name("plan_gate.py")
RAMA = "claude/prueba-x"


def preparar(d, plan, rama=RAMA, worktree=False):
    git = Path(d, ".git")
    if worktree:
        real = Path(d, "gitreal")
        real.mkdir()
        git.write_text("gitdir: gitreal\n", encoding="utf-8")
        git = real
    else:
        git.mkdir()
    git.joinpath("HEAD").write_text(f"ref: refs/heads/{rama}\n" if rama else "0123abcd\n",
                                    encoding="utf-8")
    if plan is not None:
        ruta = Path(d, "planes", *RAMA.split("/")[:-1], RAMA.split("/")[-1] + ".md")
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(plan, encoding="utf-8")


def correr(plan=None, entrada=None, env_extra=None, rama=RAMA, worktree=False, crudo=None):
    with tempfile.TemporaryDirectory() as d:
        preparar(d, plan, rama, worktree)
        env = {k: v for k, v in os.environ.items()
               if k not in ("CI", "GITHUB_ACTIONS", "PLAN_GATE_OFF")}
        env["CLAUDE_PROJECT_DIR"] = d
        env.update(env_extra or {})
        datos = crudo if crudo is not None else json.dumps(
            entrada if entrada is not None else {"stop_hook_active": False})
        r = subprocess.run([sys.executable, "-I", str(HOOK)], input=datos, text=True,
                           capture_output=True, env=env, timeout=10)
        return r.returncode, r.stderr


ACTIVO = "# Plan\nEstado: ACTIVO\n\n- [x] hecho\n- [ ] Escribir la guía\n"


class Pruebas(unittest.TestCase):
    def test_sin_plan_deja_parar(self):
        self.assertEqual(correr(None)[0], 0)

    def test_pausado_deja_parar(self):
        self.assertEqual(correr(ACTIVO.replace("ACTIVO", "PAUSADO"))[0], 0)

    def test_activo_con_casilla_bloquea_y_nombra_la_siguiente(self):
        codigo, err = correr(ACTIVO)
        self.assertEqual(codigo, 2)
        self.assertIn("Escribir la guía", err)
        self.assertIn("planes/claude/prueba-x.md", err)

    def test_estado_en_negrita(self):
        self.assertEqual(correr(ACTIVO.replace("Estado: ACTIVO", "**Estado:** ACTIVO"))[0], 2)

    def test_todo_marcado_deja_parar(self):
        self.assertEqual(correr("Estado: ACTIVO\n- [x] a\n- [x] b\n")[0], 0)

    def test_casilla_que_espera_aprobacion_deja_parar(self):
        plan = "Estado: ACTIVO\n- [ ] Fusionar el PR (espera A-20261213-0915)\n"
        self.assertEqual(correr(plan)[0], 0)

    def test_espera_mas_otra_hacible_bloquea(self):
        plan = "Estado: ACTIVO\n- [ ] Fusionar (espera A-20261213-0915)\n- [ ] Probar\n"
        codigo, err = correr(plan)
        self.assertEqual(codigo, 2)
        self.assertIn("Probar", err)

    def test_otra_rama_no_ve_el_plan_ajeno(self):
        self.assertEqual(correr(ACTIVO, rama="claude-b/otra-cosa")[0], 0)

    def test_en_main_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, rama="main")[0], 0)

    def test_head_suelto_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, rama="")[0], 0)

    def test_worktree_lee_la_rama(self):
        self.assertEqual(correr(ACTIVO, worktree=True)[0], 2)

    def test_segunda_vez_no_bloquea_nunca_bucle(self):
        self.assertEqual(correr(ACTIVO, {"stop_hook_active": True})[0], 0)

    def test_en_ci_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, env_extra={"GITHUB_ACTIONS": "true"})[0], 0)

    def test_apagado_por_entorno(self):
        self.assertEqual(correr(ACTIVO, env_extra={"PLAN_GATE_OFF": "1"})[0], 0)

    def test_entrada_basura_o_vacia_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, crudo="{no json")[0], 0)
        self.assertEqual(correr(ACTIVO, crudo="")[0], 0)

    def test_stop_hook_active_como_texto_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, {"stop_hook_active": "true"})[0], 0)

    def test_ci_uno_no_bloquea(self):
        self.assertEqual(correr(ACTIVO, env_extra={"CI": "1"})[0], 0)

    def test_crlf_bom_y_texto_tras_estado(self):
        plan = "\ufeffEstado: ACTIVO (desde el 13/12)\r\n- [ ] Seguir\r\n"
        self.assertEqual(correr(plan)[0], 2)

    def test_estado_en_lista_o_titulo(self):
        self.assertEqual(correr(ACTIVO.replace("Estado: ACTIVO", "- Estado: ACTIVO"))[0], 2)
        self.assertEqual(correr(ACTIVO.replace("Estado: ACTIVO", "## Estado: ACTIVO"))[0], 2)

    def test_otra_palabra_no_es_estado(self):
        plan = "Estados posibles: ACTIVO o PAUSADO\nEstado: PAUSADO\n- [ ] x\n"
        self.assertEqual(correr(plan)[0], 0)

    def test_pausado_antes_que_activo_manda_el_primero(self):
        self.assertEqual(correr("Estado: PAUSADO\nEstado: ACTIVO\n- [ ] x\n")[0], 0)

    def test_casillas_en_bloque_de_codigo_no_cuentan(self):
        plan = "Estado: ACTIVO\n- [x] real\n```\n- [ ] ejemplo\n```\n"
        self.assertEqual(correr(plan)[0], 0)

    def test_rama_con_salto_de_carpeta_no_se_lee(self):
        self.assertEqual(correr(ACTIVO, rama="claude/../../x")[0], 0)

    def test_enlace_fuera_de_planes_no_se_lee(self):
        with tempfile.TemporaryDirectory() as fuera, tempfile.TemporaryDirectory() as d:
            Path(fuera, "x.md").write_text(ACTIVO, encoding="utf-8")
            preparar(d, None)
            ruta = Path(d, "planes", "claude", "prueba-x.md")
            ruta.parent.mkdir(parents=True)
            ruta.symlink_to(Path(fuera, "x.md"))
            env = {k: v for k, v in os.environ.items()
                   if k not in ("CI", "GITHUB_ACTIONS", "PLAN_GATE_OFF")}
            env["CLAUDE_PROJECT_DIR"] = d
            r = subprocess.run([sys.executable, "-I", str(HOOK)], input="{}",
                               text=True, capture_output=True, env=env, timeout=10)
            self.assertEqual(r.returncode, 0)

    def test_sin_variable_usa_cwd_y_sube_a_la_raiz(self):
        with tempfile.TemporaryDirectory() as d:
            preparar(d, ACTIVO)
            sub = Path(d, "docs")
            sub.mkdir()
            env = {k: v for k, v in os.environ.items()
                   if k not in ("CI", "GITHUB_ACTIONS", "PLAN_GATE_OFF", "CLAUDE_PROJECT_DIR")}
            r = subprocess.run([sys.executable, "-I", str(HOOK)],
                               input=json.dumps({"cwd": str(sub)}), text=True,
                               capture_output=True, env=env, timeout=10)
            self.assertEqual(r.returncode, 2)

    def test_error_interno_falla_abierto(self):
        sys.path.insert(0, str(HOOK.parent))
        import importlib, io
        modulo = importlib.import_module("plan_gate")
        original = modulo.evaluar
        modulo.evaluar = lambda *a, **k: 1 / 0
        entrada = sys.stdin
        try:
            sys.stdin = io.StringIO("{}")
            with self.assertRaises(SystemExit) as fin:
                modulo.main()
            self.assertEqual(fin.exception.code, 0)
        finally:
            modulo.evaluar = original
            sys.stdin = entrada

    def test_plan_ilegible_falla_abierto(self):
        with tempfile.TemporaryDirectory() as d:
            preparar(d, None)
            Path(d, "planes", "claude", "prueba-x.md").mkdir(parents=True)  # carpeta, no archivo
            env = {k: v for k, v in os.environ.items()
                   if k not in ("CI", "GITHUB_ACTIONS", "PLAN_GATE_OFF")}
            env["CLAUDE_PROJECT_DIR"] = d
            r = subprocess.run([sys.executable, "-I", str(HOOK)], input="{}",
                               text=True, capture_output=True, env=env, timeout=10)
            self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
