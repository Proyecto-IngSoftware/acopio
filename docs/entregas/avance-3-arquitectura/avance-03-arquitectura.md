---
title: "Avance 3 — Arquitectura inicial: faltantes y tareas"
type: entrega
tags: [entrega, is1]
estado: vigente
actualizado: 2026-12-04
---

# Avance 3 — Arquitectura inicial: faltantes y tareas

**Guía:** [Avance de Proyecto 3 – IS1](../guias/Avance%20de%20Proyecto%203%20–%20IS1.pdf)
· Asignado 2026-09-04 · Docente: Juan Pablo Bustamante Moreno

| Fecha | Qué pasa |
|---|---|
| 2026-09-11 | Sustentación del primer corte, en horario de clase |
| **2026-09-14** | **Plazo para completar o corregir los entregables** |

**Dónde se entrega:** en el mismo Word de OneDrive del proyecto, después del Avance 2.
No se crea un archivo nuevo. El avance no se califica aparte: es evidencia de la
sustentación.

> Esta nota es el tablero de trabajo del avance, no el entregable. El texto final va
> al Word. Las decisiones abiertas viven en [pendientes.md](../../01-requerimientos/pendientes.md).

**2026-09-14 · Entregado.** El Word del Avance 3 lleva el ADR-001 en estado
**aceptado**: GitHub Projects, Mermaid, Jest, el despliegue y el resto de la tabla de
decisión se confirmaron a medida que se redactaba el documento. Sincronizado con
[ADR-0008](../../02-arquitectura/adr/ADR-0008-arquitectura-stack-inicial.md) y
[pendientes.md](../../01-requerimientos/pendientes.md) el mismo día. Sigue abierto el
proveedor del VPS y el dominio (P-005).

**Cómo montar la organización y el Project, y el backlog listo para copiar:**
[06-operacion/github-projects.md](../../06-operacion/github-projects.md).

---

## Estado final

Entregado el 2026-09-14 y sustentado. El 2026-12-04 el Word se regeneró con el formato del
Avance 6 y quedó en 32 páginas (33 el entregado). Como el script lee la bóveda, el texto
trae lo que cambió después de la entrega: 76 requerimientos y 68 funcionalidades, el grupo
Notificaciones del modelo de datos, las invariantes nuevas y Garage en lugar de MinIO. Sale
el Anexo A de trazabilidad, porque cada funcionalidad del diagrama ya lleva sus RF. El resto
de las páginas son los 18 diagramas y el ADR-001 completo que pide la guía, y por eso no
baja más.
---

## Tareas

