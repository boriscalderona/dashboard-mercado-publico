from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Mercado Público Chile",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).parent

@st.cache_data
def cargar_datos():
    # Cargar DataFrames desde archivos Parquet
    df_licitacion = pd.read_parquet(BASE_DIR / "data" / "licitaciones.parquet")
    df_convenio = pd.read_parquet(BASE_DIR / "data" / "convenio_marco.parquet")
    df_trato = pd.read_parquet(BASE_DIR / "data" / "trato_directo.parquet")
    df_agil = pd.read_parquet(BASE_DIR / "data" / "compra_agil.parquet")
    
    # Asignar explícitamente el mecanismo a cada dataset
    df_licitacion["Mecanismo"] = "Licitación Pública"
    df_convenio["Mecanismo"] = "Convenio Marco"
    df_trato["Mecanismo"] = "Trato Directo"
    df_agil["Mecanismo"] = "Compra Ágil"
    
    # Unir todo en un único DataFrame
    df_total = pd.concat([df_licitacion, df_convenio, df_trato, df_agil], ignore_index=True)
    return df_total

# Cargar dataset unificado
df_consolidado = cargar_datos()

# Título Principal
st.title("📊 Resumen Consolidado - Comparativa de Mecanismos")

# Métricas Principales
gasto_total = df_consolidado["MontoTotalOC"].sum()
total_ordenes = len(df_consolidado)
mecanismos_cant = df_consolidado["Mecanismo"].nunique()

col1, col2, col3 = st.columns(3)
col1.metric("Gasto Total Acumulado", f"${gasto_total:,.0f} CLP".replace(",", "."))
col2.metric("Total Órdenes Emitidas", f"{total_ordenes:,}".replace(",", "."))
col3.metric("Mecanismos Analizados", mecanismos_cant)

st.markdown("---")

# Resumen Agrupado
df_resumen = df_consolidado.groupby("Mecanismo", as_index=False).agg(
    MontoTotal=('MontoTotalOC', 'sum'),
    CantidadOrdenes=('codigoOC', 'count')
)

col_left, col_right = st.columns(2)

# Gráfico 1: Distribución del Monto
with col_left:
    st.subheader("💰 Distribución del Monto por Mecanismo")
    fig_pie = px.pie(
        df_resumen, 
        values='MontoTotal', 
        names='Mecanismo',
        hole=0.4,
        color='Mecanismo'
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# Gráfico 2: Cantidad de Órdenes
with col_right:
    st.subheader("📦 Cantidad de Órdenes de Compra")
    fig_bar = px.bar(
        df_resumen, 
        x='Mecanismo', 
        y='CantidadOrdenes',
        text='CantidadOrdenes',
        color='Mecanismo',
        labels={'CantidadOrdenes': 'N° Órdenes de Compra', 'Mecanismo': 'Mecanismo'}
    )
    fig_bar.update_traces(texttemplate='%{text:,}', textposition='outside')
    st.plotly_chart(fig_bar, use_container_width=True)