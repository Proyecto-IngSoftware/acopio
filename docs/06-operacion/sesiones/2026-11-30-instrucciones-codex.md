---
title: "Sesión 2026-11-30 · Instrucciones de Codex"
type: informe
tags: [operacion, sesion]
estado: vigente
actualizado: 2026-11-30
---

# Sesión 2026-11-30 · Instrucciones de Codex

Joseph pidió actualizar las instrucciones de Codex con los cambios recientes del entorno de Claude.

## Qué cambió

- El [AGENTS.md de Acopio](../../../AGENTS.md) remite a `CLAUDE.md` y a la maqueta aprobada y `DESIGN.md` para cambios de interfaz. También recoge las comprobaciones manuales de Codex, el aislamiento de PostgreSQL y los controles de PR.
- Se actualizó `C:/Users/Joseph/.codex/AGENTS.md` y se creó `/home/kali/.codex/AGENTS.md` en WSL. Los dos remiten al mismo registro de task-observer y a las guías vigentes de diseño, planificación y cierre.

## Pruebas

Se compararon los dos archivos globales byte a byte y se revisaron las rutas citadas en las instrucciones.

La prueba automatizada del hook de antislop encontró `EPERM` al invocar `sh` desde Node en este entorno. La ejecución directa del comando del hook sí devolvió el modo `during` y las cinco skills complementarias.

## Decisiones

`CLAUDE.md` sigue siendo la guía compartida de Acopio. Codex aplica sus comprobaciones con las herramientas y los permisos de cada sesión, incluidos los controles que Claude realiza mediante hooks.
