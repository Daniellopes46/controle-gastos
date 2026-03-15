import streamlit as st
from datetime import datetime
import json
import os
import pandas as pd
import uuid

# =========================
# CONFIGURAÇÃO DA PÁGINA
# =========================
st.set_page_config(
    page_title="Controle de Gastos Daniel e Leane",
    page_icon="💰",
    layout="wide"
)

ARQUIVO = "gastos.json"

# =========================
# ESTILO PERSONALIZADO
# =========================
st.markdown("""
    <style>
        .main {
            background-color: #f7f9fc;
        }

        .titulo {
        text-align: center;
        font-size: 80px;
        font-weight: 800;
        color: #1f4e79;
        text-shadow: 3px 3px 8px rgba(0,0,0,0.3);
        margin-bottom: 10px;
        }

        .subtitulo {
            text-align: center;
            font-size: 16px;
            color: #6c757d;
            margin-top: 0;
            margin-bottom: 30px;
        }

        .bloco {
            background-color: white;
            padding: 18px;
            border-radius: 14px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            margin-bottom: 20px;
        }

        .stMetric {
            background-color: white;
            padding: 10px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        }

        .gasto-item {
            background-color: white;
            padding: 12px;
            border-radius: 10px;
            border: 1px solid #e9ecef;
            margin-bottom: 8px;
        }
    </style>
""", unsafe_allow_html=True)

# =========================
# FUNÇÕES
# =========================
def carregar_dados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def salvar():
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(st.session_state.gastos, f, indent=4, ensure_ascii=False)

# =========================
# SESSION STATE
# =========================
if "gastos" not in st.session_state:
    st.session_state.gastos = carregar_dados()

