---
title: "Sesión 2026-12-03 · Formato del Word del Avance 6"
type: informe
tags: [operacion, sesion, entrega]
estado: vigente
actualizado: 2026-12-04
---

# Sesión 2026-12-03 · Formato del Word del Avance 6

Joseph había corregido a mano el Word del Avance 6 (fuente y alineación) y pidió que el
generador lo hiciera solo, que no quedaran huecos y que el tablero dejara de ser una imagen
dibujada por Claude. El Word sale ahora en 12 páginas en lugar de 14.

## Qué cambió

| PR o commit | Qué trae |
|---|---|
| PR de la rama `docs/avance-6-formato` | Generador con Arial, encabezados de tabla centrados, filas que pueden partirse entre páginas, figuras que dejan sitio a su título y sin los comentarios de la plantilla. Se quita el tablero generado y queda un recuadro para la captura de Joseph. §5 aclara la versión 1.1.1 |

Antes de regenerar se comparó el Word editado a mano con el último generado, en texto y en
estilos. Joseph había cambiado tres cosas: la fuente de Normal a Arial, la alineación de todos
los párrafos a la izquierda y el centrado del encabezado de una tabla. También había borrado
los comentarios. El texto no tenía cambios propios: el párrafo de los tiempos de Dokploy ya
estaba en la nota. La alineación a la izquierda no se pasó al generador, porque pisaba el
justificado del estilo y descentraba imágenes, pies y recuadros, que era justo lo que Joseph
señaló.

En la nota del avance: la fila 3a del cuadro de la guía queda en 🟡, «Lo que falta» pide la
captura de la vista «Sprint 3» en `evidencia/tablero.png` y §5 dice que hoy se sirve la 1.1.1.
Entre `v1.0.0` y `v1.1.1` solo cambiaron pantallas de la web y los dos Dockerfile (`git diff
--stat v1.0.0 v1.1.1` sobre `infra/`, `apps/api/src/` y `prisma/`), así que los diagramas de §4
y §5 siguen valiendo.

## Pruebas

Cada versión del Word se exportó a PDF con Word (COM desde WSL) y se miraron las páginas. La
final tiene 12 páginas, imágenes y pies centrados, texto justificado, encabezados de tabla
centrados y ningún comentario. Quedan dos huecos de media página, antes del cambio a hoja
horizontal (página 8) y antes del diagrama de despliegue (página 11). Para quitarlos habría
que achicar los diagramas hasta que no se lean.

## Decisiones

- Joseph decidió quitar la imagen del tablero dibujada desde la API y dejar un recuadro hasta
  tener su captura del Project. Se borraron `generar-tablero.mjs` y `evidencia/tablero.png`.
- El incremento del sprint sigue siendo la 1.0.0. La 1.1.1 se menciona en §5 como la versión
  que corre hoy en el servidor.

## Errores y correcciones

La primera regeneración volvió a meter los comentarios de la plantilla del Avance 1, que Joseph
había borrado. El generador ahora quita esas relaciones antes de guardar.

El informe del 30 de noviembre (`2026-11-30-cierre-sprint-3.md`) enlaza `generar-tablero.mjs`,
que ya no existe. Se deja así porque cuenta lo que se hizo ese día.

## Cierre del issue de despliegue

