"""
Física do lançamento de projéteis sem resistência do ar.
Funções puras: sem nenhuma dependência de interface gráfica.
"""

import numpy as np

PLANETAS = {
    "Lua": 1.6,
    "Marte": 3.7,
    "Terra": 9.8,
    "Júpiter": 24.8,
}


def validar_entradas(v0, theta_deg, y0, g):
    """Levanta ValueError com mensagem amigável se algum parâmetro for físicamente inválido."""
    if v0 <= 0:
        raise ValueError("A velocidade inicial v0 deve ser maior que zero.")
    if not (0 < theta_deg < 90):
        raise ValueError("O ângulo θ deve estar entre 0° e 90° (exclusive).")
    if y0 < 0:
        raise ValueError("A altura inicial y0 não pode ser negativa.")
    if g <= 0:
        raise ValueError("A aceleração da gravidade g deve ser maior que zero.")


def calcular_resultados(v0, theta_deg, y0, g):
    """Retorna dict com tempo de voo, altura máxima e alcance (fórmulas fechadas)."""
    theta = np.radians(theta_deg)
    vy0 = v0 * np.sin(theta)

    t_voo = (vy0 + np.sqrt(vy0 ** 2 + 2 * g * y0)) / g
    altura_max = y0 + (vy0 ** 2) / (2 * g)
    alcance = v0 * np.cos(theta) * t_voo

    return {"tempo_voo": t_voo, "altura_max": altura_max, "alcance": alcance}


def calcular_trajetoria(v0, theta_deg, y0, g, n_pontos=300):
    """Retorna arrays (t, x, y) da trajetória, de t=0 até o instante de impacto."""
    resultados = calcular_resultados(v0, theta_deg, y0, g)
    theta = np.radians(theta_deg)
    t = np.linspace(0, resultados["tempo_voo"], n_pontos)

    x = v0 * np.cos(theta) * t
    y = y0 + v0 * np.sin(theta) * t - 0.5 * g * t ** 2
    y = np.clip(y, 0, None)  # evita ruído numérico levando y ligeiramente < 0 no último ponto

    return t, x, y, resultados


def posicao_no_instante(v0, theta_deg, y0, g, t):
    """Retorna (x, y) do projétil em um instante t específico (usado na animação)."""
    theta = np.radians(theta_deg)
    x = v0 * np.cos(theta) * t
    y = y0 + v0 * np.sin(theta) * t - 0.5 * g * t ** 2
    return x, max(y, 0.0)
