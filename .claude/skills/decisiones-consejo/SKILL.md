---
name: "decisiones-consejo"
description: "OBLIGATORIA (AC-108). Úsala ANTES de toda decisión importante: ofertar o no en un remate, gastar dinero, elegir entre dos o más caminos, qué construir y cómo (arquitectura, cambio de plan, borrar o rehacer algo), o recomendar algo a Reynaldo que cueste dinero o tiempo. Convoca un consejo con voces en desacuerdo, un pre-mortem y un abogado del diablo, y deja el resultado escrito."
---

# Decisiones con consejo, pre-mortem y abogado del diablo

**Skill base vigente: `ecc:council`** (Everything Claude Code, licencia MIT, instalado en la Mac y en la nube).
Para cambiar de skill base, edita SOLO esta línea; la regla de `CLAUDE.md` no cambia. Elegida el 13/12/2026 porque acertó igual que «Decision Council» en el remate 26327 y se acercó más al criterio de Reynaldo en 26093 y 26162 (informe: `remates-peru-conocimiento`, borrador #8).

## Cuándo es obligatoria

- Remates: ofertar o no, precio tope, levantar o mantener un veto, aceptar un riesgo registral o procesal.
- Dinero: cualquier gasto, compra, suscripción o modelo de pago.
- Construcción: qué construir primero, cómo (arquitectura, librería, servicio), cambiar de plan, rehacer o borrar algo que ya funciona.
- Toda recomendación a Reynaldo con dos o más caminos creíbles.

No hace falta para preguntas de hecho, tareas obvias ni correcciones pequeñas que se deshacen en un minuto.

## Cómo se hace

1. **Pregunta en una línea.** Qué se decide, qué límites importan (dinero, plazo, permisos de Reynaldo) y qué cuenta como éxito.
2. **Consejo.** Usa la skill base (`ecc:council`): tu postura primero, luego Escéptico, Pragmático y Crítico como subagentes separados que reciben solo la pregunta y el contexto mínimo (así no se contagian de tu opinión).
3. **Pre-mortem (obligatorio aunque la skill base no lo pida).** «Imagina que pasaron seis meses y la decisión salió mal. ¿Por qué falló?» Lista las 3 causas más probables, cada una con su señal temprana y cómo evitarla.
4. **Abogado del diablo (obligatorio).** Un subagente aparte da el mejor argumento contra la opción ganadora y la alternativa más barata. Respóndele con evidencia o cede.
5. **Veredicto.** Una recomendación, con lo que cuesta, el riesgo principal y el desacuerdo que queda (no se esconde).
6. **Escribe el resultado** en el informe, la ficha del remate o el PR, con el formato de abajo, y pásalo por la skill `lenguaje-sencillo` antes de que lo lea Reynaldo.

Si `ecc:council` no está instalado o no carga, haz los pasos 2 a 4 tú mismo con subagentes (o, sin subagentes, por escrito y por separado, en ese orden) y dilo en el informe: «Plugins: ecc:council no cargó; consejo hecho a mano».

## Formato del resultado

```
Decisión: <pregunta en una línea>
Recomendación: <una frase>
Consejo: Escéptico <postura> · Pragmático <postura> · Crítico <postura>
Pre-mortem: 1) <causa> — señal: <…> — evitar: <…>; 2) …; 3) …
Abogado del diablo: <mejor argumento en contra> → <respuesta o concesión>
Desacuerdo que queda: <…>
Confirmado / Probable / Sin verificar: <qué es qué>
```

## Límites (no cambian con esta skill)

- La decisión final es de Reynaldo. El consejo recomienda; no puja, no paga, no fusiona a `main`, no toca secretos ni permisos.
- En el comité de Remates Perú, el consejo no reemplaza los vetos de los especialistas ni el semáforo: los complementa.
