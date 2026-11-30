import { useEffect, useRef, useSyncExternalStore } from 'react';
import { createPortal } from 'react-dom';
import { Icono } from './Icono';

// Lado corto de un teléfono en px CSS; una tableta pasa de 600 y sigue usando la app girada
const LADO_CORTO_TELEFONO = 600;

// screen.orientation y no (orientation: landscape): el teclado abierto en vertical achica el
// viewport hasta dejarlo más ancho que alto, y el aviso taparía el campo que se está llenando
function telefonoGirado() {
  const orientacion = screen.orientation?.type ?? '';
  return (
    orientacion.startsWith('landscape') &&
    matchMedia('(pointer: coarse)').matches &&
    Math.min(screen.width, screen.height) < LADO_CORTO_TELEFONO
  );
}

function suscribir(avisar: () => void) {
  screen.orientation?.addEventListener('change', avisar);
  window.addEventListener('resize', avisar);
  return () => {
    screen.orientation?.removeEventListener('change', avisar);
    window.removeEventListener('resize', avisar);
  };
}

/** Con el teléfono en horizontal tapa la app y pide girarlo; la app no tiene diseño apaisado. */
export function AvisoGirar() {
  const girado = useSyncExternalStore(suscribir, telefonoGirado, () => false);
  const aviso = useRef<HTMLDivElement>(null);

  // Todo lo demás de body queda inerte, también las hojas y el escáner, que van por portal
  useEffect(() => {
    if (!girado) return;
    const tapados = [...document.body.children].filter(
      (e) => e !== aviso.current && !e.hasAttribute('inert'),
    );
    const antes = document.activeElement;
    for (const e of tapados) e.setAttribute('inert', '');
    aviso.current?.focus();
    return () => {
      for (const e of tapados) e.removeAttribute('inert');
      if (antes instanceof HTMLElement) antes.focus();
    };
  }, [girado]);

  if (!girado) return null;

  return createPortal(
    <div
      ref={aviso}
      tabIndex={-1}
      role="dialog"
      aria-modal="true"
      aria-labelledby="aviso-girar-titulo"
      className="velo-entra fixed inset-0 z-[100] flex items-center justify-center gap-space-lg bg-inverse-surface px-space-lg text-inverse-on-surface"
    >
      <Icono nombre="screen_rotation" className="girar-telefono text-[96px]" />
      <div className="max-w-xs">
        <h2 id="aviso-girar-titulo" className="text-headline-sm font-bold">
          Gira el teléfono
        </h2>
        <p className="mt-space-xs text-body-lg">
          Acopio se usa en vertical. Ponlo derecho para seguir donde ibas.
        </p>
      </div>
    </div>,
    document.body,
  );
}
