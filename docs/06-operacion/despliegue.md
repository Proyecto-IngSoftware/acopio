---
title: "Despliegue"
type: operacion
tags: [operacion]
estado: vigente
actualizado: 2026-11-30
---

# Despliegue

Todo va en contenedores. El equipo clona y ejecuta `docker compose up`.

---

## Servicios

```yaml
# infra/docker-compose.yml

services:
  db:        postgres:16-alpine   volumen: pgdata · crea el rol acopio_app al iniciar
  api:       apps/api/Dockerfile  oven/bun construye, node:22-trixie-slim ejecuta
                                  (Bloque 0, D-01) · volumen: llaves
  storage:   dxflrs/garage        volúmenes: garagemeta, garagedata · compatible con S3
                                  (ADR-0012)
  web:       apps/web/Dockerfile  oven/bun construye, nginx:1.28-alpine sirve el build
                                  de Vite y reenvía /api a la API (apps/web/nginx.conf)
```

No hay un servicio `proxy`. En el VPS, Traefik (incluido en Dokploy) recibe el dominio y
lo entrega a `web`; `web` sirve la interfaz y pasa `/api` a `api` por la red interna. Así
la web y la API comparten origen, que es lo que piden la cookie `SameSite=Strict` y el
control de `Origin` ([ADR-0014](../02-arquitectura/adr/ADR-0014-sesion-en-cookie.md)).

**Dos roles de base de datos.** `acopio_owner` es el dueño: corre las migraciones y el
*seed*. `acopio_app` es el de la API: no puede modificar ni borrar la bitácora. La API
recibe `DATABASE_URL` con `acopio_app`; las migraciones, `DATABASE_URL_OWNER`.

**Supabase Auth es externo**, en la nube. No hay contenedor para él.

## Enrutamiento

```
/          → web (nginx, con index.html para cualquier ruta de la SPA)
/api/*     → web → acopio-api:3000
```

nginx resuelve `acopio-api` con el DNS de Docker en cada petición. Al volver a desplegar, la
API cambia de IP y nginx la sigue encontrando. `acopio-api` es un alias que la API solo tiene
en la red de este Compose. El nombre del servicio, `api`, no sirve: en Dokploy, `web` está
también en la red compartida, donde otro servicio puede llamarse igual, y nginx terminaría
reenviando allá. Con el alias, si la API de acopio no está, nginx responde 502. También reenvía a la API la IP del cliente que
puso Traefik, para que el límite de intentos por IP cuente a cada cliente por separado.
Acepta cuerpos de hasta 9 MB porque las fotos llegan a 8 MB.

**El almacenamiento no se expone jamás.** Todo archivo pasa por la API, que revisa el
permiso, lee el objeto de Garage y entrega los bytes
([ADR-0017](../02-arquitectura/adr/ADR-0017-factura-servida-por-la-api.md)). Garage escucha
solo en la red interna de Docker; el puerto 3900 se publica únicamente en el perfil de
desarrollo.

## Variables de entorno

Un `.env` en la raíz. Nunca se versiona; sí se versiona `.env.example`.

```bash
# Base de datos
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_DB=acopio
DATABASE_URL=postgresql://...

# Supabase — SOLO autenticación
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_ANON_KEY=          # público, puede ir al frontend
SUPABASE_SERVICE_ROLE_KEY=  # SECRETO · SOLO BACKEND · nunca VITE_*
SUPABASE_JWKS_URL=https://xxxx.supabase.co/auth/v1/.well-known/jwks.json

# Almacenamiento: Garage, compatible con S3 (ADR-0012)
GARAGE_RPC_SECRET=          # openssl rand -hex 32
GARAGE_ADMIN_TOKEN=         # openssl rand -base64 32
S3_ENDPOINT=http://storage:3900
S3_REGION=garage
S3_BUCKET=comprobantes
S3_ACCESS_KEY=              # GK + 24 hexadecimales: echo GK$(openssl rand -hex 12)
S3_SECRET_KEY=              # openssl rand -hex 32

# Custodia (Bloque 3), con sus valores por defecto
PREPARADA_VIGENCIA_DIAS=7
PREPARADAS_MAXIMO=5
FACTURA_RETENCION_MESES=12

# Correo
SMTP_HOST=
SMTP_USER=
SMTP_PASSWORD=
CORREO_REMITENTE=

# Aplicación
APP_URL=https://...          # base de los enlaces de invitación
NODE_ENV=production
AUTH_PROVEEDOR=supabase      # local | supabase. «local» solo en desarrollo (P-025)
```

