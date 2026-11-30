import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="DataCenter Monitor",
    page_icon="server",
    layout="wide"
)

st.title("DataCenter Monitor")
st.subheader("Sistema automatizado de monitoreo ambiental")
st.caption("Prototipo IoT | Automatizacion | DevOps")

@st.fragment(run_every=5)
def dashboard():

    archivo = "/data/reporte.csv"

    if not os.path.exists(archivo):
        st.info("Esperando datos del sensor IoT...")
        return

    try:
        df = pd.read_csv(archivo)
    except (pd.errors.EmptyDataError, OSError):
        st.info("Actualizando datos...")
        return

    if df.empty:
        st.info("No existen mediciones.")
        return

    ultimo = df.iloc[-1]

    alertas = df[df["estado"] == "ALERTA"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Temperatura",
        f"{ultimo['temperatura']:.2f} C"
    )

    c2.metric(
        "Humedad",
        f"{ultimo['humedad']:.2f} %"
    )

    c3.metric("Total de lecturas", len(df))

    c4.metric("Alertas detectadas", len(alertas))

    if ultimo["estado"] == "ALERTA":
        st.error("ALERTA: Condiciones ambientales anormales")
    else:
        st.success("ESTADO NORMAL: Condiciones adecuadas")

    st.divider()

    historial = df.tail(30).copy()

    historial["fecha"] = pd.to_datetime(
        historial["fecha"]
    )

    g1, g2 = st.columns(2)

    with g1:
        st.subheader("Historial de temperatura")
        st.line_chart(
            historial.set_index("fecha")["temperatura"],
            color="#EF4444"
        )

    with g2:
        st.subheader("Historial de humedad")
        st.line_chart(
            historial.set_index("fecha")["humedad"],
            color="#2563EB"
        )

    st.divider()

    st.subheader("Registro de alertas")

    st.dataframe(
        alertas.tail(10).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Ultimas mediciones IoT")

    st.dataframe(
        df.tail(10).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Descargar reporte consolidado CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="reporte_ambiental.csv",
        mime="text/csv"
    )

dashboard()
