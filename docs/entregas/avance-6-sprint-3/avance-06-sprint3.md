---
title: "Avance 6 · Sprint 3: pruebas, entrega y despliegue"
type: entrega
tags: [entrega, is1, sprint-3]
estado: borrador
actualizado: 2026-12-04
---

# Avance 6 · Sprint 3: pruebas, entrega y despliegue

La consigna es la [guía del Sprint 3](../guias/Avance%20de%20Proyecto%20Sprint%203%20–%20IS1.pdf).
Pide cinco cosas: un incremento con versión, pruebas conectadas con un flujo de integración y
entrega, el registro del sprint, una vista de componentes con el ADR-003 y un diagrama de
despliegue de la versión entregada. La sustentación es el viernes 4 de diciembre. Esta nota es
la fuente del Word: lo que va desde «## 1. Incremento funcional» lo vuelca
[generar-avance-06.py](generar-avance-06.py), y lo de antes es el tablero de trabajo.

## Lo que falta

Cada punto dice quién lo hace y dónde queda.

- **Joseph y el equipo:** reunión de seguimiento antes del 4 de diciembre. Se llena la tabla de
  3b con lo que diga cada uno y se guarda la captura en `evidencia/seguimiento.png`. En la misma
  reunión se ajusta la retrospectiva.
- Al final, `generar-avance-06.py`, `unificar-avances.py` y subir el Word a OneDrive.

## Qué pide la guía y dónde está

| Pide | Estado | Dónde |
|---|:-:|---|
| 1. Incremento ligado a historias, con lo terminado, lo parcial y lo pendiente | ✅ | §1 |
| 1. Versión o etiqueta del repositorio | ✅ | Etiqueta `v1.0.0`, versión en `package.json` y en `/api/salud` |
| 2a. Suite unitaria: 5 escenarios con caso válido, rechazado y de frontera | ✅ | §2a, tabla de escenarios |
| 2a. Dos o más pruebas de integración | ✅ | §2a |
| 2a. Recorrido completo de una funcionalidad | ✅ | §2a, recorridos de Playwright |
| 2b. Rendimiento con prueba de carga y gráfico del codo | ✅ | §2b, `evidencia/carga/` |
| 2b. Seguridad o fiabilidad | ✅ | §2b, `evidencia/restauracion/` |
| 2b. Usabilidad con usuarios reales | 🟡 | §2b; evaluada con siete agentes de IA y no con personas (P-099) |
| 2c. CI/CD con verificación, evidencia, versión, despliegue manual y comprobación | ✅ | §2c, con la captura del run |
| 3a. Sprint Planning con captura del tablero | ✅ | §3a, vista «Sprint 3» del Project |
| 3b. Daily Scrum con evidencia | ❌ | §3b; pendiente la reunión |
| 3c. Review y retrospectiva | 🟡 | §3c; falta validar en la reunión |
| 4. Vista de componentes y conectores con ADR-003 | ✅ | §4, ADR-0026 |
| 5. Despliegue y diagrama | ✅ | §5 |

## 1. Incremento funcional

El Sprint 3 corrió del 26 de octubre al 22 de noviembre de 2026, con cierre de entrega el 4 de diciembre. En este sprint se cerraron las historias parciales del Sprint 2, se ajustaron las validaciones y el rendimiento, y se dejó el proceso de entrega automatizado.

La versión base del sprint se etiquetó como `v1.0.0` (commit `78218ca` en `main`). Tras correcciones de interfaz, mejoras de caché en Docker y documentación, la versión actual en `apps/api/package.json`, `apps/web/package.json` y `GET /api/salud` es 1.1.2.

### 1a. Qué entró en el sprint

