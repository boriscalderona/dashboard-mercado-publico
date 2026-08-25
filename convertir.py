import os
import pandas as pd


def csv_a_parquet_por_bloques(nombre_base):
    ruta_csv = f"data/{nombre_base}.csv"
    ruta_parquet = f"data/{nombre_base}.parquet"

    if not os.path.exists(ruta_csv):
        print(f"⚠️ Archivo no encontrado: {ruta_csv}")
        return

    print(f"🔄 Procesando {nombre_base}.csv...")

    # Columnas esenciales para el dashboard
    cols = ["MontoTotalOC", "Proveedor", "codigoOC"]

    # Procesar en bloques de 100,000 filas para cuidar la RAM
    chunks = []
    for chunk in pd.read_csv(
        ruta_csv,
        encoding="latin-1",
        sep=";",
        on_bad_lines="skip",
        usecols=cols,
        chunksize=100000,
        low_memory=False,
    ):
        chunks.append(chunk)

    # Concatenar y guardar en formato Parquet
    df_final = pd.concat(chunks, ignore_index=True)
    df_final.to_parquet(ruta_parquet, index=False)
    print(f"✅ Convertido con éxito: {ruta_parquet}")


# Ejecutar conversión para los 4 archivos
archivos = ["licitaciones", "convenio_marco", "trato_directo", "compra_agil"]

for archivo in archivos:
    csv_a_parquet_por_bloques(archivo)