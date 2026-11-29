/*
 * fisica.js — física do lançamento de projéteis sem resistência do ar.
 * Mesmas funções do fisica.py, sem nenhuma dependência de interface.
 * Unidades do SI (m, s, m/s, m/s²); ângulo em graus.
 */
'use strict';

const PLANETAS = {
  'Lua': 1.6,
  'Marte': 3.7,
  'Terra': 9.8,
  'Júpiter': 24.8
};

const radianos = function (graus) { return graus * Math.PI / 180; };

/** Lança um Error com mensagem amigável se algum parâmetro for fisicamente inválido. */
function validarEntradas(v0, thetaGraus, y0, g) {
  if (!(v0 > 0)) throw new Error('A velocidade inicial v0 deve ser maior que zero.');
  if (!(thetaGraus > 0 && thetaGraus < 90)) throw new Error('O ângulo θ deve estar entre 0° e 90° (exclusive).');
  if (!(y0 >= 0)) throw new Error('A altura inicial y0 não pode ser negativa.');
  if (!(g > 0)) throw new Error('A aceleração da gravidade g deve ser maior que zero.');
}

/**
 * Tempo de voo, altura máxima e alcance (fórmulas fechadas):
 *   t_voo = (v0y + √(v0y² + 2 g y0)) / g
 *   y_max = y0 + v0y² / (2g)
 *   R     = v0 cos θ · t_voo
 */
function calcularResultados(v0, thetaGraus, y0, g) {
  const theta = radianos(thetaGraus);
  const vy0 = v0 * Math.sin(theta);
  const tVoo = (vy0 + Math.sqrt(vy0 * vy0 + 2 * g * y0)) / g;
  const alturaMax = y0 + (vy0 * vy0) / (2 * g);
  const alcance = v0 * Math.cos(theta) * tVoo;
  return { tempoVoo: tVoo, alturaMax: alturaMax, alcance: alcance };
}

/**
 * Posição no instante t:
 *   x(t) = v0 cos θ · t
 *   y(t) = y0 + v0 sen θ · t − ½ g t²   (y nunca fica abaixo do chão)
 */
function posicaoNoInstante(v0, thetaGraus, y0, g, t) {
  const theta = radianos(thetaGraus);
  const x = v0 * Math.cos(theta) * t;
  const y = y0 + v0 * Math.sin(theta) * t - 0.5 * g * t * t;
  return [x, Math.max(y, 0)];
}

/** Arrays t, x, y da trajetória, de t = 0 até o impacto, e os resultados. */
function calcularTrajetoria(v0, thetaGraus, y0, g, nPontos) {
  if (nPontos === undefined) nPontos = 300;
  const resultados = calcularResultados(v0, thetaGraus, y0, g);
  const t = [], x = [], y = [];
  for (let i = 0; i < nPontos; i++) {
    const ti = resultados.tempoVoo * i / (nPontos - 1);
    const p = posicaoNoInstante(v0, thetaGraus, y0, g, ti);
    t.push(ti); x.push(p[0]); y.push(p[1]);
  }
  return { t: t, x: x, y: y, resultados: resultados };
}