| Cambio | PR | Historia o requisito | Estado |
|---|---|---|:-:|
| Captcha ALTCHA (PBKDF2, un solo uso) en registro de Donador y reservas sin cuenta (ADR-0024) | #189, #190 | HU-07, reservas | Terminado |
| Cola de correo segura para varias instancias de la API | #189 | Notificaciones HU-08 y reservas | Terminado |
| Saldos del historial por bloques (ADR-0025), índices y bloqueo de tareas concurrentes | #192 | HU-05, objetivo < 200 ms | Terminado |
| Purga de correos de reservas y configuración SMTP de Hostinger | #193 | P-091 | Terminado |
| Cola sin conexión aislada por usuario y rearme de recordatorios | #194 | HU-04 | Terminado |
| Versión en `/api/salud`, reportes JUnit en CI y workflow de entrega con aprobación | #197 | Guía Sprint 3, §2c | Terminado |
| Ajustes visuales, caché de imágenes Docker y despliegue v1.1.1 y v1.1.2 | #201 a #205 | Calidad y despliegue | Terminado |
| Vista de componentes, diagrama de despliegue, ADR-0026, prueba de carga y restauración | este avance | Guía §4 y §5, RNF #25, P-090 | Terminado |
| Resto de RF-RED-011: aviso al Administrador al abortar lectura, ocultar/convertir y CSV de referenciados | ninguno | P-076 | Pendiente |
| Pantalla para editar presentaciones en C18 | ninguno | P-085 | Pendiente |

### 1b. Validaciones y manejo de errores

Cada entrada de la API se valida con esquemas Zod en su DTO y responde errores con el mismo formato (`estado`, `codigo`, `mensaje`). Las piezas incorporadas en este sprint siguen esa convención:

- Un registro de Donador sin captcha válido o con una prueba reutilizada devuelve `400 CAPTCHA_INVALIDO` (`captcha.int.test.ts`).
- El sexto intento de inicio de sesión en un minuto desde la misma IP devuelve `429` (`autenticacion.int.test.ts`).
- `GET /api/salud` devuelve `503` si PostgreSQL no responde; lo usan el healthcheck del Dockerfile y el workflow de entrega para verificar la versión.

## 2. Pruebas de software

### 2a. Pruebas funcionales

Las suites corren en cada pull request y push a `main`. En el cierre de `v1.0.0` (run `45965859422` en GitHub Actions), los reportes JUnit quedaron guardados como artifact sin fallas:

| Suite | Herramienta | Pruebas | Fallas |
|---|---|--:|--:|
| Unitarias de la API | Jest | 104 | 0 |
| Unitarias de `packages/shared` (motor, inventario, turnos) | Jest | 116 | 0 |
| Unitarias de la web (incluye axe en 62 archivos) | Vitest | 1258 | 0 |
| Integración de la API contra PostgreSQL 16 | Jest y Supertest | 567 | 0 |

**Suite unitaria: cinco escenarios.** Cada uno incluye caso válido, caso rechazado y caso de frontera o transición de estado. Las tres suites de la API pasaron 18 de 18 el 27 de noviembre.

| Escenario | Archivo | Caso válido | Caso rechazado | Frontera o transición | Resultado |
|---|---|---|---|---|---|
| Cantidad de donación o conteo | `apps/api/src/comun/validacion/cantidades.test.ts` | Admite hasta 10.000 | Rechaza > 10.000 y rechaza cero | Admite 0 y 10.000 en conteo físico | Pasa |
| Contraseña al activar invitación | `apps/api/src/modulos/identidad/invitaciones/politica-contrasena.test.ts` | Frase larga sin símbolos | Rechaza repeticiones, secuencias y nombre de usuario | Rechaza menos de 12 caracteres | Pasa |
| Plan de remisión del motor | `apps/api/src/modulos/motor/plan-remision.test.ts` | Suma categoría repetida y ordena | Supera movible (indica cupo) o cantidad <= 0 | Sin movible da máximo 0; suma con 3 decimales | Pasa |
| Semáforo de inventario | `packages/shared/src/inventario.test.ts` | En rango es `EN_RANGO` (incluye máximo) | Sin umbral no muestra semáforo | Hasta 25 % sobre mínimo es `CERCA`; con mínimo 0, 0 es `CERCA` | 13 de 13 |
| Cola sin conexión | `apps/web/src/sin-conexion/cola.test.ts` | Envía en orden y borra solo tras confirmación | Error 403 rechaza sin reintentar | Corregir fecha reencola al final; evita envío duplicado | 15 de 15 |

**Integración.** Cinco suites contra PostgreSQL 16 real (27 de noviembre): 77 de 77 pruebas aprobadas.

