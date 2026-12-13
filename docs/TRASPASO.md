# Traspaso entre sesiones — Remates Perú — ejecutor

Cuaderno de relevo. Toda sesión (Claude en la nube, Claude Code en la Mac, ChatGPT/Codex) **lee la entrada más reciente al empezar** y **añade una al terminar, tras cada hito y antes de un compactado**. Las entradas nuevas van ARRIBA de las anteriores.
Rótulos: V = verificado en GitHub o con prueba · R = reportado por un documento o el chat · NV = no verificado.
Máximo unas 15 líneas por entrada. Cuando el archivo pase de unos 12 KB, mueve las entradas antiguas a `docs/historial/TRASPASO_HASTA_AAAAMMDD.md`.
Nunca: secretos, tokens, claves, datos personales ni conversaciones literales.

## Plantilla
```
### AAAA-MM-DD HH:MM (Lima) · quién (Claude A / Claude B / Code Mac / ChatGPT)
- Hecho:
- En curso (rama / PR):
- Siguiente paso:
- Espera al propietario:
- Ojo / no tocar:
```

## Entradas

### 2026-12-13 · Claude (nube) · entrada inicial
- Estado de `main`: último commit del 2026-12-01 (V, 13/12).
- PR abiertos: 1, el #4, que no es de esta sesión (V, 13/12).
- Este repositorio es PÚBLICO: aquí no se anota nada privado del proyecto; el estado detallado vive en los repositorios privados.
- Ojo: no tocar `autorizados*.txt`, flujos, firmas ni límites del ejecutor.
