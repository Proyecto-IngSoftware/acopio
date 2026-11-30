# DESIGN.md · Acopio

La dirección visual de Acopio en una página, para quien diseñe o cambie una pantalla de
`apps/web`. Resume lo que ya está decidido y apunta a donde está el detalle; si algo de aquí
choca con esas fuentes, mandan ellas y esta página se corrige.

| Para | Lee |
|---|---|
| Tokens, tipografía, componentes y patrones móviles | [docs/03-diseno/sistema-diseno.md](docs/03-diseno/sistema-diseno.md) |
| Colores en código | `packages/ui-tokens`, único lugar con colores ([ADR-0013](docs/02-arquitectura/adr/ADR-0013-estetica-desde-stitch.md)) |
| Estructura de cada pantalla | Su maqueta aprobada en `docs/03-diseno/stitch/<código>-<nombre>/` |
| Movimiento, fechas, vacíos e ilustración | [ADR-0022](docs/02-arquitectura/adr/ADR-0022-linea-visual-con-movimiento-e-ilustracion.md) |
| Grises de fondo y borde | [ADR-0020](docs/02-arquitectura/adr/ADR-0020-grises-piedra.md) |
| Color de estado | [ADR-0006](docs/02-arquitectura/adr/ADR-0006-color-semantico-reservado.md) |

## Lectura

Herramienta de coordinación en emergencias, para operadores de acopio y para quien dona o se
ofrece de voluntario. Se usa de pie, con una mano, bajo sol y con poca batería. Tono serio,
claro y rápido.

Diales de antislop: **ENERGY 1 · RHYTHM 2 · MOTION 2**.

- ENERGY 1: nada adorna. Un dato por línea y una acción principal por pantalla.
- RHYTHM 2: la portada respira y la consola trabaja (§7 del sistema de diseño); dentro de cada
  superficie, la composición se repite a propósito.
- MOTION 2: se mueve lo que responde a un toque (botones, entrada de página, hojas,
  desplegables, píldoras, el sello de confirmación, el giro del aviso de orientación). Las
  listas escalonadas son lo único de nivel 3. Nada se anima solo, salvo el punto en vivo de la
  Portada. Con «reducir movimiento», todo aparece quieto.

Joseph fija los diales; un cambio se escribe aquí.

## Identidad

- Paleta del tema «Acopio Field Command» de Stitch: verde de marca (`primary-container`) sobre
  grises piedra, con el coral solo para «no traigan» y para lo destructivo.
- El durazno `tertiary-fixed` es el acento de las ilustraciones propias y el fondo de las
  etiquetas y avisos de atención (`EtiquetaEstado`, `EtiquetaSemaforo`, el aviso de
  `EntradaRapida`); no decora botones ni fondos de sección.
- El motivo que se repite es el bloque de fecha verde claro («jue / 22») y la etiqueta de
  antigüedad del dato («hace 8 min»).
- Inter, una sola familia, con la escala de Stitch. Cifras tabulares y la unidad pegada a la
  cifra.

## Reglas que esta página fija

- **Texto de ausencia.** Un dato que falta se escribe con palabras: «Sin dato», «Sin
  confirmar», «Ninguno», o el «Sin …» propio del campo («Sin umbral», «Sin nota»). Nunca una
  raya.
- **Rangos.** Se escriben con «a»: «8:00 a. m. a 12:00 p. m.».
- **Tamaños.** 16 px para todo dato operativo, 14 px (`body-sm`, `label-md`) para lo
  secundario y 12 px solo en `label-caps`. El texto usa los tokens de la escala. Los íconos sí
  llevan su tamaño suelto (`text-[20px]` en `Icono`, P-086). Quedan textos fuera de la escala:
  - de la línea visual (PR 178 y 179, ADR-0022): el día de la semana a 12 px y el número del
    día a 19, 21 y 26 px en `BloqueFecha` y `TiraDias`, y los títulos de 15 px de `FilaJornada`
    y «Cómo apoyar»;
  - del HTML de Stitch del 30 de septiembre: las etiquetas de la barra inferior y el aviso
    «sin dinero» a 0,65 rem (unos 10 px), por debajo del mínimo de 12 px. Joseph decidió
    dejarlas así el 2026-11-30 ([P-097](docs/01-requerimientos/pendientes.md));
  - del Bloque 5: el código de la reserva en `MiReserva`, a 2 rem.

  No se agregan nuevos.
- **Translucidez.** Solo la cabecera y la barra inferior llevan fondo translúcido con
  desenfoque.
- **Unidades.** `px` y `rem` desde los tokens; no hay `zoom` ni escalado por tramos.
- **Orientación.** En el teléfono, la app se usa en vertical; girado, la tapa `AvisoGirar`
  ([P-094](docs/01-requerimientos/pendientes.md)).
- **Cursor.** Todo control habilitado muestra la mano y los desactivados, `not-allowed`; la
  regla vive en la capa `base` de `apps/web/src/estilos.css`.
- **Imágenes que cargan tarde** reservan su espacio con una proporción fija.

## Antes de cambiar una pantalla

1. La maqueta aprobada de Stitch manda en la estructura; sin maqueta aprobada por Joseph no
   se escribe código.
2. Se carga `/diseno` (y con él antislop y `frontend-design`), se lee esta página y el sistema
   de diseño.
3. Al terminar, los recorridos de `apps/web/recorridos/` a 360 × 640, sin violaciones graves de
   axe ni desborde horizontal.
