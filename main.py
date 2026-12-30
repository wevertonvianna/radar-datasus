from pathlib import Path
import duckdb
import plotly.express as px
import streamlit as st

# 1. Configuração da página (título na aba do navegador e largura cheia)
st.set_page_config(
    page_title="Radar DATASUS - SIH/RJ",
    page_icon="🏥",
    layout="wide",
)

# 2. Caminhos dos arquivos da camada Gold
BASE_DIR = Path(__file__).resolve().parent
GOLD_MUNICIPAL = BASE_DIR / "data" / "gold_resumo_municipal.parquet"
GOLD_CID = BASE_DIR / "data"  / "gold_resumo_cid.parquet"

# 3. Carregamento dos dados com cache (evita reler do disco a cada clique)
@st.cache_data
def carregar_dados():
    con = duckdb.connect()
    df_mun = con.execute(f"SELECT * FROM '{GOLD_MUNICIPAL}'").df()
    df_cid = con.execute(f"SELECT * FROM '{GOLD_CID}'").df()
    con.close()
    return df_mun, df_cid

df_mun, df_cid = carregar_dados()

# 4. Barra lateral com filtros interativos
st.sidebar.header("Filtros")

lista_municipios = sorted(df_mun["municipio_res"].dropna().unique().tolist())
municipios_sel = st.sidebar.multiselect(
    "Município de residência",
    options=lista_municipios,
    default=lista_municipios,
)

lista_sexos = sorted(df_mun["sexo"].dropna().unique().tolist())
sexos_sel = st.sidebar.multiselect(
    "Sexo",
    options=lista_sexos,
    default=lista_sexos,
)

# Aplica os filtros nas duas tabelas Gold
df_mun_filtrado = df_mun[
    (df_mun["municipio_res"].isin(municipios_sel))
    & (df_mun["sexo"].isin(sexos_sel))
]
df_cid_filtrado = df_cid[df_cid["municipio_res"].isin(municipios_sel)]

# 5. Cabeçalho principal
st.title("Radar DATASUS — Internações Hospitalares (RJ)")
st.caption("Fonte: SIH-RD/DATASUS (Janeiro/2024) • Camada Gold processada com DuckDB + Parquet")

if df_mun_filtrado.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados. Selecione ao menos uma opção na barra lateral.")
    st.stop()

# 6. KPIs (Cartões de resumo no topo)
total_internacoes = int(df_mun_filtrado["total_internacoes"].sum())
total_obitos = int(df_mun_filtrado["total_obitos"].sum())
gasto_total = float(df_mun_filtrado["gasto_total_sus"].sum())
taxa_letalidade = (total_obitos / total_internacoes * 100) if total_internacoes > 0 else 0.0
ticket_medio = (gasto_total / total_internacoes) if total_internacoes > 0 else 0.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Internações", f"{total_internacoes:,}".replace(",", "."))
col2.metric("Gasto Total SUS", f"R$ {gasto_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col3.metric("Custo Médio / AIH", f"R$ {ticket_medio:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col4.metric("Taxa de Letalidade", f"{taxa_letalidade:.2f}%".replace(".", ","))

st.divider()

# 7. Linha 1 de gráficos (Lado a lado)
g1, g2 = st.columns(2)

with g1:
    df_por_cidade = (
        df_mun_filtrado.groupby("municipio_res", as_index=False)
        .agg(total_internacoes=("total_internacoes", "sum"), gasto_total_sus=("gasto_total_sus", "sum"))
        .sort_values("total_internacoes", ascending=True)
    )
    fig_cidades = px.bar(
        df_por_cidade,
        x="total_internacoes",
        y="municipio_res",
        orientation="h",
        color="gasto_total_sus",
        color_continuous_scale="Blues",
        text="total_internacoes",
        title="Internações por Município",
        labels={
            "total_internacoes": "Internações",
            "municipio_res": "Município",
            "gasto_total_sus": "Gasto Total (R$)",
        },
    )
    st.plotly_chart(fig_cidades, use_container_width=True)

with g2:
    ordem_faixas = ["0-17 anos", "18-39 anos", "40-59 anos", "60+ anos", "Ignorado"]
    df_por_faixa = (
        df_mun_filtrado.groupby(["faixa_etaria", "sexo"], as_index=False)
        .agg(total_internacoes=("total_internacoes", "sum"))
    )
    fig_faixa = px.bar(
        df_por_faixa,
        x="faixa_etaria",
        y="total_internacoes",
        color="sexo",
        barmode="group",
        category_orders={"faixa_etaria": ordem_faixas},
        title="Perfil por Faixa Etária e Sexo",
        labels={
            "faixa_etaria": "Faixa Etária",
            "total_internacoes": "Internações",
            "sexo": "Sexo",
        },
    )
    st.plotly_chart(fig_faixa, use_container_width=True)

# 8. Linha 2: Top 10 Diagnósticos (CID-10) por gasto
df_top_cid = (
    df_cid_filtrado.groupby("cid_grupo", as_index=False)
    .agg(
        total_internacoes=("total_internacoes", "sum"),
        gasto_total_sus=("gasto_total_sus", "sum"),
        total_obitos=("total_obitos", "sum"),
    )
    .sort_values("gasto_total_sus", ascending=False)
    .head(10)
)
df_top_cid["ticket_medio"] = (df_top_cid["gasto_total_sus"] / df_top_cid["total_internacoes"]).round(2)

fig_cid = px.bar(
    df_top_cid,
    x="cid_grupo",
    y="gasto_total_sus",
    color="ticket_medio",
    text_auto=".2s",
    title="Top 10 Grupos CID-10 por Gasto Total do SUS",
    labels={
        "cid_grupo": "Grupo CID-10",
        "gasto_total_sus": "Gasto Total (R$)",
        "ticket_medio": "Custo Médio (R$)",
    },
)
st.plotly_chart(fig_cid, use_container_width=True)