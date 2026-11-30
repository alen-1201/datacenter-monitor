import requests
import pandas as pd
import time
import os

URL = os.getenv("API_URL", "http://api:5000/api/lecturas")
DATA_DIR = "/data"

os.makedirs(DATA_DIR, exist_ok=True)

def automatizar():
    respuesta = requests.get(URL, timeout=5)
    respuesta.raise_for_status()

    datos = respuesta.json()

    if not datos:
        return

    df = pd.DataFrame(datos)

    df["temperatura"] = df["temperatura"].astype(float)
    df["humedad"] = df["humedad"].astype(float)

    condicion = (
        (df["temperatura"] >= 27) |
        (df["humedad"] < 40) |
        (df["humedad"] > 60)
    )

    df["estado"] = "NORMAL"
    df.loc[condicion, "estado"] = "ALERTA"

    alertas = df[df["estado"] == "ALERTA"]

    alertas.to_csv(
        f"{DATA_DIR}/alertas.tmp", index=False
    )
    os.replace(
        f"{DATA_DIR}/alertas.tmp",
        f"{DATA_DIR}/alertas.csv"
    )

    df.to_csv(
        f"{DATA_DIR}/reporte.tmp", index=False
    )
    os.replace(
        f"{DATA_DIR}/reporte.tmp",
        f"{DATA_DIR}/reporte.csv"
    )

    print(
        f"Reporte generado | Lecturas: {len(df)} | "
        f"Alertas: {len(alertas)}",
        flush=True
    )

    ultimo = df.iloc[-1]

    if ultimo["estado"] == "ALERTA":
        print(
            f"ALERTA: Temperatura {ultimo['temperatura']} C "
            f"- Humedad {ultimo['humedad']} %",
            flush=True
        )

while True:
    try:
        automatizar()
    except Exception as error:
        print(f"Bot: {error}", flush=True)

    time.sleep(5)
