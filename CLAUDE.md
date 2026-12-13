@AGENTS.md

## Memoria persistente (añadido 2026-12-13, a pedido del propietario)
Para que ninguna sesión, en la nube o en la Mac, pierda el hilo en chats largos o nuevos:
- **Al empezar:** lee este archivo y la entrada más reciente de `docs/TRASPASO.md`. Esa entrada manda sobre lo que recuerdes del chat; comprueba en GitHub lo que vayas a dar por hecho.
- **Durante:** tras cada hito, cuando la conversación ya sea larga y siempre antes de un compactado (`/compact` o automático), añade una entrada al traspaso y haz commit en tu rama. Lo que queda solo en el chat se pierde.
- **Al terminar:** deja la última entrada: qué cambió, qué sigue, qué espera al propietario, ramas y PR abiertos.
- Reglas y decisiones permanentes: `AGENTS.md`, `PROTOCOLO_EJECUCION_CONTINUA.md` y `README.md`. El traspaso no las sustituye; solo apunta a ellas.
- Nunca guardes secretos, tokens, claves, datos personales ni conversaciones literales.

## Trabajo continuo (añadido 2026-12-13, a pedido del propietario)
Para que la sesión no se estanque y siga hasta terminar. Formatos y detalle: `docs/TRABAJO_CONTINUO.md`. Complementa `PROTOCOLO_EJECUCION_CONTINUA.md` (tope de cinco intentos por bloqueo).
- **Sin preguntar:** leer e investigar; trabajar en tu rama (`claude/…`); editar documentos y código en ella; pruebas locales gratuitas; commit y push a tu rama; PR en borrador; escribir tu plan (`planes/<rama>.md`), `APROBACIONES.md` y el traspaso.
- **Siempre con el sí del propietario:** fusionar o escribir en `main`; producción; gastar o usar APIs y servicios de pago; secretos, tokens y permisos; `.github/workflows/`; `autorizados*.txt`; borrar lo que no es tuyo; pujas, compras, mensajes o publicaciones hacia fuera; nada irreversible.
- **Siguiente paso:** con un plan aprobado (`Estado: ACTIVO`), avánzalo con `superpowers:executing-plans`; antes de marcar `[x]` o decir «listo», `superpowers:verification-before-completion` con evidencia; marcada una casilla, empieza la siguiente sin esperar «continúa». Si una casilla necesita un sí: entrada en `APROBACIONES.md` (pregunta, opciones, recomendación con motivo), `(espera A-…)` en la casilla, y sigue con las demás. Para solo cuando todo lo abierto espera un sí o por parada real del protocolo.
- **Control de entrega:** `.claude/hooks/plan_gate.py` está incluido pero NO activado aquí, por decisión del propietario (`APROBACIONES.md`, A-20261213-0421, opción 2): las sesiones siguen solo las reglas escritas.
