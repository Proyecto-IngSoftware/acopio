import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const raiz = fileURLToPath(new URL('../../', import.meta.url));
const configuracion = JSON.parse(
  readFileSync(new URL('../settings.json', import.meta.url), 'utf8'),
);

test('UserPromptSubmit ejecuta el hook y entrega el contexto de Anti-Slop', () => {
  const hooks = configuracion.hooks.UserPromptSubmit.flatMap((entrada) => entrada.hooks);
  const hook = hooks.find((entrada) => entrada.command?.includes('/.claude/hooks/antislop.mjs'));
  assert.ok(hook, 'El hook debe estar registrado en UserPromptSubmit');
  assert.equal(hook.type, 'command');

  const salida = execFileSync('sh', ['-c', hook.command], {
    cwd: raiz,
    env: { ...process.env, CLAUDE_PROJECT_DIR: raiz },
    input: JSON.stringify({ hook_event_name: 'UserPromptSubmit', prompt: 'Diseña una pantalla' }),
    encoding: 'utf8',
    timeout: hook.timeout * 1000,
  });
  const resultado = JSON.parse(salida).hookSpecificOutput;
  assert.equal(resultado.hookEventName, 'UserPromptSubmit');
  assert.match(
    resultado.additionalContext,
    /\bcarga la skill antislop(?=[\s.,;:]|$)/,
    'El contexto debe pedir que se cargue la skill base antislop',
  );
  assert.match(
    resultado.additionalContext,
    /\baplica sus reglas en modo during(?=[\s.,;:]|$)/,
    'El contexto debe pedir que se aplique la skill en modo during',
  );
  for (const nombre of [
    'antislop-ui',
    'antislop-copywriting',
    'antislop-human',
    'antislop-layoutmobile',
    'antislop-code',
  ]) {
    assert.match(resultado.additionalContext, new RegExp(`\\b${nombre}\\b`));
  }
});
