##Peixaria O Paulo — Painel de Análise e Estratégia.


import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Peixaria O Paulo — Painel",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# CSS
st.markdown("""
<style>
    /* ---- Tokens de cor: tema claro (padrão) ---- */
    :root {
        --card-bg: #FFFFFF;
        --card-shadow: rgba(0,0,0,0.08);
        --text-strong: #0D47A1;
        --text-label: #666666;
        --text-body: #1A1A1A;

        --rec-info-bg: #E3F2FD;   --rec-info-border: #1565C0;
        --rec-ok-bg:   #E8F5E9;   --rec-ok-border:   #2E7D32;
        --rec-warn-bg: #FFF8E1;   --rec-warn-border: #F57C00;
        --rec-danger-bg:#FFEBEE;  --rec-danger-border:#C62828;
    }

    /* ---- Tokens de cor: tema escuro, aplicado automaticamente
       quando o dispositivo/navegador do usuário estiver em modo
       escuro (prefers-color-scheme: dark) ---- */
    @media (prefers-color-scheme: dark) {
        :root {
            --card-bg: #1E1E1E;
            --card-shadow: rgba(0,0,0,0.45);
            --text-strong: #64B5F6;
            --text-label: #AAAAAA;
            --text-body: #EDEDED;

            --rec-info-bg: #10243D;   --rec-info-border: #64B5F6;
            --rec-ok-bg:   #113021;   --rec-ok-border:   #66BB6A;
            --rec-warn-bg: #3A2E0A;   --rec-warn-border: #FFB74D;
            --rec-danger-bg:#3A1414;  --rec-danger-border:#EF5350;
        }
    }

    .header-box {
        background: linear-gradient(90deg, #0D47A1 0%, #42A5F5 100%);
        padding: 30px; border-radius: 15px; color: white;
        text-align: center; margin-bottom: 20px;
    }
    .header-box h1 { color: white; margin: 0; font-size: 2.4em; }
    .header-box p  { margin: 6px 0 0 0; font-size: 1.1em; opacity: 0.95; }

    .card {
        background: var(--card-bg); color: var(--text-body);
        padding: 20px; border-radius: 12px;
        box-shadow: 0 2px 10px var(--card-shadow);
        border-left: 6px solid var(--text-strong);
        margin-bottom: 15px; height: 100%;
    }
    .card h3 { margin: 0 0 12px 0; color: var(--text-strong); font-size: 1.3em; }
    .big-number { font-size: 2.2em; font-weight: bold; color: var(--text-strong); line-height: 1; }
    .small-label { font-size: 0.85em; color: var(--text-label); text-transform: uppercase; letter-spacing: 0.5px; }
    .badge {
        display: inline-block; padding: 6px 14px; border-radius: 20px;
        font-weight: bold; color: #FFFFFF; font-size: 0.85em; margin: 4px 0;
    }
    .rec-box {
        background: var(--rec-ok-bg); color: var(--text-body);
        padding: 15px 18px; border-radius: 10px;
        border-left: 6px solid var(--rec-ok-border); margin-top: 12px; font-size: 0.95em;
    }
    .rec-warn  { background: var(--rec-warn-bg);   border-left-color: var(--rec-warn-border); }
    .rec-danger{ background: var(--rec-danger-bg); border-left-color: var(--rec-danger-border); }
    .rec-info  { background: var(--rec-info-bg);   border-left-color: var(--rec-info-border); }

    .price-tag {
        display: inline-block; padding: 3px 10px; border-radius: 8px;
        background: var(--rec-info-bg); color: var(--text-strong);
        font-weight: bold; font-size: 0.9em; margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)


# PREÇOS ATUAIS DE MERCADO (informados pelo cliente)
# independentes do preço médio histórico que alimenta a análise de lucro
PRECOS_ATUAIS = {
    "Tilápia":    20.00,
    "Branquinha": 18.00,
    "Tambaqui":   17.00,
    "Piratinga":  30.00,
}

# 1. DADOS (dataset já limpo — 26 registros do notebook)
_RAW = [
    ("Tilápia",    22.0, 15.0, "Sexta-feira",  "Quaresma", "Varejo",     165.0, "Baixo"),
    ("Tambaqui",   16.0, 10.0, "Sexta-feira",  "Quaresma", "Varejo",      96.0, "Alto"),
    ("Branquinha", 18.0, 12.0, "Sexta-feira",  "Quaresma", "Varejo",     129.6, "Médio"),
    ("Tilápia",    22.0,  8.0, "Segunda-feira","Normal",   "Varejo",      88.0, "Baixo"),
    ("Tilápia",    22.0, 15.0, "Sexta-feira",  "Quaresma", "Varejo",     165.0, "Baixo"),
    ("Tambaqui",   15.0,  5.0, "Segunda-feira","Normal",   "Varejo",      45.0, "Alto"),
    ("Piratinga",  25.0,  2.0, "Segunda-feira","Normal",   "Varejo",      30.0, "Médio"),
    ("Branquinha", 20.0,  6.0, "Terça-feira",  "Normal",   "Varejo",      72.0, "Médio"),
    ("Tilápia",    18.5, 11.0, "Quinta-feira", "Normal",   "Restaurante", 79.8, "Baixo"),
    ("Tambaqui",   16.0,  8.0, "Sexta-feira",  "Normal",   "Varejo",      76.8, "Alto"),
    ("Tilápia",    22.0, 18.0, "Quinta-feira", "Quaresma", "Varejo",     198.0, "Baixo"),
    ("Tilápia",    22.0, 25.0, "Sexta-feira",  "Quaresma", "Varejo",     275.0, "Baixo"),
    ("Branquinha", 18.5,  5.0, "Quinta-feira", "Quaresma", "Varejo",      50.0, "Médio"),
    ("Tilápia",    22.0, 12.0, "Quarta-feira", "Normal",   "Restaurante",108.0, "Baixo"),
    ("Piratinga",  25.0,  1.0, "Quarta-feira", "Normal",   "Restaurante", 15.0, "Médio"),
    ("Branquinha", 16.0,  9.0, "Quarta-feira", "Normal",   "Restaurante", 86.4, "Médio"),
    ("Tilápia",    22.0, 20.0, "Sexta-feira",  "Quaresma", "Varejo",     220.0, "Baixo"),
    ("Tambaqui",   18.5,  8.0, "Quinta-feira", "Normal",   "Varejo",      79.8, "Alto"),
    ("Tilápia",    22.0, 10.0, "Terça-feira",  "Normal",   "Varejo",     110.0, "Baixo"),
    ("Piratinga",  25.0,  3.0, "Sexta-feira",  "Quaresma", "Varejo",      45.0, "Médio"),
    ("Tambaqui",   17.0,  3.0, "Quarta-feira", "Normal",   "Restaurante", 34.2, "Alto"),
    ("Branquinha", 19.0,  7.0, "Quinta-feira", "Quaresma", "Varejo",      79.8, "Médio"),
    ("Piratinga",  25.0,  2.0, "Quarta-feira", "Normal",   "Varejo",      30.0, "Médio"),
    ("Tambaqui",   15.0,  6.0, "Quinta-feira", "Normal",   "Restaurante", 54.0, "Alto"),
    ("Branquinha", 18.0, 14.0, "Sexta-feira",  "Quaresma", "Varejo",     151.2, "Médio"),
    ("Tambaqui",   16.0,  8.0, "Segunda-feira","Normal",   "Varejo",      43.2, "Alto"),
]
df = pd.DataFrame(_RAW, columns=[
    "produto", "preco_kg", "quantidade_kg", "dia_semana",
    "periodo", "tipo_cliente", "lucro_estimado", "risco_encalhe",
])

# 2. PIPELINE DE ANÁLISE
@st.cache_data
def calcular_tudo(df: pd.DataFrame):
    resumo = df.groupby("produto").agg(
        total_vendas         = ("quantidade_kg", "sum"),
        media_preco_kg       = ("preco_kg", "mean"),
        total_lucro          = ("lucro_estimado", "sum"),
        num_registros        = ("quantidade_kg", "count"),
        risco_encalhe_tipico = ("risco_encalhe", lambda x: x.mode()[0]),
    ).reset_index()
    resumo["media_preco_kg"] = resumo["media_preco_kg"].round(2)
    resumo["total_lucro"]    = resumo["total_lucro"].round(2)
    resumo["lucro_por_kg"]   = (resumo["total_lucro"] / resumo["total_vendas"]).round(2)

    med_v = resumo["total_vendas"].median()
    med_l = resumo["lucro_por_kg"].median()

    def quadrante(r):
        d_alta = r["total_vendas"]  >= med_v
        m_alta = r["lucro_por_kg"]  >= med_l
        if d_alta and m_alta:     return "Estrela"
        if d_alta and not m_alta: return "Foco de Venda"
        if not d_alta and m_alta: return "Interrogação"
        return "Produto de Risco"

    resumo["quadrante_bcg"] = resumo.apply(quadrante, axis=1)

    mapa_r = {"Baixo": 1, "Médio": 2, "Alto": 3}
    resumo["risco_num"] = resumo["risco_encalhe_tipico"].map(mapa_r).fillna(2)

    resumo["score"] = (
        resumo["total_vendas"] / resumo["total_vendas"].max() * 40
        + resumo["lucro_por_kg"] / resumo["lucro_por_kg"].max() * 40
        - resumo["risco_num"]    / resumo["risco_num"].max()    * 20
    ).clip(lower=0)

    s_min, s_max = resumo["score"].min(), resumo["score"].max()
    resumo["indice_prioridade"] = (
        ((resumo["score"] - s_min) / (s_max - s_min) * 100).round(1)
        if s_max > s_min else 100.0
    )

    media_per = df.groupby("periodo")["lucro_estimado"].mean()
    base_p    = media_per.get("Normal", media_per.mean())
    mult_per  = (media_per / base_p).round(3)

    ordem = ["Segunda-feira", "Terça-feira", "Quarta-feira",
             "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    media_dia = df.groupby("dia_semana")["lucro_estimado"].mean().reindex(ordem).dropna()
    mult_dia  = (media_dia / media_dia.mean()).round(3)

    mult_pico = float(mult_per.get("Quaresma", 1.0)) * float(mult_dia.get("Sexta-feira", 1.0))
    resumo["lucro_total_atual"]    = resumo["total_lucro"]
    resumo["lucro_projetado_pico"] = (resumo["total_lucro"] * mult_pico).round(2)

    resumo = resumo.sort_values("indice_prioridade", ascending=False).reset_index(drop=True)
    return resumo, mult_per, mult_dia, mult_pico, ordem

resumo, mult_per, mult_dia, mult_pico, ORDEM_DIAS = calcular_tudo(df)

# 3. CABEÇALHO
st.markdown("""
<div class="header-box">
    <h1>Peixaria O Paulo</h1>
    <p>Painel simples para entender o seu negócio e vender melhor</p>
</div>
""", unsafe_allow_html=True)

# 4. ABAS
tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Visão Geral",
    "🐠 Cada Produto",
    "📈 Previsão do Pico",
    "🎯 Estratégias",
])

# TAB 1 — VISÃO GERAL
with tab1:
    st.markdown("### O resumo em 30 segundos")

    total_lucro  = df["lucro_estimado"].sum()
    total_kg     = df["quantidade_kg"].sum()
    top_produto  = resumo.iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="card">
            <div class="small-label">Lucro total registrado</div>
            <div class="big-number">R$ {total_lucro:,.0f}</div>
            <small>em {len(df)} vendas</small>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="card">
            <div class="small-label">Produto mais importante</div>
            <div class="big-number">{top_produto['produto']}</div>
            <small>prioridade {top_produto['indice_prioridade']:.0f}/100</small>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="card">
            <div class="small-label">Pico de vendas</div>
            <div class="big-number">x{mult_pico:.1f}</div>
            <small>na Quaresma + sexta-feira</small>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="card">
            <div class="small-label">Melhor dia</div>
            <div class="big-number">Sexta</div>
            <small>multiplicador {mult_dia['Sexta-feira']:.2f}</small>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Lucro total por produto")
        ordem_cor = {"Estrela":"#2E7D32", "Foco de Venda":"#1565C0",
                     "Interrogação":"#F57C00", "Produto de Risco":"#C62828"}
        fig = px.bar(
            resumo.sort_values("total_lucro", ascending=True),
            x="total_lucro", y="produto", orientation="h",
            color="quadrante_bcg", color_discrete_map=ordem_cor,
            text="total_lucro",
            labels={"total_lucro":"Lucro (R$)", "produto":"", "quadrante_bcg":"Classificação"},
        )
        fig.update_traces(texttemplate="R$ %{text:,.0f}", textposition="outside")
        fig.update_layout(height=380, margin=dict(l=0,r=20,t=20,b=0),
                          legend_title_text="", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown("#### Prioridade de atenção (0 a 100)")
        fig = px.bar(
            resumo.sort_values("indice_prioridade", ascending=True),
            x="indice_prioridade", y="produto", orientation="h",
            color="indice_prioridade", color_continuous_scale="Blues",
            text="indice_prioridade",
            labels={"indice_prioridade":"Índice", "produto":""},
        )
        fig.update_traces(texttemplate="%{text:.0f}", textposition="outside")
        fig.update_layout(height=380, margin=dict(l=0,r=20,t=20,b=0),
                          coloraxis_showscale=False, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="rec-box rec-info">
        <b>Como ler este painel?</b><br>
        • <b>Índice de prioridade</b> = quanto você deveria se preocupar em vender bem este peixe.
           Quanto maior, mais importante.<br>
        • <b>Classificação</b> cruza "quanto vende" com "quanto lucra por kg".<br>
        • <b>Multiplicador de pico</b> mostra quanto suas vendas crescem em datas especiais (Quaresma, sexta-feira).
    </div>
    """, unsafe_allow_html=True)

    with st.expander("Ver os dados brutos usados na análise"):
        st.dataframe(df, use_container_width=True)

