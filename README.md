# DataCenter Monitor

Sistema automatizado de monitoreo ambiental de un centro de datos mediante sensores IoT simulados, automatización de alertas y reportes, contenedores Docker e integración y entrega continua (CI/CD).

## 1. Descripción del proyecto

El prototipo permite supervisar la temperatura y la humedad de un centro de datos a partir de mediciones generadas por un sensor simulado. Los datos se envían a una API REST, se almacenan en archivos CSV y se procesan mediante un bot que identifica condiciones anormales. Los resultados se presentan en un dashboard web con indicadores, gráficos históricos y reportes descargables.

El proyecto integra tres ejes temáticos: recepción y visualización de datos IoT, automatización de procesos y CI/CD con contenedores. No requiere sensores físicos, servicios de inteligencia artificial ni una base de datos externa.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.11 | Desarrollo de los componentes |
| Flask 3.1.0 | API REST |
| Requests 2.32.3 | Comunicación HTTP |
| Pandas 2.2.3 | Procesamiento de mediciones y reportes |
| Streamlit 1.41.1 | Dashboard web |
| Pytest 8.3.4 | Pruebas automatizadas |
| Docker y Docker Compose | Construcción y ejecución de contenedores |
| Git y GitHub | Control de versiones |
| GitHub Actions | Automatización del pipeline CI/CD |
| GitHub Container Registry (GHCR) | Publicación de la imagen Docker |

## 3. Arquitectura

```mermaid
flowchart LR
    S[Sensor simulado] -->|POST JSON| A[API Flask]
    A --> L[(lecturas.csv)]
    B[Bot automatizado] -->|GET lecturas| A
    B --> R[(reporte.csv)]
    B --> E[(alertas.csv)]
    R --> D[Dashboard Streamlit]
    D --> U[Navegador web]
```

Los cuatro servicios se ejecutan en contenedores independientes utilizando una misma imagen, `datacenter-monitor:1.0`, y una red interna administrada por Docker Compose. La API, el bot y el dashboard comparten la carpeta local `data` mediante un montaje de archivos.

| Servicio | Contenedor | Puerto publicado |
|---|---|---|
| api | dc-api | 5000 |
| sensor | dc-sensor | Ninguno |
| bot | dc-bot | Ninguno |
| dashboard | dc-dashboard | 8501 |

## 4. Estructura del código fuente

