from flask import Flask, request, jsonify
from datetime import datetime
from threading import Lock
import csv
import os

app = Flask(__name__)
DATA_FILE = os.getenv("DATA_FILE", "/data/lecturas.csv")
lock = Lock()

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/api/sensor")
def receive_sensor():
    data = request.get_json(silent=True)

    try:
        sensor = str(data["sensor"])
        temperatura = float(data["temperatura"])
        humedad = float(data["humedad"])
    except (TypeError, KeyError, ValueError):
        return jsonify({"error": "Datos invalidos"}), 400

    registro = {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "sensor": sensor,
        "temperatura": temperatura,
        "humedad": humedad
    }

    with lock:
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        existe = os.path.exists(DATA_FILE)

        with open(DATA_FILE, "a", newline="") as archivo:
            writer = csv.DictWriter(
                archivo, fieldnames=registro.keys()
            )
            if not existe:
                writer.writeheader()
            writer.writerow(registro)

    return jsonify(registro), 201

@app.get("/api/lecturas")
def readings():
    with lock:
        if not os.path.exists(DATA_FILE):
            return jsonify([])

        with open(DATA_FILE, newline="") as archivo:
            return jsonify(list(csv.DictReader(archivo)))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