# TAB 2 — CADA PRODUTO (Mantendo os emojis)
with tab2:
    st.markdown("### Um retrato de cada peixe")
    st.caption("Cada card mostra a classificação do produto e o que fazer com ele.")

    # DICIONÁRIOS EXCLUSIVOS DA TAB 2
    emoji_tab2 = {"Tilápia":"🐟", "Tambaqui":"🐠", "Branquinha":"🐡", "Piratinga":"🦈"}

    cores_tab2 = {
        "Estrela": "#2E7D32",
        "Foco de Venda": "#1565C0",
        "Interrogação": "#F57C00",
        "Produto de Risco": "#C62828"
    }

    icones_tab2 = {"Estrela":"⭐", "Foco de Venda":"🐄", "Interrogação":"❓", "Produto de Risco":"🍍"}

    for i in range(0, len(resumo), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j >= len(resumo):
                continue
            r = resumo.iloc[i + j]
            with col:
                cor_card = cores_tab2.get(r["quadrante_bcg"], "#555555")
                icone_card = icones_tab2.get(r["quadrante_bcg"], "🐟")
                emoji_produto = emoji_tab2.get(r['produto'], '🐟')

                st.markdown(f"""
                <div class="card" style="border-left-color:{cor_card}">
                    <h3>{emoji_produto} {r['produto']}</h3>
                    <span class="badge" style="background:{cor_card}">
                        {icone_card} {r['quadrante_bcg']}
                    </span>
                    <div style="display:flex; gap:25px; margin-top:15px;">
                        <div>
                            <div class="small-label">Vendas (kg)</div>
                            <div class="big-number" style="font-size:1.6em">{r['total_vendas']:.0f}</div>
                        </div>
                        <div>
                            <div class="small-label">Lucro/kg</div>
                            <div class="big-number" style="font-size:1.6em">R$ {r['lucro_por_kg']:.2f}</div>
                        </div>
                        <div>
                            <div class="small-label">Prioridade</div>
                            <div class="big-number" style="font-size:1.6em">{r['indice_prioridade']:.0f}</div>
                        </div>
                    </div>
                    <div class="small-label" style="margin-top:10px">Risco de encalhe</div>
                    <b>{r['risco_encalhe_tipico']}</b>
                    <div>
                        <span class="price-tag">Preço atual: R$ {PRECOS_ATUAIS.get(r['produto'], r['media_preco_kg']):.2f}/kg</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### Comparação rápida dos 4 produtos")

    cat  = ["Vendas (kg)", "Lucro por kg", "Prioridade", "Preço médio"]
    fig = go.Figure()
    for _, r in resumo.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[
                r["total_vendas"]        / resumo["total_vendas"].max()  * 100,
                r["lucro_por_kg"]        / resumo["lucro_por_kg"].max()  * 100,
                r["indice_prioridade"],
                r["media_preco_kg"]      / resumo["media_preco_kg"].max()* 100,
            ],
            theta=cat, fill="toself", name=r["produto"],
        ))
    fig.update_layout(height=450, polar=dict(radialaxis=dict(range=[0, 100])),
                      legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)

# TAB 3 — PREVISÃO DO PICO
with tab3:
    st.markdown("### O que acontece no pico de vendas")
    st.info(f"Na **Quaresma** e na **sexta-feira**, suas vendas explodem. "
            f"Multiplicador combinado: **x{mult_pico:.2f}** "
            f"(Quaresma x{mult_per['Quaresma']:.2f} e Sexta x{mult_dia['Sexta-feira']:.2f}).")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Multiplicador por dia da semana")
        df_dia = mult_dia.reset_index()
        df_dia.columns = ["dia", "mult"]
        fig = px.bar(df_dia, x="dia", y="mult", text="mult",
                     color="mult", color_continuous_scale="Blues",
                     labels={"mult":"Multiplicador", "dia":""})
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.add_hline(y=1.0, line_dash="dash", line_color="gray")
        fig.update_layout(height=350, showlegend=False,
                          coloraxis_showscale=False,
                          plot_bgcolor="rgba(0,0,0,0)",
                          margin=dict(t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Multiplicador por período")
        df_per = mult_per.reset_index()
        df_per.columns = ["periodo", "mult"]
        fig = px.bar(df_per, x="periodo", y="mult", text="mult",
                     color="mult", color_continuous_scale="Oranges",
                     labels={"mult":"Multiplicador", "periodo":""})
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.add_hline(y=1.0, line_dash="dash", line_color="gray")
        fig.update_layout(height=350, showlegend=False,
                          coloraxis_showscale=False,
                          plot_bgcolor="rgba(0,0,0,0)",
                          margin=dict(t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Quanto cada produto pode faturar no pico")
    df_comp = resumo[["produto", "lucro_total_atual", "lucro_projetado_pico"]].melt(
        id_vars="produto", var_name="cenario", value_name="lucro")
    df_comp["cenario"] = df_comp["cenario"].map({
        "lucro_total_atual": "Hoje",
        "lucro_projetado_pico": "No pico (Quaresma + Sexta)"
    })
    fig = px.bar(df_comp, x="produto", y="lucro", color="cenario",
                 barmode="group", text="lucro",
                 color_discrete_map={"Hoje":"#90CAF9",
                                     "No pico (Quaresma + Sexta)":"#0D47A1"},
                 labels={"lucro":"Lucro (R$)", "produto":"", "cenario":""})
    fig.update_traces(texttemplate="R$ %{text:,.0f}", textposition="outside")
    fig.update_layout(height=420, plot_bgcolor="rgba(0,0,0,0)",
                      legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Simulador rápido")
    st.caption("Escolha um peixe, um dia e um período — veja quanto você pode ganhar.")

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        prod_s = st.selectbox("Peixe", resumo["produto"].tolist())
    with s2:
        dia_s = st.selectbox("Dia", ORDEM_DIAS)
    with s3:
        per_s = st.selectbox("Período", ["Normal", "Quaresma"])
    with s4:
        qtd_s = st.slider("Kg a vender", 1, 50, 10)

    base_kg = float(resumo.loc[resumo["produto"] == prod_s, "lucro_por_kg"].values[0])
    m_total = float(mult_dia.get(dia_s, 1.0)) * float(mult_per.get(per_s, 1.0))
    lucro_sim = base_kg * qtd_s * m_total

    st.markdown(f"""
    <div class="rec-box">
        Vendendo <b>{qtd_s} kg</b> de <b>{prod_s}</b> em uma
        <b>{dia_s}</b> durante <b>{per_s}</b> você deve lucrar aproximadamente
        <span class="big-number" style="font-size:1.6em; display:inline">R$ {lucro_sim:,.2f}</span>
        <br><small>(lucro base R$ {base_kg:.2f}/kg x multiplicador x{m_total:.2f})</small>
    </div>
    """, unsafe_allow_html=True)

# TAB 4 — ESTRATÉGIAS
with tab4:
    st.markdown("### O que fazer com cada peixe")
    st.caption("Recomendações práticas baseadas na classificação BCG e no risco de encalhe.")

    RECS = {
        "Tilápia": ("info",
            "É o <b>campeão de vendas</b>. Alta demanda, boa margem, risco baixo. "
            "<b>Prioridade máxima.</b> Mantenha sempre fresco e em estoque nos fins de semana e na Quaresma."),
        "Branquinha": ("info",
            "Produto <b>forte</b>: vende bem e dá lucro. Invista em divulgação para "
            "tornar uma segunda 'Tilápia'. Bom para promoções de fidelização."),
        "Piratinga": ("warn",
            "Alta margem por kg (R$ 15) mas vende pouco. <b>Potencial escondido!</b> "
            "Invista em divulgação, parcerias com restaurantes ou destaque no balcão."),
        "Tambaqui": ("danger",
            "Vende razoavelmente, mas <b>margem baixa e risco de encalhe alto</b>. "
            "Revise o preço ou reduza o estoque. Cuidado para não perder dinheiro."),
    }

    # cores exclusivas da Tab 4 para não depender da Tab 2
    cores_tab4 = {
        "Estrela": "#2E7D32",
        "Foco de Venda": "#1565C0",
        "Interrogação": "#F57C00",
        "Produto de Risco": "#C62828"
    }

    for _, r in resumo.iterrows():
        prod = r["produto"]
        cls, texto = RECS.get(prod, ("info", ""))
        cor = cores_tab4.get(r["quadrante_bcg"], "#555555")

        st.markdown(f"""
        <div class="card" style="border-left-color:{cor}">
            <h3>{prod} — {r['quadrante_bcg']}</h3>
            <div style="display:flex; gap:30px; margin-bottom:12px;">
                <div><span class="small-label">Vendas</span><br><b>{r['total_vendas']:.0f} kg</b></div>
                <div><span class="small-label">Lucro/kg</span><br><b>R$ {r['lucro_por_kg']:.2f}</b></div>
                <div><span class="small-label">Preço médio (histórico)</span><br><b>R$ {r['media_preco_kg']:.2f}</b></div>
                <div><span class="small-label">Preço atual</span><br><b>R$ {PRECOS_ATUAIS.get(prod, r['media_preco_kg']):.2f}</b></div>
                <div><span class="small-label">Prioridade</span><br><b>{r['indice_prioridade']:.0f}/100</b></div>
                <div><span class="small-label">Risco</span><br><b>{r['risco_encalhe_tipico']}</b></div>
            </div>
            <div class="rec-box rec-{cls}">{texto}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Checklist do Seu Paulo")
    st.checkbox("Garantir estoque reforçado de **Tilápia** na quinta e sexta-feira")
    st.checkbox("Divulgar **Piratinga** para restaurantes (alto lucro/kg)")
    st.checkbox("Revisar o preço do **Tambaqui** ou reduzir o pedido")
    st.checkbox("Preparar promoções de **Branquinha** para fidelizar clientes")
    st.checkbox("Reforçar compras antes da **Quaresma** (multiplicador x2.25)")

st.markdown("---")
st.caption(
    "Painel gerado a partir dos registros de vendas da Peixaria O Paulo. "
    "Análise baseada em regras e médias históricas — **não é um modelo de machine learning**. "
    "Com mais dados (idealmente com datas), o prognóstico pode ficar ainda mais preciso."
)