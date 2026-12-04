// Recordatorio al comenzar cada petición; la selección depende de la tarea completa.
const contexto = [
  'Antes de actuar, carga la skill antislop y aplica sus reglas en modo during.',
  'Carga además las skills pertinentes: antislop-ui para interfaz y diseño visual;',
  'antislop-copywriting para redacción; antislop-human para accesibilidad;',
  'antislop-layoutmobile para diseño adaptable; antislop-code para limpieza de comentarios.',
  'Combina las que correspondan y respeta las instrucciones del usuario y el diseño aprobado del proyecto.',
].join(' ');

process.stdout.write(
  JSON.stringify({
    hookSpecificOutput: { hookEventName: 'UserPromptSubmit', additionalContext: contexto },
  }),
);