# =========================
# CABEÇALHO
# =========================
st.markdown("<p class='titulo'>💰 Controle de Gastos Daniel e Leane</p>", unsafe_allow_html=True)
st.markdown("<p class='subtitulo'>Organize, acompanhe e analise seus gastos de forma simples e profissional</p>", unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================
st.sidebar.header("⚙️ Painel")
st.sidebar.write("Use este painel para navegar melhor pelo app.")

if st.sidebar.button("🗑️ Limpar todos os gastos"):
    st.session_state.gastos = []
    salvar()
    st.rerun()

# =========================
# FORMULÁRIO DE ENTRADA
# =========================
st.markdown("<div class='bloco'>", unsafe_allow_html=True)
st.subheader("➕ Adicionar novo gasto")

with st.form("form_gasto"):
    col1, col2, col3 = st.columns(3)

    with col1:
        valor = st.number_input("Valor do gasto", min_value=0.0, format="%.2f")

    with col2:
        categoria = st.selectbox(
            "Categoria",
            ["Alimentação", "Transporte", "Lazer", "Contas", "Besteira", "Vestuário", "Outros"]
        )

    with col3:
        data_gasto = st.date_input("Data do gasto", value=datetime.now())

    adicionar = st.form_submit_button("Adicionar Gasto")

    if adicionar:
        if valor > 0:
            st.session_state.gastos.append({
                "id": str(uuid.uuid4()),
                "valor": valor,
                "data": data_gasto.strftime("%Y-%m-%d"),
                "categoria": categoria
            })
            salvar()
            st.success("Gasto adicionado com sucesso.")
            st.rerun()
        else:
            st.warning("Digite um valor maior que zero.")
st.markdown("</div>", unsafe_allow_html=True)

# =========================
# PROCESSAMENTO
# =========================
if st.session_state.gastos:
    df = pd.DataFrame(st.session_state.gastos)
    df["data"] = pd.to_datetime(df["data"])
    df = df.sort_values(by="data", ascending=False)

    # =========================
    # FILTROS
    # =========================
    st.markdown("<div class='bloco'>", unsafe_allow_html=True)
    st.subheader("📅 Filtros")

    col1, col2, col3 = st.columns(3)

    with col1:
        data_inicio = st.date_input("Data inicial", value=df["data"].min().date(), key="inicio")

    with col2:
        data_fim = st.date_input("Data final", value=df["data"].max().date(), key="fim")

    with col3:
        filtro_categoria = st.selectbox(
            "Filtrar por categoria",
            ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
        )

    df_filtrado = df.copy()

    df_filtrado = df_filtrado[
        (df_filtrado["data"] >= pd.to_datetime(data_inicio)) &
        (df_filtrado["data"] <= pd.to_datetime(data_fim))
    ]

    if filtro_categoria != "Todas":
        df_filtrado = df_filtrado[df_filtrado["categoria"] == filtro_categoria]

    st.markdown("</div>", unsafe_allow_html=True)

    # =========================
    # MÉTRICAS
    # =========================
    total = df_filtrado["valor"].sum()
    quantidade = len(df_filtrado)
    media = df_filtrado["valor"].mean() if quantidade > 0 else 0
    maior = df_filtrado["valor"].max() if quantidade > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Total gasto", f"R$ {total:.2f}")
    col2.metric("📋 Quantidade", quantidade)
    col3.metric("📈 Média", f"R$ {media:.2f}")
    col4.metric("🔺 Maior gasto", f"R$ {maior:.2f}")

    if not df_filtrado.empty:
        # =========================
        # TABELA + LISTA
        # =========================
        col_esq, col_dir = st.columns([1.3, 1])

        with col_esq:
            st.markdown("<div class='bloco'>", unsafe_allow_html=True)
            st.subheader("📄 Tabela de gastos")

            tabela = df_filtrado.copy()
            tabela["data"] = tabela["data"].dt.strftime("%d/%m/%Y")
            tabela["valor"] = tabela["valor"].map(lambda x: f"R$ {x:.2f}")

            st.dataframe(
                tabela[["data", "categoria", "valor"]],
                use_container_width=True,
                hide_index=True
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with col_dir:
            st.markdown("<div class='bloco'>", unsafe_allow_html=True)
            st.subheader("🗂️ Resumo por categoria")

            resumo_cat = df_filtrado.groupby("categoria")["valor"].sum().sort_values(ascending=False)

            for cat, val in resumo_cat.items():
                st.write(f"**{cat}** — R$ {val:.2f}")

            st.markdown("</div>", unsafe_allow_html=True)

        # =========================
        # LISTA COM REMOÇÃO
        # =========================
        st.markdown("<div class='bloco'>", unsafe_allow_html=True)
        st.subheader("🧾 Lista de gastos")

        for _, gasto in df_filtrado.iterrows():
            col1, col2 = st.columns([1, 12])

            with col1:
                if st.button("❌", key=f"remover_{gasto['id']}"):
                    st.session_state.gastos = [
                        g for g in st.session_state.gastos if g["id"] != gasto["id"]
                    ]
                    salvar()
                    st.rerun()

            with col2:
                st.markdown(
                    f"""
                    <div class='gasto-item'>
                        <b>R$ {gasto['valor']:.2f}</b> &nbsp;&nbsp;|&nbsp;&nbsp;
                        📅 {gasto['data'].strftime('%d/%m/%Y')} &nbsp;&nbsp;|&nbsp;&nbsp;
                        🏷️ {gasto['categoria']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.markdown("</div>", unsafe_allow_html=True)

        # =========================
        # GRÁFICOS
        # =========================
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("<div class='bloco'>", unsafe_allow_html=True)
            st.subheader("📊 Gastos por dia")
            grafico_dia = df_filtrado.groupby("data")["valor"].sum()
            st.line_chart(grafico_dia)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='bloco'>", unsafe_allow_html=True)
            st.subheader("🏷️ Gastos por categoria")
            grafico_cat = df_filtrado.groupby("categoria")["valor"].sum()
            st.bar_chart(grafico_cat)
            st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.info("Nenhum gasto encontrado com os filtros selecionados.")

else:
    st.info("Nenhum gasto cadastrado ainda.")