# Instrucciones para agentes de Acopio

Lee [CLAUDE.md](CLAUDE.md) como guía compartida del proyecto. Ahí están los comandos, los límites entre módulos, las reglas de la bóveda y el flujo de trabajo. Aplica con las herramientas de tu sesión las comprobaciones que allí se encargan a hooks de Claude. Usa español y el vocabulario del [glosario](docs/00-contexto/glosario.md).

## Skills y diseño

- Antes de cada tarea, carga `antislop` en modo `during`. Añade `antislop-code` al trabajar con código, `antislop-copywriting` al redactar y `antislop-ui`, `antislop-human` y `antislop-layoutmobile` al cambiar una interfaz. Carga `humanizer` para cada texto según «Redacción» en `CLAUDE.md`.
- Antes de cambiar una pantalla de `apps/web`, lee [DESIGN.md](DESIGN.md) y revisa la maqueta aprobada en `docs/03-diseno/stitch/<código>-<nombre>/`. Usa `diseno` para orientar el trabajo y `frontend-design` como revisión. Implementa con los componentes y tokens de Acopio. Registra en `DESIGN.md` las decisiones de diseño que tome Joseph.
- Si una skill falta en la sesión, indícalo y aplica las reglas pertinentes del proyecto con las herramientas disponibles.

## Trabajo y comprobaciones

- Antes de editar, revisa la rama, `git status` y los cambios en los archivos que vas a tocar. Coordina el alcance si hay trabajo paralelo y usa una rama y un worktree por tarea cuando sea práctico. Coordina también procesos y puertos.
- Corre la integración en una instancia aparte de PostgreSQL y apunta `PRUEBAS_PG_URL` a ella. La suite recrea `acopio_test` y cambia la contraseña de `acopio_app` en el servidor al que se conecta.
- Si cambia un endpoint, regenera OpenAPI y luego los tipos de la web. Al añadir un icono, regenera la lista de Material Symbols. Aplica la verificación de cierre de `CLAUDE.md` y consulta [los recorridos](docs/06-operacion/recorridos.md) para comprobar el flujo en Chromium.
- En un PR autorizado, verifica el resultado de CI y las alertas abiertas de code scanning antes de la revisión final y de nuevo antes de fusionar. Aplica los permisos vigentes para cualquier operación en GitHub.
- Si cambias el repositorio, deja el informe de sesión y su entrada en el [índice](docs/06-operacion/sesiones/README.md). Enlaza cada pendiente a su issue, plan o número en `pendientes.md` y actualiza la fila del plan cuando corresponda.
