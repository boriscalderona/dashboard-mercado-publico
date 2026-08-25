import pandas as pd
import streamlit as st
from src.components import (
    aplicar_filtros,
    renderizar_filtros_globales,
    renderizar_kpis,
    renderizar_resumen_consolidado,
    renderizar_top_proveedores,
)

st.set_page_config(
    page_title="Dashboard Mercado Público", layout="wide", page_icon="📈"
)


# Cargar datasets reales desde tu carpeta de datos
@st.cache_data
def cargar_datos():
    df_licitacion = pd.read_parquet("data/licitaciones.parquet")
    df_convenio = pd.read_parquet("data/convenio_marco.parquet")
    df_trato = pd.read_parquet("data/trato_directo.parquet")
    df_agil = pd.read_parquet("data/compra_agil.parquet")

    return df_licitacion, df_convenio, df_trato, df_agil


df_licitacion, df_convenio, df_trato, df_agil = cargar_datos()

# Aplicar filtros a cada dataset
df_licitacion_filtrado = aplicar_filtros(df_licitacion)
df_convenio_filtrado = aplicar_filtros(df_convenio)
df_trato_filtrado = aplicar_filtros(df_trato)
df_agil_filtrado = aplicar_filtros(df_agil)

# Definir pestañas principales
tab_resumen, tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📊 Resumen Consolidado",
        "🛒 Licitación Pública",
        "📋 Convenio Marco",
        "🤝 Trato Directo",
        "⚡ Compra Ágil",
    ]
)

# 1. Pestaña Resumen Consolidado
with tab_resumen:
    dict_mecanismos = {
        "Licitación Pública": df_licitacion_filtrado,
        "Convenio Marco": df_convenio_filtrado,
        "Trato Directo": df_trato_filtrado,
        "Compra Ágil": df_agil_filtrado,
    }
    renderizar_resumen_consolidado(dict_mecanismos)

# 2. Pestaña Licitación Pública
with tab1:
    st.header("🛒 Licitación Pública")
    renderizar_kpis(df_licitacion_filtrado)
    renderizar_top_proveedores(
        df_licitacion_filtrado, "Licitación Pública", "Institución"
    )

# 3. Pestaña Convenio Marco
with tab2:
    st.header("📋 Convenio Marco")
    renderizar_kpis(df_convenio_filtrado)
    renderizar_top_proveedores(
        df_convenio_filtrado, "Convenio Marco", "Institución"
    )

# 4. Pestaña Trato Directo
with tab3:
    st.header("🤝 Trato Directo")
    renderizar_kpis(df_trato_filtrado)
    renderizar_top_proveedores(
        df_trato_filtrado, "Trato Directo", "Institución"
    )

# 5. Pestaña Compra Ágil
with tab4:
    st.header("⚡ Compra Ágil")
    renderizar_kpis(df_agil_filtrado)
    renderizar_top_proveedores(df_agil_filtrado, "Compra Ágil", "Institución")