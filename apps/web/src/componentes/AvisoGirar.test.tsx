import { act, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AvisoGirar } from './AvisoGirar';

function simularPantalla(tipo: string, ancho: number, alto: number, tactil = true) {
  const orientacion = Object.assign(new EventTarget(), { type: tipo });
  vi.stubGlobal('screen', { width: ancho, height: alto, orientation: orientacion });
  vi.stubGlobal('matchMedia', (q: string) => ({
    matches: q === '(pointer: coarse)' ? tactil : false,
    addEventListener() {},
    removeEventListener() {},
  }));
  return orientacion;
}

describe('AvisoGirar', () => {
  beforeEach(() => {
    document.body.innerHTML = '<div id="raiz"></div>';
  });
  afterEach(() => vi.unstubAllGlobals());

  it('bloquea la app con un teléfono en horizontal', () => {
    simularPantalla('landscape-primary', 780, 360);
    render(<AvisoGirar />);
    expect(screen.getByRole('dialog', { name: 'Gira el teléfono' })).toBeInTheDocument();
    expect(document.getElementById('raiz')).toHaveAttribute('inert');
  });

  it('no aparece con el teléfono en vertical', () => {
    simularPantalla('portrait-primary', 360, 780);
    render(<AvisoGirar />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(document.getElementById('raiz')).not.toHaveAttribute('inert');
  });

  it('no aparece en una tableta ni en un computador en horizontal', () => {
    simularPantalla('landscape-primary', 1024, 768);
    const { unmount } = render(<AvisoGirar />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    unmount();
    simularPantalla('landscape-primary', 1366, 600, false);
    render(<AvisoGirar />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('se quita y devuelve la app al volver a vertical', () => {
    const orientacion = simularPantalla('landscape-primary', 780, 360);
    render(<AvisoGirar />);
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    act(() => {
      orientacion.type = 'portrait-primary';
      orientacion.dispatchEvent(new Event('change'));
    });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(document.getElementById('raiz')).not.toHaveAttribute('inert');
  });
});
