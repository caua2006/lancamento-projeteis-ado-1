"""
Simulador Interativo de Lançamento de Projéteis (sem resistência do ar)
ADO 1 - Física - Práticas Extensivas

Como executar:
    pip install -r requirements.txt
    streamlit run projetil.py

Bibliotecas necessárias: streamlit, plotly, numpy
"""

import time

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from fisica import (
    PLANETAS,
    validar_entradas,
    calcular_resultados,
    calcular_trajetoria,
    posicao_no_instante,
)

st.set_page_config(page_title="Lançamento de Projéteis", page_icon="🎯", layout="wide")

COR_TRAJETORIA_ATUAL = "#1f77b4"
COR_TRAJETORIAS_ANTIGAS = "#b0b0b0"
COR_PROJETIL = "#d62728"

if "trajetorias_antigas" not in st.session_state:
    st.session_state.trajetorias_antigas = []  # lista de (x, y) de lançamentos anteriores

# ---------------------------------------------------------------------------
# BARRA LATERAL: controles interativos
#
# Lógica de atualização: o Streamlit reexecuta este arquivo do início ao fim
# a cada interação do usuário com um widget (mover slider, trocar seletor,
# clicar em botão). Não existe callback explícito por controle — o próprio
# reexecutar do script já recalcula `calcular_trajetoria`/`calcular_resultados`
# (mais abaixo) com os novos valores lidos dos sliders e redesenha o gráfico
# via `desenhar_grafico`. Só os botões "Lançar" e "Limpar" têm um bloco de
# código próprio (`if lancar:` / `if limpar:`) que roda apenas quando clicados.
# ---------------------------------------------------------------------------

st.sidebar.title("Parâmetros do lançamento")

planeta = st.sidebar.selectbox("Planeta (preset de g)", list(PLANETAS.keys()), index=2)
g_default = PLANETAS[planeta]

v0 = st.sidebar.slider("Velocidade inicial v0 (m/s)", 5.0, 150.0, 40.0, step=0.5)
theta_deg = st.sidebar.slider("Ângulo de lançamento θ (graus)", 1.0, 89.0, 45.0, step=0.5)
y0 = st.sidebar.slider("Altura inicial y0 (m)", 0.0, 50.0, 0.0, step=0.5)
g = st.sidebar.slider("Gravidade g (m/s²)", 1.6, 24.8, float(g_default), step=0.1)

col_botao1, col_botao2 = st.sidebar.columns(2)
lancar = col_botao1.button("Lançar 🚀", use_container_width=True)
limpar = col_botao2.button("Limpar", use_container_width=True)

if limpar:
    st.session_state.trajetorias_antigas = []

# ---------------------------------------------------------------------------
# FÍSICA + VALIDAÇÃO
# ---------------------------------------------------------------------------

st.title("Simulador de Lançamento de Projéteis")
st.caption("Movimento ideal, sem resistência do ar — fórmulas analíticas fechadas.")

try:
    validar_entradas(v0, theta_deg, y0, g)
    erro = None
except ValueError as e:
    erro = str(e)

if erro:
    st.error(f"Entrada inválida: {erro}")
    st.stop()

t, x, y, resultados = calcular_trajetoria(v0, theta_deg, y0, g)

# ---------------------------------------------------------------------------
# GRÁFICO (Plotly: elemento vivo no navegador, sem trocar imagem a cada frame)
# ---------------------------------------------------------------------------

col_grafico, col_metricas = st.columns([2, 1])

placeholder_grafico = col_grafico.empty()

margem_x = max(x.max() * 0.05, 1)
margem_y = max(y.max() * 0.15, 1)


