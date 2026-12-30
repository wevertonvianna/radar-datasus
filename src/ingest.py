from pathlib import Path
from pysus import ftp

# 1. Garante que a pasta de destino existe
PASTA_BRONZE = Path("data/bronze")
PASTA_BRONZE.mkdir(parents=True, exist_ok=True)

print("Buscando arquivo SIH-RD do RJ (Janeiro/2024) no DATASUS...")

# 2. Passa os argumentos exatamente na ordem da assinatura: state, year, month, group
bag = ftp.sih(
    state="RJ",
    year=2024,
    month=1,
    group="RD",
)

print(f"Arquivos encontrados: {bag}")

# 3. Baixa o arquivo direto para data/bronze/ (já converte para Parquet!)
baixados = bag.download(str(PASTA_BRONZE))

print("Download concluído!")
print(f"Salvo em: {baixados}")