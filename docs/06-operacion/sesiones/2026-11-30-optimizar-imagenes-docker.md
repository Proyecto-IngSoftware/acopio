---
title: "Sesión 2026-11-30 · Construcción de imágenes de Acopio"
type: informe
tags: [operacion, sesion, despliegue]
estado: vigente
actualizado: 2026-11-30
---

# Sesión 2026-11-30 · Construcción de imágenes de Acopio

El log de Dokploy para la v1.1.0 registra 43,4 s de instalación, 49,6 s de compilación de la API,
28,5 s al copiar `node_modules` y 92,7 s al exportar y desempaquetar la imagen. Los cuatro
pasos preceden al arranque de los contenedores. El salto de v1.0.0 a v1.1.0 cambió los
manifiestos de API y web sin cambiar `bun.lock`.

## Qué cambió

- Los dos Dockerfile construyen con copias de los manifiestos sin `version`. La API recibe el
  manifiesto original en la última capa de archivos, de donde `/api/salud` lee la versión.
- La imagen final de la API usa la instalación de producción de `@acopio/api` y el código
  compilado de `@acopio/shared`. Prisma y `dotenv` se declaran como dependencias de producción
  porque se usan durante las migraciones y el seed.
- La [guía de despliegue](../despliegue.md#diagnóstico-de-arranque) explica cómo distinguir la
  construcción del arranque. Dokploy sigue construyendo las imágenes desde el repositorio.

## Pruebas

- Se construyeron ambas imágenes a partir del mismo código y se repitió la construcción
  cambiando solo `1.1.0` por `1.1.1` en los dos manifiestos de una copia de prueba.
  El Compose original tardó 148,4 s y volvió a instalar y compilar. El optimizado tardó
  3,2 s y recuperó de caché ambas instalaciones, ambas compilaciones y la copia de
  `node_modules` de producción. Son dos mediciones locales con caché previa.
- Docker informó 1.051.409.012 bytes para la imagen original de la API y 669.598.035 bytes
  para la nueva, una reducción del 36,3 %.
- El Compose aislado aplicó 22 migraciones en una base vacía, preparó Garage, creó los datos
  base y de demo con autenticación local y sirvió la portada por nginx. La ruta `/api/salud`
  devolvió `1.1.0`. Tras recrear la API con la imagen de prueba, devolvió `1.1.1`, con las
  migraciones al día y el administrador existente.
- La misma imagen respondió en modo `production` con configuración de Supabase de prueba.
  Se comprobó salud y acceso a PostgreSQL. Las 118 huellas SHA-256 de los archivos web
  servidos por nginx coincidieron entre las dos imágenes.
- Pasaron lint, tipos, dependency-cruiser, la revisión de colores, 1.488 pruebas unitarias y
  567 de integración en un PostgreSQL separado. El recorrido general en Chromium pasó 57 de 57
  con correo desactivado, sin errores de página ni respuestas 5xx.
- En una construcción inicial, Bun rechazó la integridad del tarball de `rxjs@7.8.2`. El
  reintento pasó con el mismo Dockerfile y lockfile, con la comprobación de integridad activa.

## Pendiente

- Medir el tiempo real de Dokploy en la próxima entrega aprobada. [Fila 18 del plan de acción](../../05-planes/plan-de-accion.md#cierre-del-23-de-noviembre-al-6-de-diciembre).
