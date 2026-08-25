import pandas as pd
import streamlit as st

def formatear_monto(monto):
    if monto >= 1e9:
        return f"${monto / 1e9:,.2f}B CLP"
    elif monto >= 1e6:
        return f"${monto / 1e6:,.2f}M CLP"
    else:
        return f"${monto:,.0f} CLP"

@st.cache_data
def cargar_datos(ruta_archivo):
    try:
        df = pd.read_csv(ruta_archivo, nrows=10000, encoding="latin-1", sep=";", on_bad_lines="skip")
        df['MontoTotalOC'] = pd.to_numeric(df['MontoTotalOC'], errors='coerce').fillna(0)
        
        if 'FechaEnvioOC' in df.columns:
            df['FechaEnvioOC'] = pd.to_datetime(df['FechaEnvioOC'], dayfirst=True, errors='coerce')

        columnas_texto = ['Institucion', 'RegionUnidadCompra', 'RubroN1', 'Proveedor', 'NombreOC', 'codigoOC']
        for col in columnas_texto:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
                
        return df.drop_duplicates(subset=['codigoOC']).copy()
    except Exception as e:
        return pd.DataFrame()