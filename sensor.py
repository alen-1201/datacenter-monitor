import requests
import random
import time
import os

URL = os.getenv(
    "API_URL",
    "http://api:5000/api/sensor"
)

contador = 0

while True:
    contador += 1

    if contador % 6 == 0:
        temperatura = round(random.uniform(30, 35), 2)
        humedad = round(random.uniform(65, 80), 2)
    else:
        temperatura = round(random.uniform(20, 26), 2)
        humedad = round(random.uniform(40, 60), 2)

    datos = {
        "sensor": "SENSOR-01",
        "temperatura": temperatura,
        "humedad": humedad
    }

    try:
        respuesta = requests.post(URL, json=datos, timeout=5)
        respuesta.raise_for_status()
        print(f"Datos enviados: {datos}", flush=True)
    except requests.RequestException as error:
        print(f"Error de conexion: {error}", flush=True)

    time.sleep(5)
