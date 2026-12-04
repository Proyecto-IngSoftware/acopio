---
title: "Sesión 2026-11-18 · Prueba del hook antislop"
type: informe
tags: [operacion, sesion, pruebas]
estado: vigente
actualizado: 2026-11-18
---

# Sesión 2026-11-18 · Prueba del hook antislop

`bun run test` ejecuta la prueba de `UserPromptSubmit` con Node antes de las suites
de los workspaces. La prueba exige por separado que el mensaje pida cargar la
skill base `antislop` y aplicar sus reglas en modo `during`.

## Pruebas

- En Node 22, el hook original pasó. En copias temporales, la prueba falló al
  omitir la instrucción base, reemplazar `antislop` por `antislop-ui` o elegir
  `after` en lugar de `during`.
- En la rama documental, `bun run test` ejecutó el hook y encontró dos fallos
  previos en las pruebas de Entrada rápida. El [PR #192](https://github.com/Proyecto-IngSoftware/acopio/pull/192)
  incluye su corrección. En un worktree temporal con ese arreglo, la suite
  completa pasó.