| Suite | Qué conecta | Caso verificado |
|---|---|---|
| `recepcion.int.test.ts` | API, PostgreSQL y bitácora | Recibe donación en otro acopio y lo destaca en la bitácora |
| `movimientos.int.test.ts` | API, PostgreSQL y disparador de saldo | Salida mayor al saldo responde 409 con disponible y sin cambios |
| `autenticacion.int.test.ts` | API, guard global y límite de intentos | El sexto intento de sesión en un minuto devuelve 429 |
| `concurrencia.int.test.ts` | Transacciones simultáneas sobre el mismo saldo | 20 salidas simultáneas de 1 sobre saldo 12: pasan 12 y queda en 0 |
| `salud.int.test.ts` | API, PostgreSQL y `package.json` | `/api/salud` devuelve la versión declarada en la API |

**Recorrido completo.** Dos scripts de Playwright en Chromium móvil (360 × 640) contra Docker Compose con la API 1.0.0 el 27 de noviembre. Verifican ausencia de violaciones graves de axe, scroll horizontal y errores de JavaScript (salidas en `evidencia/recorridos/`).

| Recorrido | Qué verifica | Resultado |
|---|---|---|
| `validacion-general.mjs` | Acceso por rol, rutas denegadas, invitación y activación, salida, conteo y bitácora | 57 de 57 pasos, 0 errores 5xx |
| `donador.mjs` | Ingreso del Donador, donación con foto, folio, seguimiento y cancelación | 7 de 7 pasos |

### 2b. Pruebas no funcionales

**Rendimiento: carga escalonada y gráfico del codo.**

| Elemento | Contenido |
|---|---|
| Atributo y riesgo | Rendimiento en picos de lectura del portal público y saldos durante una emergencia. Riesgo: degradación de respuesta sin conocer el límite real de carga. |
| Condiciones | Compose local v1.0.0 (API, PostgreSQL 16 y Garage) en equipo de 12 núcleos y 15 GB, con k6 local y datos de demo. Mezcla de lecturas: portada, necesidades, acopios, zonas, saldos e historial. |
| Procedimiento | `scripts/carga-acopio.mjs` en k6 2.4.0 con 11 escalones (50 a 1300 req/s; 5 s subida, 25 s meseta) repartidos en 5000 clientes simulados para evitar el límite de 300 req/min por IP. `scripts/codo-carga.py` calcula las mesetas. |
| Resultado | Hasta 900 req/s atiende el 100 % con p50 de 2 a 3 ms y p95 de 3 a 23 ms. Desde 1000 req/s el rendimiento se estabiliza cerca de 950 req/s, el p50 sube a 1,6 s y el p95 a 2,4 s, sin errores HTTP. La CPU de la API llegó a ~120 % (cuello en Node). El codo está entre 900 y 1000 req/s, por encima de la meta de 200 ms en saldos. |
| Evidencia | `evidencia/carga/codo.png`, `codo.csv`, resumen de k6 y muestreo de CPU (confirmado en corrida previa de 8 escalones). |

![Gráfico del codo: latencia y rendimiento por escalón de carga](evidencia/carga/codo.png)

El p95 de 26 ms en el primer escalón corresponde al arranque en frío de la API tras una pausa.

**Fiabilidad: restauración desde respaldo.**

| Elemento | Contenido |
|---|---|
| Atributo y riesgo | Recuperación de datos. Si se pierde el volumen de PostgreSQL se pierden el inventario y la bitácora; el riesgo es contar con respaldos sin probar. |
| Condiciones | Base del Compose local con datos de demo (140 movimientos, 724 filas de bitácora, 27 usuarios, 22 migraciones y 6 disparadores) restaurada en un PostgreSQL 16 vacío. |
| Procedimiento | Respaldo en texto plano con `pg_dump` (según `docs/06-operacion/despliegue.md`) y restauración con `psql -v ON_ERROR_STOP=1`. Comparación de seis métricas antes y después, más prueba de permisos del rol `acopio_app` sobre la bitácora. |
| Resultado | Respaldo en 0,35 s (915 KB) y restauración en 0,89 s sin errores. Las seis métricas coinciden (incluido el saldo de 4000 unidades de un acopio de referencia). `acopio_app` pudo insertar en la bitácora y recibió `permission denied` al intentar `UPDATE`. |
| Evidencia | `evidencia/restauracion/` (consulta SQL, cifras previas y posteriores, y prueba de permisos). |