```text
DataCenterMonitor/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── data/
├── tests/
│   └── test_app.py
├── .dockerignore
├── .gitignore
├── app.py
├── sensor.py
├── bot.py
├── dashboard.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

| Archivo | Descripción |
|---|---|
| `app.py` | Recibe, valida, almacena y consulta las mediciones. |
| `sensor.py` | Genera mediciones simuladas y las envía a la API cada cinco segundos. |
| `bot.py` | Consulta mediciones, evalúa umbrales y genera archivos CSV. |
| `dashboard.py` | Presenta indicadores, gráficos, alertas y descarga de reportes. |
| `requirements.txt` | Define las dependencias de Python. |
| `Dockerfile` | Define la imagen base y la instalación de dependencias. |
| `docker-compose.yml` | Configura servicios, puertos, red y almacenamiento. |
| `tests/test_app.py` | Contiene cuatro pruebas automatizadas de la API. |
| `.github/workflows/ci-cd.yml` | Automatiza construcción, pruebas y publicación de la imagen. |
| `.gitignore` y `.dockerignore` | Excluyen archivos innecesarios del repositorio y de la imagen. |

## 5. Requisitos e instalación

Se requiere Docker Desktop en ejecución, con contenedores Linux habilitados, y Docker Compose. En Windows se puede utilizar WSL 2. Git es opcional para ejecutar una copia local del proyecto, pero es necesario para gestionar el repositorio desde la terminal. No se necesita instalar Python de forma independiente.

Verificar el entorno desde PowerShell:

```powershell
docker --version
docker compose version
docker info --format "{{.OSType}}"
```

Descomprimir el código fuente o clonar el repositorio (requiere autorización de acceso):

```powershell
git clone https://github.com/alen-1201/datacenter-monitor.git
cd datacenter-monitor
```

Si se utiliza el ZIP, ingresar a la carpeta descomprimida en lugar de ejecutar `git clone`. Crear la carpeta de datos si no existe:

```powershell
New-Item -ItemType Directory -Force -Path data
```

Validar la configuración, construir la imagen e iniciar los servicios:

```powershell
docker compose config --quiet
docker compose build api
docker compose up -d
docker compose ps
```

La primera construcción requiere conexión a Internet para descargar la imagen base y las dependencias. Los puertos 5000 y 8501 deben estar disponibles.

## 6. Acceso y funcionamiento

- Dashboard: <http://localhost:8501>
- Verificación de la API: <http://localhost:5000/health>
- Consulta de mediciones: <http://localhost:5000/api/lecturas>

El sensor genera una medición cada cinco segundos. Cada sexta iteración produce valores anormales para comprobar la detección de alertas. El bot consulta las lecturas cada cinco segundos y el dashboard actualiza su contenido con la misma periodicidad. Los intervalos efectivos pueden variar ligeramente por el tiempo de procesamiento y comunicación.

El dashboard presenta temperatura, humedad, cantidad de lecturas, cantidad de alertas, estado ambiental, gráficos de las últimas 30 mediciones, tablas de registros recientes y descarga del reporte consolidado.

### Umbrales de alerta

| Parámetro | Condición normal | Condición de alerta |
|---|---|---|
| Temperatura | Menor de 27 °C | Mayor o igual a 27 °C |
| Humedad relativa | Entre 40 % y 60 %, inclusive | Menor de 40 % o mayor de 60 % |

Basta que una de las condiciones de alerta se cumpla para clasificar una lectura como `ALERTA`. Los umbrales se definen en `bot.py` y son referenciales para fines académicos.

### Archivos generados

| Archivo | Contenido |
|---|---|
| `data/lecturas.csv` | Mediciones originales recibidas por la API. |
| `data/alertas.csv` | Lecturas clasificadas como alerta. |
| `data/reporte.csv` | Todas las lecturas procesadas con su estado. |

Los archivos se generan automáticamente. Los reportes y las alertas se actualizan a partir del historial de lecturas; no se envían notificaciones externas. Las fechas se registran según el reloj del contenedor, que en el entorno de prueba aparentemente utilizó UTC.

## 7. API REST

| Método | Endpoint | Respuesta esperada |
|---|---|---|
| GET | `/health` | HTTP 200, estado de disponibilidad |
| POST | `/api/sensor` | HTTP 201 para datos válidos; HTTP 400 para datos inválidos según la validación implementada |
| GET | `/api/lecturas` | HTTP 200, lista de mediciones almacenadas |

Ejemplo de envío manual desde PowerShell:

```powershell
$datos = @{
    sensor = 'SENSOR-TEST'
    temperatura = 32.5
    humedad = 70
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
    -Uri 'http://localhost:5000/api/sensor' `
    -ContentType 'application/json' `
    -Body $datos
```

La medición se incorporará al historial y será clasificada como alerta por el bot. Consultar los registros mediante:

```powershell
Invoke-RestMethod http://localhost:5000/health
Invoke-RestMethod http://localhost:5000/api/lecturas
```

## 8. Pruebas automatizadas

Construir la imagen actualizada y ejecutar las pruebas:

```powershell
docker compose build api
docker run --rm datacenter-monitor:1.0 python -m pytest tests -v
```

| Prueba | Validación |
|---|---|
| `test_health` | Disponibilidad de la API. |
| `test_sensor_valido` | Recepción de una medición válida. |
| `test_sensor_invalido` | Rechazo de una solicitud con campos faltantes. |
| `test_consultar_lecturas` | Recuperación de las mediciones almacenadas. |

Las pruebas utilizan archivos temporales y no modifican los registros históricos del prototipo.

Resultado observado el 30 de noviembre de 2026:

```text
4 passed in 0.16s
```

## 9. Pipeline CI/CD

El flujo de trabajo se encuentra en `.github/workflows/ci-cd.yml`. Se ejecuta automáticamente al enviar cambios a la rama `main` y también admite ejecución manual desde GitHub Actions.

```mermaid
flowchart LR
    G[Push a main] --> C[Descargar código]
    C --> B[Construir imagen Docker]
    B --> T[Ejecutar pruebas]
    T -->|Éxito| A[Autenticar en GHCR]
    A --> P[Publicar imagen latest]
```

La autenticación utiliza el token `GITHUB_TOKEN` proporcionado por GitHub Actions, con permisos de lectura del repositorio y escritura de paquetes. Si las pruebas fallan, las etapas posteriores de publicación no se ejecutan bajo la configuración actual.

- Repositorio: <https://github.com/alen-1201/datacenter-monitor>
- Ejecuciones: <https://github.com/alen-1201/datacenter-monitor/actions>
- Imagen publicada: `ghcr.io/alen-1201/datacenter-monitor:latest`

El repositorio y el paquete son privados según la configuración utilizada durante las pruebas. Se requiere autorización para acceder a ellos. El pipeline implementa integración y entrega continua; no actualiza automáticamente los contenedores locales ni despliega en un servidor de producción.

## 10. Administración del prototipo

| Comando | Función |
|---|---|
| `docker compose ps` | Consultar estado de servicios. |
| `docker logs --tail 10 dc-sensor` | Revisar el envío de mediciones. |
| `docker logs --tail 10 dc-bot` | Revisar alertas y reportes. |
| `docker stats --no-stream` | Consultar consumo de recursos. |
| `docker compose stop` | Detener los servicios sin eliminarlos. |
| `docker compose start` | Reiniciar los servicios detenidos. |
| `docker compose down` | Eliminar contenedores y red del proyecto. |
| `docker compose up -d --build` | Reconstruir y ejecutar tras cambios en el código. |

Los archivos CSV de la carpeta `data` se conservan al detener o eliminar los contenedores. Para respaldarlos, detener primero los servicios y copiar la carpeta.

### Ejecución sin conexión a Internet

En una computadora que ya tenga la imagen construida:

```powershell
docker save -o datacenter-monitor.tar datacenter-monitor:1.0
```

Transportar el archivo TAR junto con la carpeta del proyecto. En el equipo de destino, abrir Docker Desktop e ingresar a la carpeta del proyecto:

```powershell
docker load -i datacenter-monitor.tar
docker compose up -d --no-build
```

Esta alternativa requiere una arquitectura compatible, Docker operativo y la imagen exportada correctamente.

## 11. Resultados obtenidos

| Indicador | Resultado observado |
|---|---|
| Ejes temáticos implementados | 3 |
| Contenedores operativos | 4 de 4 |
| Tiempo en ejecución observado | Aproximadamente 4 horas |
| Pruebas automatizadas | 4 de 4 exitosas |
| Duración de las pruebas locales | 0.16 segundos |
| Duración del pipeline CI/CD | 1 minuto y 2 segundos |
| Memoria total de los contenedores | 235.42 MiB |
| CPU total de los contenedores | 0.06 % |
| Publicación de imagen en GHCR | Exitosa |

Los valores de CPU y memoria corresponden a una medición puntual mediante `docker stats --no-stream`; no incluyen el consumo propio de Docker Desktop y WSL 2. El funcionamiento del dashboard, las alertas y los reportes se verificó durante la ejecución del prototipo.

## 12. Alcance y limitaciones

La solución se desarrolló como prototipo académico. Las mediciones son simuladas, el almacenamiento se realiza en CSV y la API utiliza el servidor de desarrollo de Flask, sin autenticación ni cifrado HTTPS. El bot vuelve a consultar el historial completo en cada ciclo, lo cual puede incrementar el consumo de recursos a medida que crecen los datos. No se han realizado pruebas de carga, alta disponibilidad ni validación con sensores físicos. Por ello, la configuración actual está destinada a demostraciones en un entorno controlado y no a producción.

El acceso al demo es local y requiere que los contenedores estén en ejecución. Las evidencias de implementación y las capturas de pantalla se presentan en el informe técnico final del proyecto.