def construir_figura(x_ponto=None, y_ponto=None):
    if x_ponto is None:
        x_ponto, y_ponto = x[0], y[0]

    fig = go.Figure()

    for x_antigo, y_antigo in st.session_state.trajetorias_antigas:
        fig.add_trace(go.Scatter(
            x=x_antigo, y=y_antigo, mode="lines",
            line=dict(color=COR_TRAJETORIAS_ANTIGAS, width=1.5),
            opacity=0.6, showlegend=False, hoverinfo="skip",
        ))

    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines", name="Lançamento atual",
        line=dict(color=COR_TRAJETORIA_ATUAL, width=3),
    ))

    fig.add_trace(go.Scatter(
        x=[x_ponto], y=[y_ponto], mode="markers", name="Projétil",
        marker=dict(color=COR_PROJETIL, size=14, line=dict(color="white", width=1)),
    ))

    estilo_grade = dict(
        showgrid=True, gridcolor="rgba(150,150,150,0.35)", griddash="dash",
        zeroline=True, zerolinecolor="rgba(150,150,150,0.6)",
    )

    fig.update_layout(
        xaxis=dict(title="Distância horizontal x (m)", range=[0, x.max() + margem_x], **estilo_grade),
        yaxis=dict(
            title="Altura y (m)", range=[0, y.max() + margem_y], **estilo_grade,
            scaleanchor="x", scaleratio=1,  # 1 m no eixo x == 1 m no eixo y: trajetória não distorce
        ),
        title="Trajetória do projétil",
        template="plotly_white",
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=1, xanchor="right"),
        height=480,
        transition=dict(duration=0),
    )
    return fig


def desenhar_grafico(x_ponto=None, y_ponto=None, chave="grafico_estatico"):
    placeholder_grafico.plotly_chart(
        construir_figura(x_ponto, y_ponto),
        width="stretch",
        key=chave,
        config=dict(scrollZoom=True),  # permite zoom com scroll/trackpad direto no gráfico
    )


desenhar_grafico()

with col_metricas:
    st.subheader("Resultados")
    st.metric("Alcance (R)", f"{resultados['alcance']:.2f} m")
    st.metric("Altura máxima (y_max)", f"{resultados['altura_max']:.2f} m")
    st.metric("Tempo de voo (t_voo)", f"{resultados['tempo_voo']:.2f} s")

# ---------------------------------------------------------------------------
# PAINEL DE EQUAÇÕES (largura total, para não quebrar em telas menores)
# ---------------------------------------------------------------------------

st.subheader("Equações (com valores atuais)")
placeholder_equacoes = st.empty()


def formatar_equacoes(t_atual):
    x_atual, y_atual = posicao_no_instante(v0, theta_deg, y0, g, t_atual)

    passos_x = [
        r"x(t) = v_0 \cos\theta \cdot t",
        rf"x(t) = {v0:.1f}\cos({theta_deg:.1f}^\circ)\cdot t",
        rf"x({t_atual:.2f}) = {x_atual:.2f}\ \text{{m}}",
    ]
    passos_y = [
        r"y(t) = y_0 + v_0 \sin\theta \cdot t - \tfrac{1}{2} g t^2",
        rf"y(t) = {y0:.1f} + {v0:.1f}\sin({theta_deg:.1f}^\circ)\cdot t - \tfrac{{1}}{{2}}({g:.1f})t^2",
        rf"y({t_atual:.2f}) = {y_atual:.2f}\ \text{{m}}",
    ]
    return passos_x, passos_y


def renderizar_equacoes(t_atual):
    passos_x, passos_y = formatar_equacoes(t_atual)
    with placeholder_equacoes.container():
        col_x, col_y = st.columns(2)
        with col_x:
            st.markdown("**Posição horizontal — x(t)**")
            for passo in passos_x:
                st.latex(passo)
        with col_y:
            st.markdown("**Posição vertical — y(t)**")
            for passo in passos_y:
                st.latex(passo)


renderizar_equacoes(0.0)

# ---------------------------------------------------------------------------
# ANIMAÇÃO DO LANÇAMENTO (duração em tempo real ≈ tempo de voo físico)
# ---------------------------------------------------------------------------

if lancar:
    t_voo = resultados["tempo_voo"]
    # para voos muito longos, acelera para caber em uma espera razoável;
    # para voos curtos/normais (<= 6 s), a animação dura o mesmo tempo real do voo
    fator_velocidade = max(1.0, t_voo / 6.0)
    duracao_real = max(t_voo / fator_velocidade, 0.6)

    n_frames = 45
    tempos_animacao = np.linspace(0, t_voo, n_frames)
    intervalo = duracao_real / n_frames

    for i, t_atual in enumerate(tempos_animacao):
        x_atual, y_atual = posicao_no_instante(v0, theta_deg, y0, g, t_atual)
        desenhar_grafico(x_atual, y_atual, chave=f"grafico_frame_{i}")
        renderizar_equacoes(t_atual)
        time.sleep(intervalo)

    st.session_state.trajetorias_antigas.append((x, y))
    st.rerun()