**Seguridad: límite de intentos por cliente.** En la prueba de carga, a 120 req/s desde una sola IP, 902 de 2703 peticiones recibieron `429`; repartidas en 1000 clientes, ninguna. En inicio de sesión, `autenticacion.int.test.ts` verifica que el sexto intento en un minuto devuelve `429`.

**Usabilidad con agentes de IA.**

Por decisión de Joseph (P-099), la evaluación se realizó con siete agentes de IA sin conocimiento previo de Acopio en lugar de usuarios reales, cada uno con un perfil distinto, para comprobar si alguien nuevo completa los flujos solo viendo la pantalla. No se aplicó cuestionario SUS porque los agentes no evalúan satisfacción.

| Elemento | Contenido |
|---|---|
| Atributo y riesgo | Usabilidad del portal público, flujo del Donador y consola por rol. Riesgo: abandono al donar o errores operativos al registrar entregas. |
| Condiciones | API 1.0.0 en Compose local, web en desarrollo con `seed:demo`, pantalla móvil de 360 × 640 (3 y 4 de diciembre). Un agente a la vez, viendo solo la interfaz. |
| Procedimiento | Portal (`usabilidad/guion-de-usabilidad.md`): Marta (62 años), Santiago (20 años, voluntario) y Claudia (40 años, escéptica) buscaron necesidades, prepararon y siguieron donaciones y reservaron turnos. Consola: cuatro agentes ejecutaron tareas propias de cada rol con las cuentas demo: Joseph (Operador), Alejandra (Receptora), Michael (Auditor) y Laura (perfil dado al agente con la cuenta de Administrador). Ningún integrante del equipo intervino. |
| Resultado | Los siete entendieron la plataforma y completaron las 25 tareas. Solo Santiago necesitó ayuda porque la base local no tenía jornadas futuras; tras publicarlas terminó solo. |
| Evidencia | `usabilidad/registro.csv` (errores, ayuda requerida, observaciones y sugerencias por agente). |

Principales hallazgos registrados en P-100 para corrección:

- En el paso 2 de donación, los acopios muestran «cerrado ahora» sin horario ni indicación de si reciben entregas, y el acopio aparece preseleccionado (Marta, Claudia).
- Botones deshabilitados («Reservar», «Rechazar comprobante», «Marcar 0 como resueltas») no indican qué campo falta para activarse (Santiago, Michael, Alejandra).
- Controles como «No recibir», «Ya se resolvió» y la vista «Lista» solo responden al tocar su texto y no el control completo (Joseph, Alejandra, Santiago).
- Acciones de consola sin confirmación visible: registrar entrada reinicia la cantidad a 0 y aprobar traslado no indica dónde queda la remisión (Joseph, Laura).
- Un comprobante rechazado muestra «No se pudo conciliar», lo que llevó al Auditor a creer que el rechazo falló (Michael).
- «Verificada por el equipo de Acopio» no informa quién verificó la causa ni qué criterios se revisaron (Claudia).

### 2c. Flujo de CI/CD

El repositorio usa dos workflows en `.github/workflows/`: `ci.yml` en cada pull request y push a `main`, y `entrega.yml` al crear una etiqueta `vX.Y.Z` (o manualmente sobre una etiqueta anterior para revertir).

| Requisito de la guía | Implementación |
|---|---|
| Activación automática | `pull_request` y `push` a `main` (`ci.yml`); etiqueta `v*` (`entrega.yml`) |
| Obtención del código | `actions/checkout` |
| Herramientas y dependencias | Bun 1.3.11, Node 22 (`.nvmrc`) y `bun install --frozen-lockfile` |
| Servicios de prueba | PostgreSQL 16 como `service` con healthcheck |
| Ejecución de suites | Lint, tipos, límites entre módulos, colores, unitarias e integración |
| Reporte de fallos | Cualquier paso fallido marca el check en rojo y bloquea la fusión |
| Evidencia y reportes | Reportes JUnit de las cuatro suites guardados 90 días como artifact, incluso si fallan |
| Identificación del entregable | La etiqueta debe coincidir con la versión de `apps/api/package.json`; si difieren, falla |
| Construcción reproducible | `docker build` de `acopio-api:<versión>` y `acopio-web:<versión>` con `bun.lock` congelado |
| Despliegue con aprobación | El job `desplegar` exige aprobación de Joseph en el environment `produccion`, mueve la rama `produccion` al commit verificado y dispara Dokploy |
| Comprobación posterior | El job `comprobar` consulta `/api/salud` hasta recibir la versión etiquetada y verifica la portada |