Responsables sugeridos según el reparto del
[Avance 1](../avance-1-sprint-0/avance-01-sprint0.md#5-roles-iniciales-y-acuerdos-de-trabajo). Se ajustan en
la reunión.

### Primero — decisiones que bloquean

- [x] Elegir la herramienta de gestión de trabajo — **GitHub Projects**. [P-007](../../01-requerimientos/pendientes.md) · confirmar en la reunión
- [x] Elegir la herramienta de diagramas — **Mermaid**. [P-008](../../01-requerimientos/pendientes.md) · confirmar en la reunión
- [x] Definir las pruebas previstas y su herramienta — **Jest**. [P-009](../../01-requerimientos/pendientes.md) · confirmar en la reunión
- [x] Definir el despliegue para el semestre — **Docker Compose local + VPS con Dokploy en producción**. [P-005](../../01-requerimientos/pendientes.md) · falta proveedor y dominio, confirmar en la reunión
- [x] Agrupar los 7 módulos en 6 como máximo — propuesta confirmada. [P-010](../../01-requerimientos/pendientes.md) · confirmar con Brayan en la reunión
- [x] Decidir la numeración del ADR del curso — **ADR-0008** (0007 lo tomó el Donador). [P-011](../../01-requerimientos/pendientes.md) · anunciar en la reunión
- [x] Confirmar el enfoque arquitectónico: **cliente-servidor con monolito modular en capas**

### 1. Vista de descomposición funcional — Brayan

**2026-09-14 · Hecha por Joseph.** 6 módulos (P-010), 20 submódulos, 67
funcionalidades con CRUD y trazabilidad de los 75 RF (71 en el diagrama, 4 fuera
por ser reglas del sistema). Una vista general más un diagrama por módulo, igual
que el modelo de datos. Publicada como
[página](https://claude.ai/code/artifact/6fc99d02-0c56-4766-b051-ed287f1f4b56) y
como [lienzo editable](https://claude.ai/code/artifact/962c9ed6-140f-4656-bad2-f06175cd575e),
del que se exportan los PNG para el Word. Fuente única:
[build.mjs](../../03-diseno/descomposicion-funcional/build.mjs). Falta la revisión de
Brayan.

- [ ] Fijar los módulos según lo que se decida en P-010
- [ ] Agrupar los RF de cada módulo en submódulos
- [ ] Marcar cada funcionalidad con la convención CRUD del ejemplo de la guía: C, R, U, D
- [ ] Dibujar el diagrama: sistema → módulos → submódulos → funcionalidades
- [ ] Incluir la leyenda de convenciones

### 2. Vista del modelo de datos — Joseph

- [x] Decidir qué entidades entran al diagrama y justificar las que se dejan — las 20 tablas, `saldo` excluida por ser vista
- [x] Marcar PK y FK en cada tabla, con tipos de dato
- [x] Dibujar el diagrama entidad-relación con cardinalidades — en [modelo-datos.md](../../02-arquitectura/modelo-datos.md#diagrama-entidad-relación-avance-3), Mermaid
- [x] Nota sobre la relación `ubicacion_tipo` + `ubicacion_id`
- [x] Nota de restricciones de integridad, a partir de la tabla de invariantes
- [ ] Relacionar las entidades principales con sus RF e historias — pendiente, opcional para el Word

### 3. ADR-001 — Joseph, con Michael

**2026-09-14 · Redactado completo** en
[ADR-0008](../../02-arquitectura/adr/ADR-0008-arquitectura-stack-inicial.md), estado
`propuesta`: contexto, decisión con tabla de 19 filas, tres alternativas,
justificación, consecuencias positivas, matriz RTA-01 a RTA-08, limitaciones y qué
se valida en el Sprint 1. Falta la revisión de Michael y la confirmación del equipo.

- [ ] Estado y fecha
- [ ] Contexto: web móvil primero, registro en menos de 10 s ([RNF-02](../../01-requerimientos/no-funcionales.md)), integridad del inventario (RNF-06), sin conexión ([ADR-0005](../../02-arquitectura/adr/ADR-0005-offline-solo-movimientos.md)), Ley 1581 (RNF-09), equipo de cuatro y un semestre
- [ ] Decisión: enfoque con nombre y tabla completa, sin filas abiertas
- [ ] Alternativas del enfoque completo, mínimo dos. Candidatas: Supabase completo como backend, y un monolito MVC sin separación de módulos
- [ ] Justificación: viabilidad, capacidad del equipo, alcance, requisitos y calidad
- [ ] Consecuencias positivas
- [ ] Matriz de riesgos RTA-01 en adelante, con impacto, probabilidad y estrategia. Candidatos:
  - [ ] Experiencia con NestJS — **riesgo contenido** (2026-09-14): Joseph, que lleva el backend, ya usa Prisma pero no NestJS; lo asume él. Estrategia: spike al inicio del Sprint 1
  - [ ] Concurrencia: dos registros simultáneos dejan el saldo negativo
  - [ ] Supabase pausa el proyecto inactivo, y sin internet no se inicia sesión
  - [ ] El modo sin conexión consume el tiempo del motor
  - [ ] Dependencia de Lovable para generar la interfaz
  - [ ] Correo: SMTP decidido ([P-004](../../01-requerimientos/pendientes.md)); Microsoft 365 retira el SMTP con contraseña a fines de 2026 y puede exigir OAuth; Supabase con su servidor por defecto envía solo 2 correos por hora — I-004
  - [ ] Importador de RedAcopio: sin API ni licencia, se rompe si cambian su HTML — [P-022](../../01-requerimientos/pendientes.md)
  - [ ] Datos de Esfera y DANE solo de referencia: el cálculo de déficit depende de valores configurables
- [ ] Revisar que ningún riesgo sea genérico, como pide la guía

### 4. Diagrama de arquitectura — Joseph

- [x] Actores: donante, voluntario, operador, receptor, auditor, administrador
- [x] Interfaces: portal público y consola
- [x] Backend con sus módulos
- [x] PostgreSQL y MinIO
- [x] Servicios externos: Supabase Auth, OpenStreetMap, correo, sitios oficiales de las entidades
- [x] Contenedores: VPS con Dokploy, Traefik, web, api, db, storage
- [x] Párrafo que explique el diagrama

### Diagramas a imagen — hecho 2026-09-14

17 PNG a 3× en [assets/diagramas/](../../assets/diagramas/) —las 17 figuras del Word—:
8 entidad-relación (`er-01` a `er-07`, con existencias partida en `er-03a` y `er-03b`), 2 de arquitectura (`arquitectura-01-contexto`,
`arquitectura-02-contenedores`) y 7 de descomposición funcional
(`descomposicion-00` a `06`). Los ER y la arquitectura también se leen en
[esta página](https://claude.ai/code/artifact/f7782416-a907-4043-bef2-e463e365522e).
Se generan desde la bóveda con
[02-arquitectura/diagramas/build.mjs](../../02-arquitectura/diagramas/build.mjs): si
cambia un diagrama en `modelo-datos.md` o `vista-general.md`, se vuelve a correr.

### 5. Montaje en el Word — Alejandra

**2026-09-14 · Versión de revisión generada:**
[Avance 3 - Arquitectura inicial - Acopio.docx](Avance%203%20-%20Arquitectura%20inicial%20-%20Acopio.docx),
33 páginas, con el formato del Word del Avance 1: portada (Sprint 3), índice, las
cuatro secciones de la guía, 17 figuras, el Anexo A de trazabilidad y el Anexo B con
un resumen de cada código de la bóveda citado. ADR-001 aceptado. Se regenera con
[generar-avance-03.py](generar-avance-03.py) desde las fuentes de la bóveda. Orden
acordado: primero se corrigen los apartados sobre esta versión; después se arma un
documento con todo junto (Avance 1 + Avance 3, y el Avance 2 si llega a tiempo).

- [ ] Agregar las cuatro secciones del Avance 3 al Word de OneDrive
- [ ] Insertar los diagramas como imagen legible
- [ ] Actualizar el índice del documento
- [ ] Revisión final del equipo antes del 2026-09-14

### Después del 2026-09-14

- [ ] Pasar a la bóveda lo que cambió: ADR nuevo, modelo de datos y vista general
- [ ] Guardar los diagramas en [assets/](../../assets/LEEME.txt)
- [ ] Corregir el conteo de RF en [01-requerimientos/README.md](../../01-requerimientos/README.md): dice 60, hay 67
- [ ] Retomar el Avance 2 — [P-012](../../01-requerimientos/pendientes.md)
- [ ] Barrer las menciones a Lovable en la bóveda (15 archivos: spec, README, 03-diseno, plantilla de prompt, vista general) — [P-021](../../01-requerimientos/pendientes.md), [ADR-0009](../../02-arquitectura/adr/ADR-0009-mockups-claude-design.md)
