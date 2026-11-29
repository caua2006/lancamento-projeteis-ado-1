/*
 * app.js — interface: sliders, botões, gráfico, resultados e equações.
 * Toda conta física vem de fisica.js.
 */
'use strict';

(function () {
  const el = function (id) { return document.getElementById(id); };
  const sliders = { v0: el('v0'), theta: el('theta'), y0: el('y0'), g: el('g') };
  const saidas = { v0: el('v0-valor'), theta: el('theta-valor'), y0: el('y0-valor'), g: el('g-valor') };
  const unidades = { v0: ' m/s', theta: '°', y0: ' m', g: ' m/s²' };
  const selPlaneta = el('planeta');
  const btnLancar = el('btn-lancar');
  const btnLimpar = el('btn-limpar');
  const caixaErro = el('erro');
  const canvas = el('grafico');
  const eqX = el('eq-x');
  const eqY = el('eq-y');

  let trajetoriasAntigas = [];   // [{x, y}] de lançamentos anteriores
  let atual = null;              // trajetória dos sliders atuais
  let animacao = null;           // { inicio, duracao, tVoo } enquanto anima
  let idQuadro = null;           // requestAnimationFrame pendente
  let tAtual = 0;                // s, instante mostrado nas equações

  const f = formatarNumero;

  function parametros() {
    return {
      v0: parseFloat(sliders.v0.value),
      theta: parseFloat(sliders.theta.value),
      y0: parseFloat(sliders.y0.value),
      g: parseFloat(sliders.g.value)
    };
  }

  function atualizarSaidas() {
    Object.keys(sliders).forEach(function (k) {
      saidas[k].textContent = f(parseFloat(sliders[k].value), 1) + unidades[k];
    });
  }

  /* ---------------- Equações (valores substituídos) ---------------- */
  function linha(html) {
    const li = document.createElement('li');
    li.innerHTML = html;
    return li;
  }

  function renderizarEquacoes(p, t) {
    const pos = posicaoNoInstante(p.v0, p.theta, p.y0, p.g, t);
    eqX.replaceChildren(
      linha('<var>x</var>(<var>t</var>) = <var>v</var><sub>0</sub> cos θ · <var>t</var>'),
      linha('<var>x</var>(<var>t</var>) = ' + f(p.v0, 1) + ' · cos(' + f(p.theta, 1) + '°) · <var>t</var>'),
      linha('<var>x</var>(' + f(t, 2) + ') = ' + f(pos[0], 2) + ' m')
    );
    eqY.replaceChildren(
      linha('<var>y</var>(<var>t</var>) = <var>y</var><sub>0</sub> + <var>v</var><sub>0</sub> sen θ · <var>t</var> − ½ <var>g</var> <var>t</var>²'),
      linha('<var>y</var>(<var>t</var>) = ' + f(p.y0, 1) + ' + ' + f(p.v0, 1) + ' · sen(' + f(p.theta, 1) + '°) · <var>t</var> − ½ · ' + f(p.g, 1) + ' · <var>t</var>²'),
      linha('<var>y</var>(' + f(t, 2) + ') = ' + f(pos[1], 2) + ' m')
    );
  }

  /* ---------------- Gráfico ---------------- */
  function desenhar() {
    if (!atual) return;
    const p = parametros();
    const pos = posicaoNoInstante(p.v0, p.theta, p.y0, p.g, tAtual);
    const series = trajetoriasAntigas.map(function (tr, i) {
      return { x: tr.x, y: tr.y, cor: token('--cor-antiga'), largura: 1.5, opacidade: 0.6,
               rotulo: i === trajetoriasAntigas.length - 1 ? 'Lançamentos anteriores' : undefined };
    });
    series.push({ x: atual.x, y: atual.y, cor: token('--cor-destaque'), largura: 3, rotulo: 'Lançamento atual' });

    // Limites: começam em 0 e cobrem todas as curvas, com folga
    let xm = 1, ym = 1;
    series.forEach(function (s) {
      xm = Math.max(xm, Math.max.apply(null, s.x));
      ym = Math.max(ym, Math.max.apply(null, s.y));
    });
    desenharGrafico(canvas, {
      series: series,
      pontos: [{ x: pos[0], y: pos[1], cor: token('--cor-alerta'), raio: 7, rotulo: 'Projétil' }],
      xlim: [0, xm * 1.05],
      ylim: [0, ym * 1.15],
      igual: 'min',
      xlabel: 'Distância horizontal x (m)',
      ylabel: 'Altura y (m)'
    });
  }

  /* ---------------- Recalcular a partir dos sliders ---------------- */
  function recalcular() {
    pararAnimacao();
    atualizarSaidas();
    const p = parametros();
    try {
      validarEntradas(p.v0, p.theta, p.y0, p.g);
    } catch (e) {
      caixaErro.textContent = 'Entrada inválida: ' + e.message;
      caixaErro.hidden = false;
      btnLancar.disabled = true;
      return;
    }
    caixaErro.hidden = true;
    btnLancar.disabled = false;

    atual = calcularTrajetoria(p.v0, p.theta, p.y0, p.g);
    el('r-alcance').textContent = f(atual.resultados.alcance, 2);
    el('r-altura').textContent = f(atual.resultados.alturaMax, 2);
    el('r-tempo').textContent = f(atual.resultados.tempoVoo, 2);
    tAtual = 0;
    renderizarEquacoes(p, tAtual);
    desenhar();
  }

  /* ---------------- Animação do lançamento ---------------- */
  /* Voos de até 6 s duram o mesmo tempo real; voos mais longos são acelerados. */
  function lancar() {
    if (!atual) return;
    const tVoo = atual.resultados.tempoVoo;
    const fator = Math.max(1, tVoo / 6);
    animacao = { inicio: null, duracao: Math.max(tVoo / fator, 0.6), tVoo: tVoo };
    btnLancar.disabled = true;
    idQuadro = requestAnimationFrame(quadro);
  }

  function quadro(agora) {
    if (!animacao) return;
    if (animacao.inicio === null) animacao.inicio = agora;
    const frac = Math.min(1, (agora - animacao.inicio) / 1000 / animacao.duracao);
    tAtual = frac * animacao.tVoo;
    renderizarEquacoes(parametros(), tAtual);
    desenhar();
    if (frac < 1) {
      idQuadro = requestAnimationFrame(quadro);
    } else {
      // Fim do voo: a curva vira "lançamento anterior" e tudo volta a t = 0
      trajetoriasAntigas.push({ x: atual.x.slice(), y: atual.y.slice() });
      animacao = null;
      idQuadro = null;
      btnLancar.disabled = false;
      tAtual = 0;
      renderizarEquacoes(parametros(), 0);
      desenhar();
    }
  }

  function pararAnimacao() {
    if (idQuadro !== null) cancelAnimationFrame(idQuadro);
    idQuadro = null;
    animacao = null;
    btnLancar.disabled = false;
  }

  /* ---------------- Ligações ---------------- */
  Object.keys(sliders).forEach(function (k) {
    sliders[k].addEventListener('input', recalcular);
  });
  selPlaneta.addEventListener('change', function () {
    sliders.g.value = PLANETAS[selPlaneta.value];
    recalcular();
  });
  btnLancar.addEventListener('click', lancar);
  btnLimpar.addEventListener('click', function () {
    pararAnimacao();
    trajetoriasAntigas = [];
    tAtual = 0;
    renderizarEquacoes(parametros(), 0);
    desenhar();
  });
  window.addEventListener('resize', desenhar);
  const escuro = window.matchMedia('(prefers-color-scheme: dark)');
  if (escuro.addEventListener) escuro.addEventListener('change', function () { limparCacheTokens(); desenhar(); });

  recalcular();
})();
