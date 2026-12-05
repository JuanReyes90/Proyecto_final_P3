"""
Configuración compartida de las pruebas automatizadas del Directorio de Contactos.

Variables de entorno opcionales:
  API_URL       URL base de la API     (por defecto http://localhost:3000/api/contactos)
  FRONTEND_URL  URL del frontend       (por defecto abre frontend/index.html como archivo)
  HEADLESS      "1" para correr Chrome sin ventana (por defecto se ve el navegador)
"""
import os
import uuid
from pathlib import Path

import pytest
import requests

RAIZ = Path(__file__).resolve().parent
API_URL = os.getenv("API_URL", "http://localhost:3000/api/contactos").rstrip("/")
FRONTEND_URL = os.getenv(
    "FRONTEND_URL", (RAIZ.parent / "frontend" / "index.html").as_uri()
)
HEADLESS = os.getenv("HEADLESS", "0") == "1"
CARPETA_CAPTURAS = RAIZ / "reports" / "capturas"

# Todo contacto que crean las pruebas empieza con este prefijo,
# así se limpian al final sin tocar los contactos reales.
PREFIJO = "QA-AUTO"


def nombre_unico(base="Contacto"):
    return f"{PREFIJO} {base} {uuid.uuid4().hex[:6]}"


# ---------------------------------------------------------------- API
@pytest.fixture(scope="session")
def api_url():
    try:
        requests.get(API_URL, timeout=5)
    except requests.exceptions.ConnectionError:
        pytest.exit(
            f"No se pudo conectar a la API en {API_URL}. "
            "Inicia el backend con 'npm start' dentro de la carpeta backend.",
            returncode=1,
        )
    return API_URL


@pytest.fixture
def crear_contacto(api_url):
    """Crea contactos por la API y los borra al terminar la prueba."""
    creados = []

    def _crear(**datos):
        cuerpo = {"nombre": nombre_unico(), "telefono": "809-555-0000"}
        cuerpo.update(datos)
        r = requests.post(api_url, json=cuerpo, timeout=10)
        assert r.status_code == 201, r.text
        contacto = r.json()
        creados.append(contacto["_id"])
        return contacto

    yield _crear

    for cid in creados:
        requests.delete(f"{api_url}/{cid}", timeout=10)


@pytest.fixture(scope="session", autouse=True)
def limpiar_datos_de_prueba():
    """Al final de toda la corrida borra cualquier contacto QA-AUTO que haya quedado."""
    yield
    try:
        contactos = requests.get(API_URL, timeout=10).json()
        for c in contactos:
            if c.get("nombre", "").startswith(PREFIJO):
                requests.delete(f"{API_URL}/{c['_id']}", timeout=10)
    except Exception:
        pass


# ---------------------------------------------------------------- Selenium
@pytest.fixture
def driver(api_url):
    from selenium import webdriver

    opciones = webdriver.ChromeOptions()
    if HEADLESS:
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,900")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")

    navegador = webdriver.Chrome(options=opciones)  # Selenium Manager descarga el driver
    navegador.implicitly_wait(0)
    yield navegador
    navegador.quit()


# ---------------------------------------------------------------- Reporte HTML
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Toma una captura al final de cada prueba de UI y la adjunta al reporte HTML."""
    resultado = yield
    reporte = resultado.get_result()
    if reporte.when != "call" or "driver" not in item.fixturenames:
        return

    navegador = item.funcargs.get("driver")
    if navegador is None:
        return

    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    estado = "OK" if reporte.passed else "FALLO"
    archivo = CARPETA_CAPTURAS / f"{item.name}_{estado}.png"
    try:
        navegador.save_screenshot(str(archivo))
        b64 = navegador.get_screenshot_as_base64()
    except Exception:
        return

    try:
        from pytest_html import extras
    except ImportError:
        return
    adjuntos = getattr(reporte, "extras", [])
    adjuntos.append(extras.png(b64, name=archivo.name))
    reporte.extras = adjuntos


def pytest_html_report_title(report):
    report.title = "Reporte de pruebas - Directorio de Contactos"
