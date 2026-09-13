# Relatório — Simulador de Lançamento de Projéteis

**Biblioteca escolhida:** `streamlit` para a interface (sliders, botões, layout) com o
gráfico renderizado em `plotly` (`st.plotly_chart`). Streamlit foi escolhido por gerar uma
interface web local com aparência já profissional sem exigir CSS/design manual e por ter
suporte nativo a LaTeX (`st.latex`) para mostrar as equações do movimento com os valores
atuais substituídos. Plotly foi escolhido para o gráfico (em vez de matplotlib) porque é
renderizado como um componente interativo no navegador — permite zoom por scroll/trackpad
e atualiza os dados sem o efeito de "imagem nova sendo carregada" que uma figura estática
teria.

**Controles implementados:**
- Sliders de v0 (5–150 m/s), θ (1–89°), y0 (0–50 m) e g (1,6–24,8 m/s²), na barra lateral.
- Seletor de planeta (Lua, Marte, Terra, Júpiter) que ajusta o valor padrão de g.
- Botão "Lançar 🚀", que anima o projétil sobre a trajetória (duração real ≈ tempo de voo
  físico) e atualiza a equação com o x(t)/y(t) do instante corrente.
- Botão "Limpar", que remove os lançamentos anteriores acumulados no gráfico.

**Exemplo de configuração testada:**
- v0 = 40 m/s, θ = 45°, y0 = 0 m, g = 9,8 m/s² (Terra)
- Resultado: R ≈ 163,27 m; y_max ≈ 40,82 m; t_voo ≈ 5,77 s

**Dificuldades encontradas e como foram resolvidas:**
- Mostrar a equação "ao vivo" com os valores mudando durante a animação: resolvido criando
  `posicao_no_instante()` em `fisica.py`, chamada a cada frame do loop de animação, e
  redesenhando um `st.empty()` com `st.latex()` a cada iteração.
- Streamlit reexecuta o script inteiro a cada interação, o que por padrão apagaria o
  histórico de lançamentos anteriores: resolvido guardando as curvas antigas em
  `st.session_state.trajetorias_antigas`, que persiste entre reexecuções.
- Manter a escala dos eixos consistente (1 m em x = 1 m em y, para a trajetória não
  parecer distorcida): resolvido com `scaleanchor`/`scaleratio` do Plotly. Isso também
  corrigiu um bug em que, ao trocar para um planeta com trajetória menor após já ter
  lançado, o gráfico não reencolhia — causado por um `uirevision` fixo que impedia o
  recálculo automático dos limites dos eixos; foi removido.
- Chamar o mesmo gráfico repetidamente dentro do loop de animação (mesmo placeholder)
  gerava erro de "elemento com key duplicada" no Streamlit: resolvido usando uma key
  única por frame da animação.
- Tratar entradas inválidas sem travar a interface: `validar_entradas()` é chamada antes de
  qualquer cálculo; se levantar `ValueError`, a mensagem aparece em `st.error()` e a
  execução para com `st.stop()`, sem exceção não tratada visível ao usuário.
