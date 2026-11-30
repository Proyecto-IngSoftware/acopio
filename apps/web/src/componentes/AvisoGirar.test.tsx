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

describe('AvisoGirar, foco y lo que queda detrás', () => {
  beforeEach(() => {
    document.body.innerHTML =
      '<div id="raiz"></div><div id="hoja-abierta"><button>Cerrar</button></div>';
  });
  afterEach(() => vi.unstubAllGlobals());

  it('lleva el foco al aviso para que se anuncie', () => {
    simularPantalla('landscape-primary', 780, 360);
    render(<AvisoGirar />);
    expect(screen.getByRole('dialog')).toHaveFocus();
  });

  it('deja inerte también lo que va por portal a body, como una hoja abierta', () => {
    simularPantalla('landscape-primary', 780, 360);
    const { unmount } = render(<AvisoGirar />);
    expect(document.getElementById('hoja-abierta')).toHaveAttribute('inert');
    expect(screen.getByRole('dialog').closest('[inert]')).toBeNull();
    unmount();
    expect(document.getElementById('hoja-abierta')).not.toHaveAttribute('inert');
    expect(document.getElementById('raiz')).not.toHaveAttribute('inert');
  });

  it('al volver a vertical devuelve el foco a donde estaba', () => {
    const orientacion = simularPantalla('landscape-primary', 780, 360);
    const boton = document.querySelector<HTMLButtonElement>('#hoja-abierta button')!;
    boton.focus();
    render(<AvisoGirar />);
    expect(screen.getByRole('dialog')).toHaveFocus();
    act(() => {
      orientacion.type = 'portrait-primary';
      orientacion.dispatchEvent(new Event('change'));
    });
    expect(boton).toHaveFocus();
  });

  it('sin screen.orientation no aparece', () => {
    vi.stubGlobal('screen', { width: 780, height: 360 });
    render(<AvisoGirar />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });
});
