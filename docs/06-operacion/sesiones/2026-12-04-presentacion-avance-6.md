---
title: "Sesión 2026-12-04 · Presentación del Avance 6"
type: informe
tags: [operacion, sesion, entrega]
estado: vigente
actualizado: 2026-12-04
---

# Sesión 2026-12-04 · Presentación del Avance 6

Joseph pidió una presentación para sustentar el Avance 6 que sirviera también de cierre del
proyecto, basada en la [presentación final](../../entregas/presentacion-final/Acopio%20-%20Presentación.html).
Quedó una de 14 láminas en
[presentacion-avance-6](../../entregas/presentacion-avance-6/Acopio%20-%20Sustentación%20Avance%206.html).

## Qué cambió

| PR o commit | Qué trae |
|---|---|
| PR de la rama `docs/presentacion-avance-6` | La presentación, sus láminas, el script que la arma y los índices al día |

- `laminas.html` tiene las 14 láminas, sus estilos y lo que dice Copi en cada una.
  `armar-presentacion.py` las pone sobre el HTML de la presentación final, del que reutiliza
  la fuente Inter, las capturas, el paisaje, a Copi, la barra de láminas y el manejo por
  teclado. Las imágenes nuevas van incrustadas: el gráfico del codo, la captura del run de
  `entrega.yml`, cuatro capturas de la Review y los diagramas de componentes y de despliegue.
- Son 14 láminas porque el paisaje de la original tiene un objeto por parada. El script se
  detiene si las láminas, los globos de Copi y las paradas no coinciden, si una lámina nombra
  una imagen que no declara o si aparece una raya larga o media en el texto.
- Las cifras salen del [informe del Avance 6](../../entregas/avance-6-sprint-3/avance-06-sprint3.md)
  y de su carpeta de evidencia; ninguna es nueva.
- A pedido de Joseph, todos los textos de las láminas y de Copi pasaron por humanizer. Además de
  pulir la redacción, se corrigieron dos datos: un hallazgo de usabilidad dice ahora que los
  botones inactivos no indican qué falta, y la lámina 8 dice, como el
  [informe de la entrega](2026-11-29-entrega-v1-0-0.md), que la 1.0.0 pasó después de destrabar
  dos bloqueos de Cloudflare.
- Índices al día: [entregas](../../entregas/README.md), fila 19 del
  [plan de acción](../../05-planes/plan-de-accion.md) y este informe.

## Pruebas

- Las 14 láminas se revisaron en Chromium a 1920 × 1080, servidas desde un servidor local
  en el puerto 8765, que se cerró al terminar. En la primera pasada había texto bajo Copi
  (láminas 3, 8 y 9), títulos cortados por los diagramas (9 y 10), una leyenda sobre el
  paisaje (8, 10 y 12), la tarjeta de hallazgos tapando el edificio (7) y un JSON que se salía
  de su tarjeta (13). Se corrigieron y se volvieron a revisar.
- Navegación: la flecha derecha pasa de la lámina 10 a la 11 y avanza los cuatro pasos de la
  Review; la barra lleva a la 14, Inicio vuelve a la 1 y la flecha izquierda en la 1 no hace
  nada. Las 14 paradas de la barra existen, ninguna imagen quedó rota y la consola no mostró
  errores ni avisos.
- Contraste de los colores nuevos con el script de antislop, calibrado antes con negro sobre
  blanco (21:1) y #777 sobre blanco (falla con 4,48:1): el verde claro sobre el verde oscuro
  da 7,74:1, el cartón sobre el verde oscuro 5,75:1 y el gris sobre el fondo gris 7,82:1.
- Las comprobaciones del script se probaron con un caso bueno y tres malos (una imagen sin
  declarar, una raya y una lámina de menos); los tres malos lo detienen.
- No se probó proyectada ni en otro navegador.

## Decisiones

Joseph decidió en la sesión:

- Que el Daily y la retrospectiva muestren solo sus aportes, y que la lámina diga que el
  resto del equipo no los complementó.
- El alcance: el Sprint 3 y, al final, una lámina de cierre del proyecto con lo que sigue.
- Aplicar antislop durante el trabajo.

## Errores y correcciones

Los choques de la primera pasada, listados en «Pruebas». Una vez el navegador mostró una
versión vieja de la caché; se recargó forzando la descarga antes de seguir.

## Pendiente

- El Daily de Brayan, Alejandra y Michael, y la retrospectiva con el equipo
  ([Avance 6, «Lo que falta»](../../entregas/avance-6-sprint-3/avance-06-sprint3.md#lo-que-falta)).
  Si se llenan, se cambia la lámina 12 en `laminas.html` y se vuelve a correr el script.
- La prueba con personas reales
  ([P-099](../../01-requerimientos/pendientes.md#p-099--la-usabilidad-del-avance-6-se-evalúa-con-agentes-de-ia))
  y los hallazgos de usabilidad
  ([P-100](../../01-requerimientos/pendientes.md#p-100--hallazgos-de-usabilidad-de-los-recorridos-con-agentes)).
- El ensayo y la sustentación (fila 19 del [plan de acción](../../05-planes/plan-de-accion.md),
  [#52](https://github.com/Proyecto-IngSoftware/acopio/issues/52)).

## Depende de Joseph

- Ensayar con la presentación: flechas o espacio para avanzar, F para pantalla completa,
  P para pausar a Copi y C para el recuadro de la cámara.
