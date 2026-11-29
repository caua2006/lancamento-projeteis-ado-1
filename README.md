# Simulador Interativo de Lançamento de Projéteis

Atividade ADO 1 — Física - Práticas Extensivas.

**Grupo:**
- Cauã Carvalho de Oliveira
- Pedro Henrique Patricio
- João Pedro Moz
- Rafael Pascual

## Como executar

```bash
python3 -m venv .venv
source .venv/bin/activate      # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run projetil.py
```

O comando abre automaticamente uma aba no navegador (geralmente em `http://localhost:8501`).

## O que a interface oferece

- Sliders (barra lateral) para velocidade inicial (v0), ângulo de lançamento (θ), altura
  inicial (y0) e gravidade (g), atualizando o gráfico em tempo real a cada mudança.
- Seletor de planeta (Lua, Marte, Terra, Júpiter) que ajusta g automaticamente.
- Gráfico central da trajetória (Plotly), com eixos rotulados, grade nos dois eixos,
  escala 1:1 entre x e y (a trajetória não aparece distorcida) e zoom por scroll/trackpad.
- Painel lateral com alcance (R), altura máxima (y_max) e tempo de voo (t_voo).
- Painel de **equações em LaTeX com os valores atuais já substituídos** (x(t) e y(t)),
  que muda em tempo real conforme os sliders e durante a animação do lançamento.
- Botão **Lançar**: anima o projétil percorrendo a trajetória, com a equação mostrando
  o valor de x(t)/y(t) no instante correspondente.
- Botão **Limpar**: remove as curvas de lançamentos anteriores sobrepostas no gráfico.
- Mensagens de erro amigáveis para entradas inválidas (v0 ≤ 0, θ fora de (0,90), etc.).

## Estrutura do código

- `fisica.py`: física pura (`calcular_trajetoria`, `calcular_resultados`,
  `validar_entradas`, `posicao_no_instante`), sem nenhuma dependência de interface.
- `projetil.py`: interface Streamlit — sliders, botões, gráfico (Plotly via
  `st.plotly_chart`), painel de equações (`st.latex`) e loop de animação. Cada slider
  recalcula automaticamente a trajetória, pois o Streamlit reexecuta o script inteiro a
  cada interação; o botão "Lançar" dispara o loop de animação em
  `formatar_equacoes`/`desenhar_grafico`.

## Versão web

A pasta `web/` tem o mesmo simulador em JavaScript puro, sem dependências: as funções de
`web/js/fisica.js` são as mesmas do `fisica.py`. Basta abrir `web/index.html` no navegador.

Site: https://caua2006.github.io/lancamento-projeteis-ado-1/ (publicado da pasta `web/` pelo
workflow em `.github/workflows/pages.yml`; em Settings > Pages, a fonte é **GitHub Actions**).
