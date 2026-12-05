---
title: "Sesión 2026-12-04 · Cierre de la documentación y avances al formato del Avance 6"
type: informe
tags: [operacion, sesion, entrega]
estado: vigente
actualizado: 2026-12-04
---

# Sesión 2026-12-04 · Cierre de la documentación y avances al formato del Avance 6

Después de la sustentación del Avance 6, Joseph pidió ordenar la bóveda con sus reglas, dejar
los Word de los avances con el formato y el largo del Avance 6 y comprobar que cada generador
produce el Word que está en `main`. Los Word bajaron de 121 a 118 páginas en el unificado, y
la bóveda queda sin notas huérfanas ni frontmatter incompleto.

## Qué cambió

| PR o commit | Qué trae |
|---|---|
| PR de la rama `docs/cierre-documentacion` | `herramientas/formato_avance6.py` con `pulir()`, que los generadores de los avances 2 a 5 y del complemento llaman antes de guardar. Recorte de las notas de los avances 2 y 5 y del generador del 3. Los cinco Word, el PDF del complemento y el unificado regenerados. El Word del Avance 6 que Joseph guardó hoy. Estados de las notas y de los planes al cierre, índice de entregas y este informe |

Nada fuera del repositorio.

## Línea base: generador contra Word

Cada generador se corrió sobre una copia de `docs/` y su Word se comparó párrafo por párrafo
con el de `main`. El comparador se calibró antes: el Word del Avance 6 contra sí mismo dio 0
diferencias, y contra el del Avance 5 dio 577.

| Avance | Texto del generador frente al Word de `main` | Qué explica la diferencia |
|---|---|---|
| 2 | 42 líneas distintas | La nota cambió después de la entrega: HU-10 se dividió en HU-10a y HU-10b y los tamaños quedaron confirmados el 2026-09-28 |
| 3 | 68 líneas distintas | El script lee la bóveda (`datos.json`, el ADR-0008, `vista-general.md`), que siguió creciendo: 76 RF, 68 funcionalidades, el grupo Notificaciones, invariantes nuevas, Garage |
| 4, 5 y complemento | 0 | — |
| 6 | 0 en texto | Joseph guardó hoy el Word en Word: quitó la alineación izquierda explícita (la de por omisión es la misma) y puso dos saltos de página antes de las tablas «Recorrido» y «Requisito de la guía» |

Ningún Word tenía texto escrito a mano que faltara en su nota. Los comentarios que traían
los avances 4 y 5 y el complemento son los tres del docente sobre el Avance 1, copiados desde
la plantilla; `pulir()` los quita. El Avance 1 y el unificado los conservan.

## Recorte y páginas

Páginas contadas exportando cada Word a PDF con Word por COM.

| Word | `main` | Ahora | Qué salió del Word |
|---|---|---|---|
| Avance 1 | 15 | 15 | Nada: no tiene generador y trae los comentarios del docente |
| Avance 2 | 19 | 17 | La tabla de equivalencias con la bóveda y la de cruces de módulo, que siguen en la nota antes de §1. Las fichas de las 16 historias pasan de tabla a una línea. Las secciones ya no empiezan en página nueva. Una nota de trabajo sobre la captura del tablero que se colaba al Word |
| Avance 3 | 33 | 32 | El Anexo A de trazabilidad: cada funcionalidad del diagrama ya lleva sus RF. Lo demás son los 18 diagramas y el ADR-001 completo que pide la guía |
| Avance 4 | 13 | 13 | Nada; solo el formato |
| Avance 5 | 16 | 14 | «Otras pantallas del incremento» (7 capturas; quedan en la nota), la tabla de tareas del Planning, que repetía «Responsables iniciales», los dos modelos de datos (están en el Avance 3 y en la bóveda) y «4. Repositorio y servidor», cuyas direcciones ya están en la portada y en §1 |
| Avance 6 | 13 | 13 | Es la referencia: no se regeneró |
| Complemento | 10 | 10 | Nada; solo el formato |
| Unificado | 121 | 118 | Lo de arriba |

