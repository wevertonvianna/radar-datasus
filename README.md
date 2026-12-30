# Radar DATASUS — Internações Hospitalares (SIH/RJ)

Pipeline de Engenharia de Dados e dashboard interativo para análise de internações hospitalares públicas (AIH) no Estado do Rio de Janeiro, com destaque para os municípios da **Região dos Lagos**, utilizando dados oficiais do **DATASUS (SIH-RD)**.

## Arquitetura do Projeto 

O pipeline segue a arquitetura **Bronze → Silver → Gold** com armazenamento colunar em **Parquet** e processamento local via **DuckDB**, eliminando a necessidade de clusters pesados:

```text
DATASUS (SIH-RD / .DBC)
        │
        ▼
[ Bronze ]  RDRJ2401.parquet               (dados brutos convertidos via pysus)
        │
        ▼
[ Silver ]  silver_internacoes.parquet     (datas tipadas, tradução de códigos IBGE, sexo e CID-10)
        │
        ▼
[ Gold ]    gold_resumo_municipal.parquet  (agregações leves por cidade, sexo e faixa etária)
            gold_resumo_cid.parquet        (agregações por município e grupo CID-10)
        │
        ▼
[ App ]     Dashboard interativo em Streamlit + Plotly
```

## Tecnologias Utilizadas

* **Python 3.12+** e **`uv`** (gerenciamento de ambiente e dependências)
* **PySUS** (ingestão dos dados do FTP oficial do DATASUS)
* **DuckDB** (engine SQL analítica em memória/disco)
* **Apache Parquet & PyArrow** (armazenamento eficiente e compressão)
* **Pandas** (apoio na camada de visualização)
* **Plotly Express** (gráficos interativos)
* **Streamlit** (interface web e deploy no Streamlit Community Cloud)

## Estrutura de Pastas

```text
radar-datasus/
├── data/
│   ├── raw  
|    # Tabelas agregadas leves lidas pelo dashboard
├── src/
│   ├── ingest.py                    # Download do SIH-RD via pysus
│   └── explore.py                   # Exploração inicial com DuckDB
├── requirements.txt                 # Dependências enxutas para deploy na nuvem
├── pyproject.toml                   # Configuração do ambiente uv
├── dashboard.py                 # Dashboard interativo (Streamlit + Plotly)
└── README.md
```

## Como Executar Localmente

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/wevertonvianna/radar-datasus.git](https://github.com/wevertonvianna/radar-datasus.git)
   cd radar-datasus
   ```

2. **Instale as dependências com `uv`:**
   ```bash
   uv sync
   ```

3. **Execute o dashboard:**
   ```bash
   uv run streamlit run app/dashboard.py
   ```
   O app abrirá automaticamente em `http://localhost:8501`.

## Principais Análises e KPIs

* **Visão Executiva:** Total de internações, gasto total pago pelo SUS, custo médio por AIH e taxa de letalidade.
* **Recorte Regional:** Comparativo entre municípios da **Região dos Lagos** (Arraial do Cabo, Cabo Frio, Armação dos Búzios, Araruama, São Pedro da Aldeia e Iguaba Grande).
* **Perfil Demográfico:** Distribuição de internações por faixa etária e sexo.
* **Custos por Diagnóstico:** Ranking dos 10 grupos **CID-10** com maior impacto financeiro e custo médio por internação.

## Fonte de Dados

* Ministério da Saúde — **DATASUS / SIH-SUS (Sistema de Informações Hospitalares do SUS)**, arquivo `RDRJ2401` (Janeiro/2024).

## Autor

Desenvolvido por **Weverton Vianna**  
[Portfólio](https://wevertonvianna.github.io/Portfolio/) • [GitHub](https://github.com/wevertonvianna) • [LinkedIn](https://www.linkedin.com/in/weverton-vianna-ferreira/)