### La regla que no se rompe

**`SUPABASE_SERVICE_ROLE_KEY` vive solo en el contenedor `api`.**

Puede crear y borrar cualquier usuario. Nunca en `apps/web`, nunca en una variable
con prefijo `VITE_` —Vite las incrusta en el paquete que descarga el navegador—,
nunca en el repositorio.

Antes de cada despliegue: barrido de secretos sobre el árbol de trabajo.

## Producción — VPS con Dokploy

**Decisión (P-005, 2026-09-12):** el despliegue de referencia es un VPS con
[Dokploy](https://dokploy.com) — PaaS autoalojado, de código abierto, construido
sobre Docker y Traefik. Gestiona el mismo `infra/docker-compose.yml` sin
reescribirlo: se registra como proyecto tipo *Compose* y Dokploy hace el resto.

**Requisitos del VPS:** 2 vCPU / 4 GB RAM como mínimo cómodo. Con 1 vCPU / 2 GB
funciona, pero con riesgo real de quedarse sin memoria al construir la imagen de
`api`.

**Qué resuelve que antes había que hacer a mano:**

- **Dominio y HTTPS.** Traefik —incluido en Dokploy— emite el certificado con Let's
  Encrypt al agregar el dominio desde su panel. El servicio `proxy: nginx:alpine`
  deja de hacer falta en producción: Dokploy enruta directo hacia `web` y `api` con
  las mismas reglas (`/` → web, `/api` y `/files` → api).
- **Redeploy sin repartir la llave del servidor.** El panel web de Dokploy deja ver
  logs y volver a desplegar sin que los cuatro necesiten acceso SSH al VPS.
- **Backups y monitoreo básicos**, que complementan —no reemplazan— la rutina de
  `pg_dump` / `rclone sync` de [Respaldos](#respaldos).

**Pasos:**

```
1  Aprovisionar el servidor y el dominio          (P-005, resuelto: servidor de pruebas propio)
2  Instalar Dokploy con su script oficial          <10 min, servidor en blanco
3  Crear un servicio tipo Compose: repositorio del proyecto, rama produccion,
   Compose Path ./infra/docker-compose.yml (sin docker-compose.dev.yml),
   despliegue automático apagado (ver «Entrega de una versión»)
4  Cargar las variables de entorno desde el panel de Dokploy,
   no en un .env versionado (ver «Variables en Dokploy»)
5  Agregar un dominio al servicio web, puerto 80, path /, HTTPS con
   Let's Encrypt. La API no necesita dominio propio: le llega por web
6  Ejecutar el «Primer arranque» de abajo, una sola vez
```

### Variables en Dokploy

El panel guarda las variables en `infra/.env` dentro del clon y Dokploy despliega con
`docker compose -p <appName> --env-file infra/.env -f ./infra/docker-compose.yml`. Solo
hacen falta las que lee `infra/docker-compose.yml`. `DATABASE_URL`, `DATABASE_URL_OWNER`,
`S3_ENDPOINT`, `AUTH_LLAVES_DIR` y `API_PUERTO` las arma el propio Compose.

```bash
POSTGRES_USER=acopio_owner
POSTGRES_PASSWORD=             # openssl rand -hex 24 (va dentro de una URL: solo hexadecimal)
POSTGRES_DB=acopio
APP_DB_PASSWORD=               # openssl rand -hex 24; el rol se crea una vez, con el volumen
NODE_ENV=production
APP_URL=https://<dominio>      # origen exacto, sin / al final
AUTH_PROVEEDOR=supabase
SUPABASE_URL=https://<ref>.supabase.co          # sin / al final: con ella se valida el emisor
SUPABASE_JWKS_URL=https://<ref>.supabase.co/auth/v1/.well-known/jwks.json
SUPABASE_ANON_KEY=             # la publicable (sb_publishable_...)
SUPABASE_SERVICE_ROLE_KEY=     # secreta; solo en este panel
GARAGE_RPC_SECRET=             # openssl rand -hex 32 (64 hexadecimales)
GARAGE_ADMIN_TOKEN=            # openssl rand -base64 32
S3_REGION=garage
S3_BUCKET=comprobantes
S3_ACCESS_KEY=                 # echo GK$(openssl rand -hex 12) (GK y 24 hexadecimales)
S3_SECRET_KEY=                 # openssl rand -hex 32 (64 hexadecimales)
CORREO_ACTIVO=true
SMTP_HOST=smtp.hostinger.com   # Hostinger Mail. Confirma el producto y el host en hPanel
SMTP_PORT=465
SMTP_USER=contacto@josephqaz.dev
SMTP_PASSWORD=                 # contraseña del buzón, solo en Dokploy
SMTP_SEGURO=true               # TLS desde que se abre la conexión
CORREO_REMITENTE="Acopio <contacto@josephqaz.dev>"
SEED_ADMIN_USUARIO=admin
SEED_ADMIN_NOMBRE=Administrador
SEED_ADMIN_CORREO=
SEED_ADMIN_CONTRASENA=         # cambiarla al primer ingreso
MIGRAR_AL_ARRANCAR=true        # migraciones antes de levantar la API
SEMBRAR_AL_ARRANCAR=true       # seed base antes de levantar la API
SEMBRAR_DEMO_AL_ARRANCAR=true  # la demo, solo en el servidor de pruebas
CAPTCHA_LLAVE=                 # openssl rand -hex 32; sin ella la API no arranca (ADR-0024)
DEMO_CONTRASENA=               # contraseña de las cuentas de la demo; nunca la del repositorio
```

Con `CORREO_ACTIVO=false` la API no encola ni envía correo, y al arrancar lo avisa en el log.
Las invitaciones y los restablecimientos se comparten con el enlace que muestra la consola.
Un Donador que se registra solo no recibe el enlace para confirmar su correo.
Con el correo activo, la API exige `SMTP_PASSWORD` si se define `SMTP_USER`.

### Correo de Acopio con Hostinger

En hPanel abre **Emails → Administrar → Conectar aplicaciones y dispositivos**
y revisa la configuración manual. Usa la dirección completa de un buzón real como
`SMTP_USER` y esa misma dirección en `CORREO_REMITENTE`. El buzón de Acopio es
`contacto@josephqaz.dev`. Usa su contraseña de correo en Dokploy. Hostinger admite
enviar desde el alias `no-reply@josephqaz.dev` en Webmail.
[Configuración SMTP](https://www.hostinger.com/support/4305847-set-up-hostinger-email-on-your-applications-and-devices/) ·
[Alias de Hostinger](https://www.hostinger.com/support/how-to-send-emails-from-an-email-alias-using-hostinger-mail-web-app/)

Si el panel indica Titan Email, usa `smtp.titan.email` con el mismo puerto 465 y
`SMTP_SEGURO=true`. Si hay un problema de conectividad con el puerto 465, ambos
proveedores ofrecen el 587 con STARTTLS, que en Acopio se configura con
`SMTP_SEGURO=false`. [Configuración de Titan Email](https://www.hostinger.com/support/5966022-how-to-get-email-account-configuration-details-for-titan-email-at-hostinger/)

Contrasta los registros del dominio con hPanel y comprueba SPF, DKIM y DMARC en
las cabeceras de un mensaje recibido. Revisa también la cuota del plan del
buzón antes de liberar correo acumulado.
[Configuración de DNS](https://www.hostinger.com/support/8671319-set-up-a-domain-for-hostinger-email-manually/) · [Límites de envío](https://www.hostinger.com/support/4625828-parameters-and-limits-of-hostinger-email/)

Después de redesplegar, ejecuta esta comprobación en el contenedor `api`, desde
`/app/apps/api`. `verify()` comprueba la conexión y la autenticación SMTP con
las variables del contenedor, sin enviar un mensaje. Puedes realizar la
comprobación con `CORREO_ACTIVO=false` en un entorno de pruebas.

```sh
node <<'NODE'
const { createTransport } = require('nodemailer');
const { leerEntorno } = require('./dist/config/entorno.js');
const entorno = leerEntorno();
if (!entorno.SMTP_HOST || !entorno.SMTP_USER || !entorno.SMTP_PASSWORD) {
  console.error('Faltan el servidor SMTP o las credenciales del buzón.');
  process.exit(1);
}
const transporte = createTransport({
  host: entorno.SMTP_HOST,
  port: entorno.SMTP_PORT,
  secure: entorno.SMTP_SEGURO,
  requireTLS: !entorno.SMTP_SEGURO,
  connectionTimeout: 10_000,
  greetingTimeout: 10_000,
  auth: { user: entorno.SMTP_USER, pass: entorno.SMTP_PASSWORD },
});
transporte.verify()
  .then(() => console.log('SMTP autenticado.'))
  .catch(({ code, responseCode }) => {
    console.error('Falló la comprobación SMTP.', code ?? '', responseCode ?? '');
    process.exitCode = 1;
  })
  .finally(() => transporte.close());
NODE
```

Con `CORREO_ACTIVO=true`, comprueba la entrega con un destinatario autorizado y datos de prueba. La API
debe marcar el correo como `ENVIADO` y el buzón debe recibirlo con el remitente
y el enlace correctos. [Qué comprueba Nodemailer](https://nodemailer.com/smtp#verifying-the-configuration)

### Diagnóstico de arranque

Garage no arranca con un `GARAGE_RPC_SECRET` más corto (`Invalid RPC secret key: expected
32 bytes of random hex`). Si las dos llaves de S3 no sirven, la API no levanta y su log dice qué respondió Garage.
Si la API se reinicia en bucle, su log empieza por `Variables de entorno inválidas:` y
nombra la que falta.

En el log de Dokploy, los pasos hasta `Image ... Built` corresponden a la construcción
y exportación de las imágenes. Para medir el arranque, mira el log del contenedor de la API
desde las migraciones hasta que `/api/salud` responde con la versión esperada.

Los Dockerfile preparan los manifiestos de API y web sin el campo `version` para que BuildKit
pueda reutilizar las capas de instalación y compilación cuando solo sube la versión. La imagen
final de la API recibe el manifiesto original para `/api/salud`. Esa imagen instala solo las
dependencias de producción de `@acopio/api` y conserva Prisma y `dotenv` para migraciones y seed.
El primer build con estos Dockerfile crea las capas nuevas.

## Entrega de una versión

Desde la versión 1.0.0, Dokploy construye la rama `produccion`, y esa rama solo la
mueve el workflow `.github/workflows/entrega.yml`.

1. La versión está en `apps/api/package.json`, y la misma en `apps/web/package.json`.
   Se sube en un PR como cualquier cambio.
2. Con el PR fusionado, se crea la etiqueta sobre ese commit de `main`:
   `git tag v1.0.0 <sha> && git push origin v1.0.0`.
3. La etiqueta dispara `entrega.yml`, que tiene cuatro jobs:
   - `verificar` corre el mismo CI: lint, tipos, límites, unitarias e integración.
   - `identificar` comprueba que la etiqueta coincida con la versión de
     `apps/api/package.json` y construye `acopio-api:<versión>` y `acopio-web:<versión>`
     desde cero, para probar que la versión se construye. No se publican: Dokploy
     construye las suyas en el VPS desde el mismo commit.
   - `desplegar` espera la aprobación del environment `produccion` en GitHub. Una vez
     aprobado, mueve la rama `produccion` al commit de la etiqueta y le pide el
     despliegue a Dokploy por su API (`compose.deploy`).
   - `comprobar` consulta `https://acopio.josephqaz.dev/api/salud` cada 20 segundos,
     hasta 20 minutos, hasta que responda la versión de la etiqueta, y después carga
     la portada. Si la versión no llega, el run falla. Al repetir la entrega de una
     versión que ya está en el servidor, esta comprobación pasa enseguida y no
     prueba nada: en ese caso hay que mirar que termine el despliegue en el panel de
     Dokploy.
4. El resumen del run muestra la etiqueta, el commit, las imágenes y el resultado de
   la comprobación. Los JUnit de las pruebas quedan como artifact del run durante 90
   días.

La versión verificada y la desplegada se relacionan así: etiqueta, commit, versión
de `package.json` y campo `version` de `/api/salud`. Se puede revisar con
`curl https://acopio.josephqaz.dev/api/salud`.

Configuración que se hace una sola vez:

- En Dokploy, el servicio Compose apunta a la rama `produccion` con el despliegue
  automático apagado. Si queda encendido, el push del workflow y la llamada a la API
  despliegan dos veces.
- En GitHub, en Settings, Environments, `produccion`: Joseph como aprobador
  (*Required reviewers*) y tres secretos del environment. `DOKPLOY_URL` es la
  dirección del panel, `DOKPLOY_TOKEN` una API key creada en Settings, Profile de
  Dokploy, y `DOKPLOY_COMPOSE_ID` el id del servicio, que aparece en la URL de su
  página.
- En Cloudflare, el Bot Fight Mode apagado en las dos zonas: `maisonharmony.com`, donde está
  el panel de Dokploy, y `josephqaz.dev`, donde está Acopio. Encendido, responde 403 a las IPs
  de los runners de GitHub: primero falla `desplegar` en la llamada a `compose.deploy`, y
  después `comprobar` en `/api/salud`. En la zona del panel hay además una regla personalizada
  que salta la limitación de tasa, las reglas administradas, Super Bot Fight Mode y los
  controles de agente, integridad, nivel de seguridad y bloqueo de zona, solo para
  `dok.maisonharmony.com` y la ruta `/api/compose.deploy`. La ruta sigue pidiendo la API key.

Todo esto quedó configurado el 2026-11-29, y la entrega de `v1.0.0`
([run 46343068471](https://github.com/Proyecto-IngSoftware/acopio/actions/runs/46343068471))
pasó de punta a punta.

### Volver a una versión anterior

1. En GitHub, Actions, Entrega, Run workflow, y en *Use workflow from* se elige la
   etiqueta anterior. El run repite los mismos pasos y también pide aprobación.
2. Si la versión que se retira aplicó una migración, el código anterior puede no
   entender la base, y Prisma no deshace migraciones. En ese caso, antes de volver
   atrás se restaura el respaldo tomado antes del despliegue ([Restaurar desde
   respaldo](runbook.md#restaurar-desde-respaldo)).
3. Si GitHub Actions no está disponible, se hace a mano: `git push --force origin
   v1.0.0^{commit}:refs/heads/produccion` con la etiqueta que se quiere, y Deploy en
   el panel de Dokploy. Después, el mismo `curl` a `/api/salud`.

### Datos persistentes

Los datos viven en volúmenes de Docker del VPS, que un redespliegue no borra:
`pgdata` (PostgreSQL), `garagemeta` y `garagedata` (las fotos de facturas, recepciones
y presentaciones, en Garage) y `llaves` (las del adaptador local de identidad). Las
cuentas de usuario están en Supabase Auth, fuera del VPS. Los respaldos se describen
en [Respaldos](#respaldos).

## Perfil de desarrollo

Los comandos, desde la raíz del repositorio:

```bash
bun run servicios          # db, storage y mailpit
bun run servicios:todo     # además construye y levanta la api
bun run servicios:web      # el build de la web en nginx, en el 5173 (sin Vite corriendo)
bun run servicios:parar
bun run servicios:logs
```

Para desarrollar la API con recarga, se corre fuera de Docker:
`bun run --filter @acopio/api start:dev`.

**Puerto de la base.** El perfil de desarrollo publica PostgreSQL en el puerto que diga
`DB_PUERTO`, 5432 si no se define. En un equipo que ya tiene un PostgreSQL instalado
el 5432 está ocupado y el contenedor `db` no arranca (`address already in use`). Se
resuelve con `DB_PUERTO=5440` en `.env` y ese mismo puerto en `DATABASE_URL` y
`DATABASE_URL_OWNER`. Dentro de la red de Docker la API sigue hablando con `db:5432`;
el cambio solo afecta a lo que corre en el anfitrión: migraciones, seed y la API con
recarga.

`infra/docker-compose.dev.yml` sobrescribe:
- `api` con el puerto 3000 publicado y el correo hacia Mailpit
- `web` en el perfil `web`, publicado en el 5173: `servicios:todo` no lo levanta, porque ese
  puerto es el de Vite y el de `vite preview` en los recorridos
- Puertos de la base de datos y de la API S3 de Garage expuestos al anfitrión
- `mailpit`, que atrapa todo el correo SMTP y lo muestra en una bandeja web
- `AUTH_PROVEEDOR=local`

```bash
docker compose -f infra/docker-compose.yml \
               -f infra/docker-compose.dev.yml up
```

## Autenticación en desarrollo

**Decisión (P-025, 2026-09-28):** mientras el desarrollo es local, el login lo
resuelve la API con el adaptador `local`. No hace falta un proyecto de Supabase para
trabajar. Supabase Auth en la nube sigue siendo el proveedor de identidad
([ADR-0001](../02-arquitectura/adr/ADR-0001-supabase-solo-auth.md)).
Acopio conserva sus flujos de correo transaccional en su propia API.

| | Adaptador `local` | Adaptador `supabase` |
|---|---|---|
| Quién emite el JWT | La API, con RS256 | Supabase Auth |
| URL del JWKS | `http://api:3000/auth/.well-known/jwks.json` | `https://xxxx.supabase.co/auth/v1/.well-known/jwks.json` |
| Contraseñas | bcrypt en nuestra base | bcrypt en Supabase |
| Invitación, confirmación de Donador y restablecer acceso desde la consola | SMTP de la API con Mailpit en desarrollo | SMTP de la API con Hostinger en Dokploy |

El guard valida contra `SUPABASE_JWKS_URL` en los dos casos; lo único que cambia es la
URL.

**Pasar a Supabase:**

```
1  Crear el proyecto de Supabase (plan gratuito, cómputo Nano)
2  Configurarlo según «Configuración de Supabase», más abajo
3  Importar los usuarios con su UUID y su hash bcrypt por el API de administración
4  AUTH_PROVEEDOR=supabase y SUPABASE_JWKS_URL del proyecto
5  Probar login, confirmación de correo y restablecer contraseña
```

## Primer arranque

El contenedor de la API arranca con `apps/api/arrancar.sh`. Con `MIGRAR_AL_ARRANCAR=true`
aplica las migraciones pendientes como `acopio_owner` antes de levantar la API, y con
`SEMBRAR_AL_ARRANCAR=true` corre el seed base. Los dos pasos se repiten en cada arranque sin
cambiar nada cuando no hay trabajo pendiente: `No pending migrations to apply` y «el
administrador ya existía». Si un paso falla, la API no levanta, el contenedor se reinicia y
el error queda en su log. Por defecto las dos variables valen `false`, y en desarrollo se
corren a mano.

`SEMBRAR_DEMO_AL_ARRANCAR=true` corre además la demo (`seed:demo`) después del seed base.
Tampoco duplica nada al repetirse: cada parte revisa si ya existe antes de crear. Crea las
cuentas por rol y la del Donador de prueba con el proveedor de `AUTH_PROVEEDOR`, así que en
el servidor quedan en Supabase, todas con la contraseña de `DEMO_CONTRASENA`. Sin esa
variable, en producción la demo falla y la API no levanta. Si después se cambia
`DEMO_CONTRASENA`, las cuentas que ya existen conservan la anterior; se cambian en el panel
de Supabase. Si una corrida se corta entre crear la cuenta en Supabase y guardar el usuario
en la base, la siguiente falla nombrando el correo: se borra esa cuenta en el panel y se
vuelve a desplegar.

Garage también se prepara solo. Con `PREPARAR_ALMACEN_AL_ARRANCAR=true`, que el Compose deja
encendida, la API usa la API de administración de Garage (`GARAGE_ADMIN_TOKEN`) para asignar
la capacidad del nodo, registrar la llave de `S3_ACCESS_KEY` con su secreto, crear el bucket
y darle permisos. En el log queda una línea `almacén:` por paso. Si la llave ya existe en
Garage con otro secreto, falla en vez de cambiarlo.

En Dokploy se dejan las dos primeras en `true`, y la de la demo solo en el servidor de
pruebas. No hace falta SSH. `iniciar.sh` hace lo mismo desde afuera, con `docker compose
exec`, para quien prefiera correrlo a mano: `<appName>` sale en el panel; el `-p` hace falta porque Dokploy usa ese
nombre de proyecto y no el `name: acopio` del archivo.

```bash
cd /etc/dokploy/compose/<appName>/code
DC="docker compose -p <appName> --env-file infra/.env -f infra/docker-compose.yml" \
  ./infra/garage/iniciar.sh                              # capacidad, llave y bucket privado
```

Sin las variables, las migraciones y el seed se corren dentro del contenedor:
`docker exec <appName>-api-1 npm run db:migrar` y `docker exec <appName>-api-1 npm run seed:dist`.

Sin Dokploy, desde la raíz del repositorio:

```bash
1  cp .env.example .env         # y llenarlo
2  docker compose up -d db storage
3  DC="docker compose" ./infra/garage/iniciar.sh     # capacidad, llave y bucket privado
4  docker compose run --rm api npm run db:migrar     # migraciones, como dueño
5  docker compose run --rm api npm run seed:dist     # catálogo, canasta y primer admin
6  docker compose up -d
```

El script de Garage y el *seed* son idempotentes: correrlos de nuevo no duplica nada ni
pisa lo que se editó.

El *seed* crea el catálogo inicial de categorías y **el primer administrador**, que
es el único usuario que no nace de una invitación. Su contraseña se define por
variable de entorno en ese único arranque y debe cambiarse de inmediato.

## Configuración de Supabase

En el panel del proyecto:

1. **Deshabilitar el registro público.** El alta es solo por invitación desde
   nuestra API
2. Agregar `APP_URL` a las URLs de redirección permitidas
3. Confirmación de correo activada
4. Anotar la URL del JWKS
5. Configurar *Authentication → SMTP Settings* si el proyecto usa un flujo nativo
   de correo de Supabase Auth. Los flujos de invitación, confirmación de Donador y
   restablecimiento administrativo de Acopio usan el SMTP de Dokploy. Si un flujo
   nativo comparte el buzón, revisar el límite de envío de Supabase y la cuota
   compartida del proveedor. [SMTP propio en Supabase](https://supabase.com/docs/guides/auth/auth-smtp)

## Respaldos

| Qué | Cómo | Frecuencia |
|---|---|---|
| PostgreSQL | `pg_dump` a volumen externo | Diaria |
| Archivos (Garage) | `rclone sync` del bucket a un destino externo, por la API de S3 | Diaria |
| Supabase | Exportación de usuarios desde el panel | Semanal |

Para los archivos, `rclone` se configura una vez con dos remotos: `garage` (el
`S3_ENDPOINT` y las llaves de la API) y el destino externo. El respaldo es
`rclone sync garage:comprobantes destino:acopio/comprobantes`, y restaurar es el mismo
comando al revés. Garage guarda una sola copia (`replication_factor = 1`): sin este
respaldo, perder el disco es perder las facturas.

**Restauración probada al menos una vez antes de la sustentación.** Un respaldo que
nunca se restauró no es un respaldo, es una suposición.

## Lista de verificación previa

- [ ] `.env` completo, sin valores de ejemplo
- [ ] `SUPABASE_SERVICE_ROLE_KEY` ausente de todo artefacto del frontend
- [ ] Bucket de Garage privado: solo la llave de la API tiene permisos (`garage bucket info comprobantes`)
- [ ] Migraciones aplicadas
- [ ] HTTPS activo, HTTP redirigido
- [ ] Respaldos programados y verificados
- [ ] Registro público deshabilitado en Supabase
- [ ] Proyecto de Supabase activo (ver [runbook](runbook.md))