El #26 tenía dos casillas sin marcar, y ninguna seguía siendo trabajo pendiente. P-041 estaba
resuelto desde el 16 de octubre: la API entrega las imágenes y Garage no se publica (ADR-0017).
La prueba del SMTP desde Supabase hablaba de la cuenta de Microsoft 365, que dejó de usarse
cuando el correo pasó a Resend y después a Hostinger. Lo que faltaba era probar Hostinger desde
el servidor. Joseph confirmó el envío: las variables están cargadas en Dokploy y el buzón recibió
los rebotes de los recordatorios enviados a las reservas de la demo. La entrega a un buzón real
no se probó y quedó en P-091, que sigue abierto. Los encabezados de uno de esos
rebotes muestran el envío desde el servidor, autenticado como `contacto@josephqaz.dev` y firmado
con DKIM. Los rebotes quedaron en
[P-098](../../01-requerimientos/pendientes.md#p-098--los-recordatorios-de-las-reservas-de-la-demo-rebotan-en-hostinger).
Se actualizaron P-091, el plan de remediación y la fila 18 del plan de acción, y se cerró el #26.

## Cierre del issue del Sprint 2

El #47 seguía abierto con cuatro casillas. Joseph confirmó que la sustentación del segundo corte
y la Review del Sprint 2 se hicieron el viernes 30 de octubre, y que el seguimiento de la semana
12 no se hizo. La retrospectiva ya estaba escrita en el
[Avance 5](../../entregas/avance-5-sprint-2/avance-05-sprint2.md#retrospectiva), y su acción
(cargar los puntos de RedAcopio con el importador) se cumplió al cerrarse
[#49](https://github.com/Proyecto-IngSoftware/acopio/issues/49) el 19 de octubre. Las filas 4 y
6 del plan de acción quedaron en ✅ y se cerró el #47.

## Ensayo del guion de usabilidad con agentes

Joseph pidió un recorrido con tres agentes sin contexto de la aplicación, con perfiles distintos,
para saber si cualquier persona puede hacer el proceso. Corrió en local (web en el puerto 5173 y
API del Compose), uno a la vez porque comparten el navegador, con pantalla de 360 × 640. Las tres
personas entendieron para qué sirve Acopio y terminaron sus tareas. Santiago necesitó ayuda una
vez: la base local no tenía jornadas futuras y se volvió a correr `seed:demo`. Joseph decidió
dejarlo como antecedentes en [registro.csv](../../entregas/avance-6-sprint-3/usabilidad/registro.csv),
con `tipo` = `agente`, fuera del SUS. El guion lo explica.

Para que el navegador de Playwright arrancara hubo que instalar Google Chrome. El instalador de
Playwright no acepta Kali, así que Joseph instaló el `.deb` oficial con apt. La contraseña de la
demo en local es la de desarrollo, no la del `.env`.

## Usabilidad con agentes de IA

El 4 de diciembre Joseph decidió que la usabilidad del Avance 6 se evalúa con agentes de IA y no
con personas (P-099). A los tres recorridos del portal se sumaron cuatro de la consola, uno por
rol: Operador, Receptora, Auditor y Administradora. Los siete terminaron sus 25 tareas y solo
Santiago necesitó ayuda, por falta de jornadas en la base local. El Avance 6 cuenta el resultado
en la 2b, y los hallazgos quedaron en
[P-100](../../01-requerimientos/pendientes.md#p-100--hallazgos-de-usabilidad-de-los-recorridos-con-agentes).
La 3c ya no dice que la 1.0.0 esté por desplegarse.

Un hallazgo parecía un error y no lo es: después de rechazar ACO-2026-DEMA3, la consola decía «No
se pudo conciliar». En la base el comprobante quedó `RECHAZADO`; es el nombre que la web le da a
ese estado (`apps/web/src/api/donaciones.ts:19`).

Los recorridos dejaron datos en la base local: dos donaciones preparadas, una recibida, una
conciliada y una rechazada, una reserva cancelada, el agua en «no recibir» en Chapinero, un
reporte de falta resuelto en San Agustín, la invitación de Paula Prueba, un traslado aprobado y
la jornada «Clasificación de ropa» del 5 de diciembre en Kennedy.

## Versión 1.1.2

Joseph pidió subir a `main` y a producción la versión más actualizada, directo y sin PR. La
aplicación no cambia respecto de la 1.1.1: `main` solo sumaba documentación. La 1.1.2 lleva además
el trabajo que otras sesiones habían dejado sin subir en la copia local: el hook de antislop con su
prueba (que corre ahora `bun run test`), `AGENTS.md` para Codex, los informes de esas dos sesiones
y la carpeta `docs/entregas/lab-joseph` fuera del repositorio. La etiqueta `v1.1.2` dispara
`entrega.yml`, que espera la aprobación de Joseph en el environment `produccion`.

## Tablero y capturas del servidor

Joseph corrigió el filtro de la vista «Sprint 3» del Project y tomó su captura
(`evidencia/backlog.png`), que entró en la 3a; el generador la busca con ese nombre. Para la
Review se tomaron seis capturas del servidor con la versión 1.1.2, en un teléfono de 360 × 640:
`/api/salud`, la ficha de un punto de RedAcopio (HU-01), el registro del Donador y el seguimiento
de ACO-2026-DEMB2 (HU-07), el inventario de Chapinero con el aviso de 6 horas (HU-05) y la Entrada
rápida (HU-04). Están en `evidencia/review/`. Ninguna creó datos: la donación es un folio que ya
existía y en la consola solo se miraron pantallas. Las dos de la consola se tomaron con un script
de Playwright que lee la contraseña de la demo del `.env`, para que no quedara escrita en la
conversación. Joseph pidió no abrir PR hasta tener el documento final; esto queda en la rama
`docs/avance-6-final`.

## Pendiente

- Reunión de seguimiento con su captura, la tabla del Daily y la retrospectiva
  ([#51](https://github.com/Proyecto-IngSoftware/acopio/issues/51), fila 11 del
  [plan de acción](../../05-planes/plan-de-accion.md)).
- Corregir los hallazgos de usabilidad de los recorridos con agentes
  ([P-100](../../01-requerimientos/pendientes.md#p-100--hallazgos-de-usabilidad-de-los-recorridos-con-agentes),
  [#25](https://github.com/Proyecto-IngSoftware/acopio/issues/25), fila 16 del plan).
- Probar la entrega a un buzón real desde el servidor, con un registro o una reserva con un
  correo propio ([P-091](../../01-requerimientos/pendientes.md#p-091--remediación-de-la-revisión-de-main-y-hostinger)).
- Que los recordatorios de la demo dejen de rebotar
  ([P-098](../../01-requerimientos/pendientes.md#p-098--los-recordatorios-de-las-reservas-de-la-demo-rebotan-en-hostinger)).

## Depende de Joseph

Guardar con «Save» el filtro de la vista «Sprint 3» del Project: la captura se tomó con el filtro
corregido, pero sin guardar. La reunión de seguimiento y la prueba de entrega a un buzón real
también dependen de él.
