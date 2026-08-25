import pandas as pd
import plotly.express as px
import streamlit as st
from src.utils import formatear_monto


def renderizar_filtros_globales(df):
    """Renderiza la barra lateral con filtros globales."""
    st.sidebar.header("🔍 Filtros Globales")
    return df


def aplicar_filtros(df):
    """Aplica transformaciones o filtros secundarios al dataframe."""
    return df


def renderizar_kpis(df):
    """Muestra métricas principales para una sección."""
    if df is not None and not df.empty:
        col1, col2 = st.columns(2)
        col1.metric("Monto Total", formatear_monto(df["MontoTotalOC"].sum()))
        col2.metric("Total OC", f"{len(df):,}")


def renderizar_top_proveedores(df, tipo_compra, col_muni):
    """Muestra la tabla del Top Proveedores."""
    if df is not None and not df.empty:
        df_tabla = (
            df.groupby("Proveedor")
            .agg({"MontoTotalOC": "sum", "codigoOC": "count"})
            .reset_index()
        )
        df_tabla["MontoTotalOC"] = df_tabla["MontoTotalOC"].apply(
            formatear_monto
        )

        st.dataframe(
            df_tabla,
            column_config={
                "codigoOC": "Cantidad OC",
                "Proveedor": "Nombre Proveedor",
                "MontoTotalOC": "Monto Total",
            },
            use_container_width=True,
            height=350,
            hide_index=True,
        )
    else:
        st.warning(
            "No hay registros que coincidan con los filtros seleccionados."
        )


def renderizar_resumen_consolidado(dict_dfs):
    """Renderiza la vista comparativa global de los 4 mecanismos."""
    st.header("📊 Resumen Consolidado - Comparativa de Mecanismos")

    resumen_data = []
    for mecanismo, df in dict_dfs.items():
        if df is not None and not df.empty:
            resumen_data.append(
                {
                    "Mecanismo": mecanismo,
                    "Monto Total (CLP)": df["MontoTotalOC"].sum(),
                    "N° Órdenes de Compra": len(df),
                    "Monto Promedio por OC": df["MontoTotalOC"].mean(),
                    "Proveedores Únicos": (
                        df["Proveedor"].nunique()
                        if "Proveedor" in df.columns
                        else 0
                    ),
                }
            )

    if not resumen_data:
        st.warning(
            "No hay datos suficientes para generar el resumen consolidado."
        )
        return

    df_resumen = pd.DataFrame(resumen_data)

    # KPIs Globales
    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Gasto Total Acumulado",
        formatear_monto(df_resumen["Monto Total (CLP)"].sum()),
    )
    col2.metric(
        "Total Órdenes Emitidas",
        f"{df_resumen['N° Órdenes de Compra'].sum():,}",
    )
    col3.metric("Mecanismos Analizados", len(df_resumen))

    st.markdown("---")

    # Gráficos Comparativos
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.subheader("💰 Distribución del Monto por Mecanismo")
        fig_pie = px.pie(
            df_resumen,
            values="Monto Total (CLP)",
            names="Mecanismo",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_pie.update_traces(textinfo="percent+label")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_g2:
        st.subheader("📦 Cantidad de Órdenes de Compra")
        fig_bar = px.bar(
            df_resumen,
            x="Mecanismo",
            y="N° Órdenes de Compra",
            text="N° Órdenes de Compra",
            color="Mecanismo",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    st.subheader("📋 Tabla Comparativa Resumen")

    df_tabla = df_resumen.copy()
    df_tabla["Monto Total (CLP)"] = df_tabla["Monto Total (CLP)"].apply(
        formatear_monto
    )
    df_tabla["Monto Promedio por OC"] = df_tabla["Monto Promedio por OC"].apply(
        formatear_monto
    )

    st.dataframe(df_tabla, use_container_width=True, hide_index=True)