# Trabajo continuo — reglas comunes a todos los repositorios

Aprobado por el propietario el 13/12/2026 (chat principal: «implementalas»). Igual en todos sus repositorios. Complementa `PROTOCOLO_EJECUCION_CONTINUA.md` (ciclo, tope de cinco intentos por bloqueo, parada real) y la memoria persistente (`docs/TRASPASO.md` o su equivalente). No cambia permisos, gasto, fusiones, vetos ni firmas.

Objetivo: que una sesión de Claude Code (nube o Mac) no se quede quieta esperando «continúa». Avanza su plan casilla por casilla y solo se detiene para pedir un sí, con la pregunta ya escrita y una recomendación.

## 1. Qué se puede hacer sin preguntar y qué no

**Sin preguntar:** leer e investigar; crear una rama de trabajo propia (`claude/…`, `claude-b/…`) y trabajar en ella; editar documentos y código en esa rama; correr pruebas y verificaciones locales gratuitas; commit y push a esa rama; abrir PR en borrador y comentar en los propios; escribir en su plan (`planes/<rama>.md`), en `APROBACIONES.md` y en el traspaso.

**Siempre con el sí del propietario:** fusionar a `main` o escribir en `main`; producción y despliegues; gastar dinero o usar servicios o APIs de pago (Codex Cloud, corridas con costo, tiendas, anuncios); secretos, tokens, claves y permisos; `.github/workflows/`; `autorizados*.txt`; borrar ramas, archivos o datos que no son de la sesión; pujas, compras, mensajes o publicaciones hacia fuera; cualquier cosa que no se pueda deshacer. Las reglas propias de cada repositorio que sean más estrictas mandan.

## 2. El plan con casillas (uno por rama)

Cada sesión guarda su plan en `planes/<rama>.md`: la rama `claude/agenda-v2` usa `planes/claude/agenda-v2.md`. Así dos sesiones en ramas distintas nunca se empujan con el plan de la otra, y los planes no chocan al fusionar. En `main` no se trabaja ningún plan.

Formato:

```
# Plan · <título corto>
Estado: ACTIVO
Aprobado: 2026-12-13 por el propietario (dónde: chat principal / PR #… / A-20261213-0420)
Objetivo: <una línea>

- [x] Paso hecho · evidencia: <prueba, commit o enlace>
- [ ] Paso siguiente
- [ ] Paso que necesita un sí (espera A-20261213-0420)
```

- `Estado:` va en las primeras líneas y vale `ACTIVO`, `PAUSADO` o `TERMINADO`. Solo es `ACTIVO` cuando el propietario aprobó ese plan; por defecto `PAUSADO`.
- Una casilla por acción verificable. Al marcarla `[x]`, se anota la evidencia.
- Una casilla que necesita un sí lleva al final `(espera A-AAAAMMDD-HHMM)` con el identificador de su entrada en `APROBACIONES.md`.

## 3. Regla del siguiente paso

1. Avanza el plan con `superpowers:executing-plans`.
2. Antes de marcar una casilla o decir «listo», `superpowers:verification-before-completion`, con la salida real de las pruebas.
3. Marcada una casilla, empieza la siguiente en el mismo turno. No esperes «continúa» ni escribas solo para decir que esperas.
4. Si la casilla necesita un sí (lista del punto 1): escribe la entrada en `APROBACIONES.md`, marca la casilla `(espera A-…)`, deja el traspaso al día y sigue con las casillas que no dependen de ella.
5. Para solo cuando todas las casillas abiertas esperan un sí, o por una parada real del protocolo (cinco intentos sin avance, orden del propietario, falta de recursos). Al terminar todo: `Estado: TERMINADO`.

## 4. Control de entrega (hook Stop)

`.claude/hooks/plan_gate.py`, adaptado del patrón `ecc:delivery-gate` de Everything Claude Code (el original de ECC revisa bibliotecas de aprendizaje y disco, no planes; este conserva su forma: comprobaciones deterministas, solo biblioteca estándar, bloqueo como máximo una vez).

- Si la sesión intenta terminar con su plan `ACTIVO` y casillas que no esperan un sí, la devuelve una vez a la siguiente casilla.
- Deja terminar siempre que: no hay plan para la rama, la rama es `main`, el plan no está `ACTIVO`, todo está marcado o en espera, ya bloqueó una vez seguida (`stop_hook_active`), corre en GitHub Actions o CI, `PLAN_GATE_OFF=1`, o falla cualquier cosa (falla abierta).
- No usa red ni APIs ni ejecuta git. Pruebas: `python3 -I .claude/hooks/test_plan_gate.py`.
- Se activa con `.claude/settings.json` (hook `Stop`). En los repositorios donde activarlo puede tocar corridas protegidas, queda pendiente de aprobación (ver su `APROBACIONES.md`).

## 5. `APROBACIONES.md` — formato fijo

Lo lee el resumen de las 6:00 y de las 18:00 (hora de Lima) para preguntar al propietario una por una, con su recomendación. El formato es idéntico en todos los repositorios; no se cambia sin acuerdo.

- Nada privado en las preguntas (montos personales, nombres de terceros, datos de remates concretos): basta con remitir a un archivo o PR privado. En un repositorio público esto es obligatorio.
- Archivo en la raíz. Entradas nuevas arriba, bajo la línea `## Entradas`. No se borra nada: solo cambia el estado.
- Encabezado de cada entrada, exacto: `### A-AAAAMMDD-HHMM · <estado>` (hora de Lima; estado: `pendiente`, `respondida` o `anulada`).
- Campos, uno por línea, en este orden, cada uno con `- Campo: valor`:
  - `Fecha`: AAAA-MM-DD HH:MM (Lima)
  - `Pide`: quién pregunta · rama · PR (si hay)
  - `Pregunta`: una sola, que se pueda contestar eligiendo
  - `Opción 1`, `Opción 2` (hasta `Opción 4`): qué pasa con cada una
  - `Recomendación`: `Opción N`, porque … (una línea)
  - `Si no responde`: qué queda parado y qué sigue avanzando
  - `Respuesta`: vacío mientras está pendiente; luego `AAAA-MM-DD HH:MM · Opción N · <quién respondió y por dónde>`

Ejemplo:

```
### A-20261213-0420 · pendiente
- Fecha: 2026-12-13 04:20 (Lima)
- Pide: Claude (nube) · claude/memoria-persistente-20261213 · PR #106
- Pregunta: ¿Fusiono a main el borrador de memoria persistente y trabajo continuo?
- Opción 1: Sí, fusionar el PR #106.
- Opción 2: No por ahora; queda en borrador.
- Recomendación: Opción 1, porque solo añade documentos y un control que no gasta ni toca la aplicación.
- Si no responde: nada se fusiona; las sesiones siguen con lo que no depende de esto.
- Respuesta:
```

**Dónde lo lee el resumen:** en `main` y en la rama de cada PR abierto del repositorio (una entrada nueva vive en la rama de quien pregunta hasta que se fusiona). Junta las entradas `pendiente`, sin repetir el mismo identificador.

**Dónde se anota la respuesta:** en la rama indicada en `Pide`: el estado pasa a `respondida` y se llena `Respuesta`. Si esa rama ya se fusionó, en una rama `claude/aprobaciones-AAAAMMDD` con PR en borrador. La sesión que preguntó lee la respuesta al retomar, quita el `(espera …)` de la casilla y sigue.
