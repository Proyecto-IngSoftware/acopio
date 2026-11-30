# syntax=docker/dockerfile:1
# API de Acopio (D-01): Bun instala y construye; Node 22 ejecuta.
# Las imágenes de Bun y Node usan Debian trixie: el motor de migraciones de Prisma que se
# descarga al construir tiene que servir al ejecutar.
# Contexto de construcción: la raíz del monorepo.

FROM oven/bun:1.3 AS manifiestos-sin-version
WORKDIR /app
COPY apps/api/package.json apps/api/
COPY apps/web/package.json apps/web/
# La versión de entrega se lee del manifiesto original al ejecutar la API.
RUN bun -e 'for (const ruta of Bun.argv.slice(1)) { const manifiesto = await Bun.file(ruta).json(); delete manifiesto.version; await Bun.write(ruta, JSON.stringify(manifiesto)); }' \
  apps/api/package.json apps/web/package.json

FROM oven/bun:1.3 AS manifiestos
WORKDIR /app
COPY package.json bun.lock ./
COPY --from=manifiestos-sin-version /app/apps/ apps/
COPY packages/shared/package.json packages/shared/
COPY packages/ui-tokens/package.json packages/ui-tokens/

FROM manifiestos AS dependencias-produccion
RUN bun install --frozen-lockfile --production --filter @acopio/api

FROM manifiestos AS construccion
RUN bun install --frozen-lockfile
COPY tsconfig.base.json ./
COPY prisma prisma
COPY packages/shared packages/shared
COPY --exclude=package.json apps/api apps/api
WORKDIR /app/apps/api
RUN bun run db:generar && bun run build

FROM node:22-trixie-slim AS ejecucion
ENV NODE_ENV=production
# Prisma detecta la plataforma por OpenSSL; la imagen slim no lo trae
RUN apt-get update && apt-get install -y --no-install-recommends openssl \
  && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=dependencias-produccion /app/node_modules node_modules
COPY --from=dependencias-produccion /app/apps/api/node_modules apps/api/node_modules
COPY --from=construccion /app/package.json package.json
COPY --from=construccion /app/prisma prisma
COPY --from=construccion /app/packages/shared/package.json packages/shared/package.json
COPY --from=construccion /app/packages/shared/dist packages/shared/dist
COPY apps/api/prisma.config.ts apps/api/
COPY --from=construccion /app/apps/api/dist apps/api/dist
COPY --chmod=755 apps/api/arrancar.sh apps/api/arrancar.sh
WORKDIR /app/apps/api
# Carpeta de las llaves del adaptador local; el volumen hereda el dueño
RUN mkdir /llaves && chown node:node /llaves
COPY apps/api/package.json ./
USER node
EXPOSE 3000
HEALTHCHECK --interval=15s --timeout=3s --retries=5 \
  CMD node -e "fetch('http://127.0.0.1:3000/api/salud').then(r=>process.exit(r.ok?0:1),()=>process.exit(1))"
# Migraciones y seed opcionales antes de levantar (MIGRAR_AL_ARRANCAR, SEMBRAR_AL_ARRANCAR)
ENTRYPOINT ["./arrancar.sh"]
CMD ["node", "dist/main.js"]