Se corrigió además un defecto que venía en el Word entregado del Avance 2: el enlace al
Avance 1 salía en Markdown crudo porque estaba dentro de una negrita. Una búsqueda de `](`
y `**` en el texto de todos los Word solo encuentra la contraseña enmascarada de la
evidencia del Avance 4.

## Bóveda

- Los seis planes de los bloques 3 y 4 que seguían en `aprobado` pasan a `cerrado`: todas
  sus tareas están en ✅ y sus issues (#7, #34, #35, #38, #46) están cerrados.
- Las notas de los avances 2, 3, 4 y 6 y el guion de usabilidad pasan de `borrador` a
  `vigente`. «Lo que falta» de cada avance pasa a «Estado final».
- Se corrigió el enlace del plan de la etapa 1 de la API del motor que apuntaba fuera de la
  carpeta.
- El índice de entregas marca cada avance como entregado, con sus páginas, y explica
  `formato_avance6.py`.

La auditoría (frontmatter con los cinco campos, enlaces relativos y notas sin índice) se
calibró con una nota sin frontmatter, una huérfana y un enlace roto, que marcó, y una nota
correcta, que dejó pasar. Sobre las 239 notas versionadas quedan dos enlaces rotos, los dos
a propósito: el del informe del 30 de noviembre a `generar-tablero.mjs`, que cuenta lo que se
hizo ese día, y el de la plantilla de informe, que es correcto una vez copiada a `sesiones/`.

## Pruebas

`bun run lint` y `scripts/revisar-colores.sh`. El cambio no toca código de la API ni de la
web, así que `typecheck`, `test`, `test:int` y `depcruise` no aplican. Cada Word regenerado
se exportó a PDF y se miraron páginas de los avances 2, 3 y 5.

## Decisiones

- Joseph eligió «formato y recorte» para los avances y confirmó que los Word de `main` traen
  los últimos cambios del equipo.
- El Word del Avance 6 se conserva como lo guardó Joseph y no se regenera, para no perder
  sus dos saltos de página.
- Los avances 2 y 3 se regeneran con el texto actual de sus fuentes, aunque difiera del
  entregado en septiembre (tabla de arriba).

## Errores y correcciones

La revisión del PR con el agente code-reviewer encontró tres defectos, corregidos en el mismo
PR. `pulir()` ponía el marco del Avance 6 a las 11 fichas de prueba del Avance 4, cuyo
encabezado es una celda combinada, y les dejaba una rejilla de una columna; ahora las salta.
Los elementos de `tblPr` quedaban fuera del orden del esquema (`tblLook` antes de `tblW`);
ahora se ordenan. Una comprobación de las dos cosas dio 29 problemas en el Avance 4 antes del
arreglo y 0 después en todos los Word, y 0 en el del Avance 6, que sirve de referencia. La
nota del Avance 5 decía que esas piezas solo salían del Word, cuando también salieron de la
nota. El revisor señaló además dos enlaces con un ancla que no existía, en `calendario.md` y
en la nota del Avance 4, que venían de antes y se corrigieron. La auditoría de la bóveda no
revisa anclas.

El índice de entregas llegó a tener una fila para `lab-joseph/` antes de comprobar que la
carpeta está en `.gitignore`. Se quitó. La ayuda interna de la Entrega 2 tampoco se toca:
está en `.git/info/exclude` y su texto dice que no se sube.

## Pendiente

- Las filas de Brayan, Alejandra y Michael en el seguimiento del Sprint 3 y su captura no
  existen y el curso ya terminó; quedan dichas en el
  [estado final del Avance 6](../../entregas/avance-6-sprint-3/avance-06-sprint3.md#estado-final).
- Subir el unificado a OneDrive y cerrar
  [#52](https://github.com/Proyecto-IngSoftware/acopio/issues/52) y
  [#51](https://github.com/Proyecto-IngSoftware/acopio/issues/51), que siguen abiertos
  ([plan de acción, fila 19](../../05-planes/plan-de-accion.md)).

## Depende de Joseph

Subir «Acopio - Avances IS1.docx» a OneDrive y decidir si cierra los issues #51 y #52.
