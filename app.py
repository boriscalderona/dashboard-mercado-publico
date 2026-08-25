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
    df_licitacion = pd.read_parquet(BASE_DIR / "data" / "licitaciones.parquet")
    df_convenio = pd.read_parquet(BASE_DIR / "data" / "convenio_marco.parquet")
    df_trato = pd.read_parquet(BASE_DIR / "data" / "trato_directo.parquet")
    df_agil = pd.read_parquet(BASE_DIR / "data" / "compra_agil.parquet")
    
    # Eliminar duplicados por Código de Orden de Compra
    df_licitacion = df_licitacion.drop_duplicates(subset=["codigoOC"])
    df_convenio = df_convenio.drop_duplicates(subset=["codigoOC"])
    df_trato = df_trato.drop_duplicates(subset=["codigoOC"])
    df_agil = df_agil.drop_duplicates(subset=["codigoOC"])
    
    df_licitacion["Mecanismo"] = "Licitación Pública"
    df_convenio["Mecanismo"] = "Convenio Marco"
    df_trato["Mecanismo"] = "Trato Directo"
    df_agil["Mecanismo"] = "Compra Ágil"
    
    df_total = pd.concat([df_licitacion, df_convenio, df_trato, df_agil], ignore_index=True)
    return df_total, df_licitacion, df_convenio, df_trato, df_agil

# Cargar datasets
df_consolidado, df_licitacion, df_convenio, df_trato, df_agil = cargar_datos()

# --- BARRA LATERAL (FILTROS POR REGIÓN Y MUNICIPALIDAD) ---
st.sidebar.header("🔍 Filtros de Búsqueda")

# Filtro 1: Región (Verifica que la columna exista en tus parquets, p. ej. 'Region')
if "Region" in df_consolidado.columns:
    regiones_disponibles = sorted(df_consolidado["Region"].dropna().unique().tolist())
    regiones_sel = st.sidebar.multiselect(
        "Seleccionar Región:",
        options=regiones_disponibles,
        default=[]
    )
else:
    regiones_sel = []

# Filtro 2: Municipalidad / Institución (Verifica la columna, p. ej. 'Municipalidad' o 'Institucion')
col_muni = "Municipalidad" if "Municipalidad" in df_consolidado.columns else ("Institucion" if "Institucion" in df_consolidado.columns else None)

if col_muni:
    # Si hay región seleccionada, filtramos las municipalidades de esa región
    df_temp = df_consolidado[df_consolidado["Region"].isin(regiones_sel)] if regiones_sel else df_consolidado
    munis_disponibles = sorted(df_temp[col_muni].dropna().unique().tolist())
    munis_sel = st.sidebar.multiselect(
        "Seleccionar Municipalidad / Institución:",
        options=munis_disponibles,
        default=[]
    )
else:
    munis_sel = []

# --- APLICAR FILTROS DIVERGENTES ---
df_filtrado = df_consolidado.copy()

if regiones_sel:
    df_filtrado = df_filtrado[df_filtrado["Region"].isin(regiones_sel)]

if col_muni and munis_sel:
    df_filtrado = df_filtrado[df_filtrado[col_muni].isin(munis_sel)]

# --- CREAR PESTAÑAS ---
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

    gasto_total = df_filtrado["MontoTotalOC"].sum()
    total_ordenes = len(df_filtrado)
    mecanismos_cant = df_filtrado["Mecanismo"].nunique()

    col1, col2, col3 = st.columns(3)
    col1.metric("Gasto Total Acumulado", f"${gasto_total:,.0f} CLP".replace(",", "."))
    col2.metric("Total Órdenes Emitidas", f"{total_ordenes:,}".replace(",", "."))
    col3.metric("Mecanismos Activos", mecanismos_cant)

    st.markdown("---")

    if not df_filtrado.empty:
        df_resumen = df_filtrado.groupby("Mecanismo", as_index=False).agg(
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
    else:
        st.warning("No hay datos que coincidan con la región o municipalidad seleccionada.")

# Función auxiliar para renderizar el contenido de pestañas individuales
def render_mecanismo_tab(df, nombre_mecanismo):
    st.title(f"Detalle: {nombre_mecanismo}")
    
    # Aplicar filtros de región y municipalidad a cada dataset individual
    if "Region" in df.columns and regiones_sel:
        df = df[df["Region"].isin(regiones_sel)]
    if col_muni and col_muni in df.columns and munis_sel:
        df = df[df[col_muni].isin(munis_sel)]
        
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