---
title: "Sesión 2026-11-30 · Cierre del Sprint 3: tablero, auditoría de diseño y aviso de giro"
type: informe
tags: [operacion, sesion]
estado: vigente
actualizado: 2026-11-30
---

# Sesión 2026-11-30 · Cierre del Sprint 3: tablero, auditoría de diseño y aviso de giro

Joseph pidió cerrar lo pendiente del Sprint 3 que se pudiera validar: el tablero del Project,
una auditoría de diseño de la web con sus arreglos y un aviso que bloquee la app con el teléfono
en horizontal. Las tres cosas quedaron hechas y probadas. Siguen abiertas las que dependen de
personas: la reunión de seguimiento y la prueba de usabilidad.

## Qué cambió

| PR o commit | Qué trae |
|---|---|
| #200 | Aviso de giro, arreglos de la auditoría, íconos sin fuente (#41), tablero del Sprint 3 en el Avance 6 y Word regenerado |

En el Project «Acopio · Product Backlog», fuera del repositorio:

- Los PR del sprint (189, 190, 192, 193, 194, 197, 198 y 199) entraron con Sprint 3 en Done.
- Los issues cerrados que el tablero seguía mostrando abiertos pasaron a Done: 21, 23, 40, 45
  y 58. El 36 y el 49, cerrados el 18 y el 19 de octubre, pasaron además a Sprint 2.
- El 51 (ceremonias del Sprint 3) y el 52 (cierre) quedaron en In Progress.
- La vista «Sprint 3» sigue filtrando `sprint:"Sprint 2"`. La API de GitHub no edita vistas,
  así que el filtro lo cambia Joseph en la página.

## Auditoría de diseño

Se hizo con `/diseno auditar` contra el [sistema de diseño](../../03-diseno/sistema-diseno.md),
porque no hay `DESIGN.md`, y con antislop en modo «durante». Joseph pidió arreglar los
hallazgos altos y medios y dejar listados los bajos.

| # | Hallazgo | Regla | Qué se hizo |
|---|---|---|---|
| 1 | Los botones mostraban la flecha y no la mano: el preflight de Tailwind 4 la quita y no había regla base | R-39 | Arreglado en la capa `base` de `estilos.css`; los desactivados muestran `not-allowed` |
| 2 | Una raya «—» hacía de texto de un dato vacío en la bitácora y en la conciliación | R-02 y texto de ausencia | Arreglado: «Sin dato», «Ninguno» y «Sin confirmar», con pruebas |
| 3 | Sin la fuente de íconos, el nombre del ícono se dibujaba como texto; en la portada medía 184 px | R-03, #41 | Arreglado: `.icono` mide `1em` y recorta |
| 4 | Los diales de antislop no estaban escritos | R-37 | Escritos en el §6 del sistema de diseño, a partir de lo ya decidido |
| 5 | `rangoHoras` separa las horas con una raya corta («8:00 a. m. – 12:00 p. m.») | R-02 | Bajo, sin tocar: es la raya de un intervalo |
| 6 | Textos de 12 y 13 px en la portada, la tira de días y el bloque de fecha | §7 del sistema | Bajo, sin tocar: el mínimo de 16 px es de la consola, y estas piezas vienen de Stitch |
| 7 | La foto de la factura de la conciliación no reserva alto mientras carga | R-40 | Bajo, sin tocar: se abre en una hoja y no empuja otro contenido |

## Aviso de giro

`AvisoGirar` tapa la app cuando el teléfono está en horizontal. Muestra el ícono
`screen_rotation`, que gira una vez hasta quedar vertical, y el texto «Gira el teléfono»; la
app queda `inert` detrás. Lee `screen.orientation`, que no cambia al abrir el teclado, y solo
actúa con puntero táctil y con el lado corto de la pantalla por debajo de 600 px. La decisión
está en [P-094](../../01-requerimientos/pendientes.md).

## Pruebas

- `lint`, `typecheck`, `depcruise` y `scripts/revisar-colores.sh` pasan.
- `test`: 1264 de la web, 104 de la API y 116 de `shared`. Las nuevas son cuatro del aviso de
  giro, una de la bitácora y una de la conciliación; estas dos se vieron fallar con «—» antes
  del arreglo.
- `test:int`: 567 de 567, contra un PostgreSQL aparte en el puerto 5439.
- En Chromium, contra el build: el aviso aparece en 780 × 360 táctil y se va al pasar a
  360 × 780. No aparece en vertical, en una tableta de 1024 × 768 ni en un escritorio de
  1280 × 720. El texto contra el fondo da 13,9:1.
- Con la fuente de íconos bloqueada, el ícono más ancho de la portada pasó de 184 px a 24 px.
- Recorridos contra el build final y la API del Compose, con `SIN_CORREO=1` y `CAPTURAS=no`:
  `validacion-general` 57 de 57 y `donador` 7 de 7, sin errores de página ni respuestas 5xx.
  Una corrida anterior sin `SIN_CORREO` dio 57 bien y 3 mal; los tres fallos eran la cadena del
  correo de invitación, porque el `.env` tiene `CORREO_ACTIVO=false`.

El Compose no levantó entero porque el puerto 3900 lo ocupa el Garage de otro proyecto.
`storage` se levantó sin publicar ese puerto; la API llega a él por la red interna.

## Decisiones

- Joseph: en el teléfono la app se usa solo en vertical ([P-094](../../01-requerimientos/pendientes.md)).
- Joseph: antislop en modo «durante», y arreglar los hallazgos altos y medios de la auditoría.
- Claude: la figura del tablero sale de la API con
  [generar-tablero.mjs](../../entregas/avance-6-sprint-3/generar-tablero.mjs), porque no había
  un navegador con la sesión de GitHub para tomar una captura. El pie de la figura lo dice.

## Errores y correcciones

- La primera corrida del recorrido general pasó la contraseña del administrador en una variable
  con otro nombre (`ADMIN_CONTRASENA` quedó vacía) y falló al entrar. Se repitió con el valor
  de `SEED_ADMIN_CONTRASENA`.
- Un medidor del ancho de la página escrito en la sesión no detectaba desbordes: un bloque de
  control de 500 px no movió la cifra. Se descartó y se midió el ancho de cada ícono.

## Pendiente

- Reunión de seguimiento con su captura y la tabla del Daily, y ajuste de la retrospectiva
  ([#51](https://github.com/Proyecto-IngSoftware/acopio/issues/51), fila 11 del
  [plan de acción](../../05-planes/plan-de-accion.md)).
- Prueba de usabilidad con 3 a 5 personas, con las respuestas en `usabilidad/registro.csv`
  ([#25](https://github.com/Proyecto-IngSoftware/acopio/issues/25), fila 16 del plan).
- De la revisión del PR 200: el foco del aviso de giro, el `inert` sobre las hojas abiertas y dos
  pruebas más ([P-095](../../01-requerimientos/pendientes.md)). El cambio de `overflow: hidden` a
  `overflow: clip` en los íconos sí entró: `hidden` bajaba 4 px un ícono en línea con texto.
- Las filas 8, 9, 12, 13, 14, 20 y 22 del [plan de acción](../../05-planes/plan-de-accion.md)
  tienen la fecha vencida. Joseph decide si entran antes del 4 de diciembre o quedan fuera.

## Depende de Joseph

- Cambiar el filtro de la vista «Sprint 3» del Project a `sprint:"Sprint 3"`.
- Subir a OneDrive el Word unificado, ya regenerado en `docs/entregas/`.