La entrega inicial de `v1.0.0` corrió el 29 de noviembre (run `46343068471`): tras la aprobación de Joseph, `produccion` avanzó a `78218ca`, Dokploy desplegó y `comprobar` confirmó la versión 1.0.0 en el intento 8 (portada en 0,11 s). Dos intentos previos habían fallado con `403` por el Bot Fight Mode de Cloudflare sobre las IPs de GitHub Actions, lo que se resolvió desactivándolo en las dos zonas; mientras tanto se usó el despliegue manual documentado en `docs/06-operacion/despliegue.md`. La trazabilidad une etiqueta, commit, `package.json` y el campo `version` de `/api/salud`.

## 3. Registro documental del Sprint 3

### 3a. Sprint Planning

La Planning prevista para el 2 de noviembre no se realizó como reunión formal; este registro se reconstruyó a partir de los issues y pull requests del sprint para validarlo en la reunión de seguimiento. El 30 de noviembre se actualizó el tablero del Project (PRs e issues cerrados en Done; ceremonias en In Progress).

| Elemento | Descripción |
|---|---|
| Sprint Goal | Entregar Acopio v1.0.0 verificada y desplegada: cerrar historias parciales, proteger registro y reservas contra bots, mantener saldos bajo 200 ms y reunir la evidencia de calidad del curso. |
| Historias seleccionadas | HU-05 (aviso de datos con más de 6 horas sin movimiento), HU-07 (registro de Donador con captcha), HU-04 (cola sin conexión aislada por usuario) y HU-01 (ficha de punto RedAcopio). |
| Tareas técnicas | Captcha ALTCHA (#189, #190), rendimiento de saldos (#192), SMTP Hostinger y purga (#193), cola sin conexión (#194), versión/reportes/CI-CD (#197), carga, restauración, diagramas y ADR-0026. |
| Responsables iniciales | Reparto planificado: Joseph (arquitectura y código), Brayan (requisitos y revisión UI), Alejandra (coordinación y documento), Michael (pruebas y despliegue). En la práctica, Joseph ejecutó el código y las pruebas del sprint. |
| Dependencias y riesgos | Servidor VPS con Dokploy (#26), credenciales SMTP de Hostinger, aislamiento de la prueba de carga respecto al servidor demo (P-090) y disponibilidad de participantes para usabilidad antes del 4 de diciembre. |
| Definition of Done | Criterios del Sprint 2 más dos reglas: el cambio queda en una versión etiquetada y se verifica en el servidor tras desplegar. |

### 3b. Daily Scrum

La reunión de seguimiento del Sprint 3 se realiza antes del 4 de diciembre y se respalda con captura o fotografía del encuentro.

| Integrante | ¿Qué terminé desde el último seguimiento? | ¿Qué haré a continuación? | ¿Qué bloqueo o ayuda necesito? |
|---|---|---|---|
| Joseph | Revisé pendientes, configuré y contraté el servicio de correo para pruebas y uso diario, optimicé consultas con análisis de rendimiento, y configuré protección anti-bots y rate limit en el login y otras funciones. | Preparar los escenarios y agentes auditores para revisar la plataforma en busca de problemas y errores. | No cuento con personas disponibles para probar la aplicación; la socialización previa fue exploratoria y dejó poca retroalimentación para este sprint. |
| Brayan | Pendiente: se llena en la reunión | | |
| Alejandra | Pendiente: se llena en la reunión | | |
| Michael | Pendiente: se llena en la reunión | | |

### 3c. Sprint Review y retrospectiva

La Review se realizó sobre la versión desplegada en el servidor de pruebas (`v1.0.0` el 29 de noviembre con `entrega.yml` y actualizada a `v1.1.2` el 4 de diciembre), respaldada por los recorridos de §2a y las capturas en vivo.

| Historia | ¿Se cumplió? | Observaciones y criterios pendientes |
|---|---|---|
| HU-05 Ver qué sobra y qué falta | Sí | Criterio 2 cerrado: tras 6 horas sin movimientos, la fila avisa «puede no estar al día» con ícono y texto (`Inventario.test.tsx`). |
| HU-07 Preparar una donación que pueda demostrar | Sí | Los tres criterios se mantienen, ahora con captcha en el registro del Donador. `donador.mjs` pasó 7 de 7. |
| HU-04 Registrar sin frenar la fila | Sí | La cola sin conexión aísla entradas por usuario en un mismo dispositivo (`cola.test.ts`). |
| HU-01 Saber qué comprar antes de salir | Sí | Criterio 2 cumplido con RedAcopio: la ficha muestra fuente, enlace y antigüedad. Quedan cuatro puntos de RF-RED-011 fuera de esta historia (P-076). |

Capturas del servidor de pruebas del 4 de diciembre en móvil (360 × 640) con la versión 1.1.2 desplegada, usando datos existentes de la demo:

![Versión 1.1.2 en /api/salud](evidencia/review/salud.png)
![HU-01: ficha de un punto de RedAcopio con su fuente, su enlace y su antigüedad](evidencia/review/review-hu01-ficha-redacopio.png)
![HU-07: registro del Donador, con el captcha al enviar](evidencia/review/review-hu07-registro-donador.png)
![HU-07: seguimiento del folio ACO-2026-DEMB2, ya conciliado](evidencia/review/review-hu07-seguimiento.png)
![HU-05: inventario con el aviso de más de 6 horas sin movimientos](evidencia/review/review-hu05-inventario.png)
![HU-04: Entrada rápida del Operador](evidencia/review/review-hu04-entrada.png)

#### Retrospectiva

Aportes de Joseph, pendientes de complementar con el equipo en la reunión de seguimiento.

**¿Qué funcionó bien?** Las pruebas de carga con k6 y las gráficas de respuesta salieron bien: la API sostuvo entre 850 y 900 consultas simultáneas por segundo. Es un resultado alentador que todavía se puede mejorar en otra versión.

**¿Qué dificultó el desarrollo, las pruebas o la entrega?** La entrega presentó varios tropiezos porque estaba acostumbrado al despliegue directo en Dokploy y no había configurado despliegues desde GitHub. Normalmente bastaba fusionar un PR en la rama publicada para que el contenedor se actualizara solo.

**¿Qué aprendimos?** A usar simuladores de carga, leer gráficas de codo y montar un flujo de CI/CD sin depender del panel de Dokploy. También sirvió trabajar con pruebas conjuntas como filtro de revisión, ya que ayudaron a detectar 2 errores de integración durante el paso de la versión 1.0.0 a la 1.1.0.

**¿Qué acción concreta aplicaremos en futuros proyectos?** Correr pruebas de carga apenas haya un producto mínimo viable, porque que una función ande no garantiza que aguante múltiples usuarios a la vez. También optimizar consultas y uso de recursos desde temprano y automatizar las copias de seguridad con GitHub Actions.

## 4. Vista de componentes y conectores

Muestra los módulos de la API, sus conectores, las interfaces ofrecidas y requeridas y los sistemas externos (fuente: `docs/02-arquitectura/diagramas/componentes-y-despliegue.html`). La estructura no cambió entre 1.0.0 y 1.1.2.

![Componentes y conectores de Acopio](../../assets/diagramas/arquitectura-05-componentes-y-conectores.png)

### ADR-003 · Los componentes colaboran por interfaces inyectadas

Registrado como ADR-0026 en el repositorio (`docs/02-arquitectura/adr/ADR-0026-componentes-por-interfaces-inyectadas.md`), ya que los números 0001 a 0025 estaban asignados.

| Elemento | Contenido |
|---|---|
| Título y estado | Los componentes colaboran por interfaces inyectadas. Aceptada, vigente desde v1.0.0. |
| Contexto | La API integra servicios externos (Supabase Auth, SMTP Hostinger, Nominatim, RedAcopio y Garage), las pruebas de integración corren en CI sin salida a Internet, conviven dos modos de autenticación (local y Supabase) y `identidad` necesita validar ubicaciones sin crear ciclo con `acopios`. |
| Decisión | Toda colaboración que cruza un límite usa una interfaz y un token de inyección de NestJS (`ProveedorIdentidad`, `Almacen`, `Geocodificador`, `FuenteAcopios` y `VerificadorUbicaciones`). La web consume la API por REST según el contrato OpenAPI. Ningún módulo de dominio importa SDKs externos y `dependency-cruiser` bloquea en CI los imports fuera de la matriz permitida. |
| Alternativa considerada | Invocar SDKs o URLs directamente con condicionales por entorno, o separar las integraciones en microservicios (descartado por tamaño del equipo y del servidor, ADR-0008). |
| Justificación | Las pruebas sustituyen adaptadores reales por falsos (`apps/api/test/app-prueba.ts`) contra PostgreSQL real sin red. Cambiar proveedor de identidad solo requiere cambiar `AUTH_PROVEEDOR` (P-025), e invertir la dependencia con `VerificadorUbicaciones` evita ciclos (RNF-13). |
| Consecuencias | Ventajas: cambio aislado de proveedor, pruebas sin red y límites verificados en CI. Costos: cada interfaz añade archivo y token, un registro faltante falla al arrancar y no al compilar, y los adaptadores falsos pueden divergir de Nominatim o Supabase (que se validan en el servidor). |
| Evidencia | Interfaces: `proveedor-identidad.ts`, `almacen.ts`, `geocodificacion.ts`, `fuente-acopios.ts` y `verificador-ubicaciones.ts`. Adaptadores: `proveedor-local.ts`, `proveedor-supabase.ts`, `almacen-s3.ts`, `almacen-memoria.ts` y `fuentes/redacopio/`. Registro en `*.module.ts` y reglas en `apps/api/.dependency-cruiser.cjs`. |

## 5. Despliegue

La aplicación corre en un VPS con Docker y Dokploy y hoy sirve la versión 1.1.2. Desde la 1.0.0 cambiaron pantallas de la web y los Dockerfiles, pero los componentes, los contenedores y la red siguen iguales.

| Elemento | Contenido |
|---|---|
| Dirección de acceso | <https://acopio.josephqaz.dev> |
| Versión desplegada | 1.1.2, verificada en `/api/salud` el 4 de diciembre de 2026 |
| Credenciales y guía de prueba | Existe una cuenta demo por rol (Administrador, Operador, Auditor, Receptor y Donador). Las contraseñas se entregan al docente por el chat del curso, fuera del repositorio y de este documento. Los casos por rol están en `docs/06-operacion/escenarios-por-rol.md`. |
| Procedimiento de despliegue | Al crear una etiqueta `vX.Y.Z`, `entrega.yml` verifica y construye las imágenes. Tras la aprobación de Joseph en `produccion`, la rama `produccion` avanza al commit verificado y Dokploy levanta `infra/docker-compose.yml`. |
| Datos persistentes | Volúmenes Docker en el VPS: `pgdata` (PostgreSQL), `garagemeta` y `garagedata` (fotos en Garage) y `llaves`. Cuentas en Supabase Auth. Respaldo diario con `pg_dump` y `rclone`. |
| Comprobación posterior | El job `comprobar` verifica la versión en `/api/salud` y la carga de la portada; luego se ejecuta `validacion-general.mjs` contra el servidor. |
| Recuperación o retorno | Ejecutar `entrega.yml` sobre la etiqueta anterior. Si hubo migraciones en la versión retirada, restaurar primero el respaldo de PostgreSQL con el procedimiento probado en §2b. |

Con la caché de Docker y una imagen de API más liviana (PR #205, entrega v1.1.1, run `46410259594`), el despliegue en Dokploy bajó de 4 min 23 s (v1.1.0) a 2 min 19 s (v1.1.1), 2 min 4 s menos (47 %). Desde Internet solo se entra a Traefik por el puerto 443; PostgreSQL, Garage y la API no exponen puertos y las fotos pasan por la API (ADR-0017).

![Despliegue de Acopio](../../assets/diagramas/arquitectura-06-despliegue.png)
