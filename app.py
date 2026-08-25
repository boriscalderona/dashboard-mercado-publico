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
    
    # Eliminar duplicados exactos por Código de Orden de Compra
    df_licitacion = df_licitacion.drop_duplicates(subset=["codigoOC"])
    df_convenio = df_convenio.drop_duplicates(subset=["codigoOC"])
    df_trato = df_trato.drop_duplicates(subset=["codigoOC"])
    df_agil = df_agil.drop_duplicates(subset=["codigoOC"])
    
    # Asignar explícitamente el mecanismo
    df_licitacion["Mecanismo"] = "Licitación Pública"
    df_convenio["Mecanismo"] = "Convenio Marco"
    df_trato["Mecanismo"] = "Trato Directo"
    df_agil["Mecanismo"] = "Compra Ágil"
    
    # Unir todo en un único DataFrame
    df_total = pd.concat([df_licitacion, df_convenio, df_trato, df_agil], ignore_index=True)
    return df_total, df_licitacion, df_convenio, df_trato, df_agil

# Cargar datasets
df_consolidado, df_licitacion, df_convenio, df_trato, df_agil = cargar_datos()

# Crear Pestañas Navegables
tab_resumen, tab_lic, tab_conv, tab_trato, tab_agil = st.tabs([
    "📊 Resumen Consolidado", 
    "🛒 Licitación Pública", 
    "📋 Convenio Marco", 
    "🤝 Trato Directo", 
    "⚡ Compra Ágil"
])

# --- PESTAÑA 1: RESUMEN CONSOLIDADO ---
with tab_resumen:
    st.title("📊 Resumen Consolidado - Comparativa de Mecanismos")

    gasto_total = df_consolidado["MontoTotalOC"].sum()
    total_ordenes = len(df_consolidado)
    mecanismos_cant = df_consolidado["Mecanismo"].nunique()

    col1, col2, col3 = st.columns(3)
    col1.metric("Gasto Total Acumulado", f"${gasto_total:,.0f} CLP".replace(",", "."))
    col2.metric("Total Órdenes Emitidas", f"{total_ordenes:,}".replace(",", "."))
    col3.metric("Mecanismos Analizados", mecanismos_cant)

    st.markdown("---")

    df_resumen = df_consolidado.groupby("Mecanismo", as_index=False).agg(
        MontoTotal=('MontoTotalOC', 'sum'),
        CantidadOrdenes=('codigoOC', 'count')
    )

    col_left, col_right = st.columns(2)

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

# Función auxiliar para renderizar el contenido de pestañas individuales
def render_mecanismo_tab(df, nombre_mecanismo):
    st.title(f"Detalle: {nombre_mecanismo}")
    
    m_monto = df["MontoTotalOC"].sum()
    m_ordenes = len(df)
    m_proveedores = df["Proveedor"].nunique() if "Proveedor" in df.columns else 0
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Monto Total", f"${m_monto:,.0f} CLP".replace(",", "."))
    c2.metric("Total Órdenes", f"{m_ordenes:,}".replace(",", "."))
    c3.metric("Proveedores Únicos", f"{m_proveedores:,}".replace(",", "."))
    
    st.markdown("---")
    st.subheader("Vista Previa de los Datos")
    st.dataframe(df.head(100), use_container_width=True)

# --- RESTO DE PESTAÑAS ---
with tab_lic:
    render_mecanismo_tab(df_licitacion, "Licitación Pública")

with tab_conv:
    render_mecanismo_tab(df_convenio, "Convenio Marco")

with tab_trato:
    render_mecanismo_tab(df_trato, "Trato Directo")

with tab_agil:
    render_mecanismo_tab(df_agil, "Compra Ágil")