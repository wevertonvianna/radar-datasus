import duckdb

# 1. Caminho do arquivo que você encontrou (ajuste se estiver em outra pasta)
ARQUIVO_PARQUET = "data/raw/RDRJ2401.parquet"

# 2. Cria uma conexão rápida em memória com o DuckDB
con = duckdb.connect()

# 3. Conta quantas internações (linhas) existem nesse arquivo
total_linhas = con.execute(
    f"SELECT COUNT(*) FROM '{ARQUIVO_PARQUET}'"
).fetchone()[0]
print(f"Total de internações (linhas): {total_linhas:,}".replace(",", "."))

# 4. Mostra o nome e o tipo de cada coluna (schema)
print("\n--- COLUNAS DA TABELA ---")
colunas = con.execute(
    f"DESCRIBE SELECT * FROM '{ARQUIVO_PARQUET}'"
).fetchall()
for col in colunas:
    print(f"- {col[0]} ({col[1]})")

# 5. Mostra as 5 primeiras linhas com as colunas mais importantes
print("\n--- AMOSTRA DE 5 INTERNAÇÕES ---")
amostra = con.execute(f"""
    SELECT
        DT_INTER,
        DT_SAIDA,
        MUNIC_RES,
        MUNIC_MOV,
        IDADE,
        SEXO,
        DIAG_PRINC,
        DIAS_PERM,
        VAL_TOT,
        MORTE
    FROM '{ARQUIVO_PARQUET}'
    LIMIT 5
""").df()

print(amostra.to_string(index=False))