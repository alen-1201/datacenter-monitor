import app as modulo
import pytest

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        modulo, "DATA_FILE",
        str(tmp_path / "lecturas.csv")
    )
    modulo.app.config["TESTING"] = True

    with modulo.app.test_client() as client:
        yield client

def test_health(client):
    respuesta = client.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json["status"] == "ok"

def test_sensor_valido(client):
    respuesta = client.post("/api/sensor", json={
        "sensor": "SENSOR-TEST",
        "temperatura": 24.5,
        "humedad": 50
    })
    assert respuesta.status_code == 201

def test_sensor_invalido(client):
    respuesta = client.post("/api/sensor", json={
        "sensor": "SENSOR-TEST"
    })
    assert respuesta.status_code == 400

def test_consultar_lecturas(client):
    client.post("/api/sensor", json={
        "sensor": "SENSOR-TEST",
        "temperatura": 24.5,
        "humedad": 50
    })

    respuesta = client.get("/api/lecturas")
    assert respuesta.status_code == 200
    assert len(respuesta.json) == 1
    assert respuesta.json[0]["sensor"] == "SENSOR-TEST"
