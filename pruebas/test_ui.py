"""
Pruebas automatizadas de la interfaz web con Selenium WebDriver (Chrome).
Cada prueba indica la historia de usuario (HU) que valida.
Necesita el backend corriendo (npm start) porque el frontend consume la API real.
"""
import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import FRONTEND_URL, nombre_unico

pytestmark = pytest.mark.ui

ESPERA = 10  # segundos


# ---------------------------------------------------------------- Ayudantes
def abrir_app(driver):
    driver.get(FRONTEND_URL)
    WebDriverWait(driver, ESPERA).until(
        lambda d: "Cargando" not in d.find_element(By.ID, "mensaje").text
    )


def xpath_tarjeta(nombre):
    return f"//div[contains(@class,'contacto-card')][h3[normalize-space()='{nombre}']]"


def esperar_tarjeta(driver, nombre):
    return WebDriverWait(driver, ESPERA).until(
        EC.visibility_of_element_located((By.XPATH, xpath_tarjeta(nombre)))
    )


def esperar_mensaje(driver, texto):
    WebDriverWait(driver, ESPERA).until(
        EC.text_to_be_present_in_element((By.ID, "mensaje"), texto)
    )


def escribir(driver, campo_id, texto):
    campo = driver.find_element(By.ID, campo_id)
    campo.clear()
    campo.send_keys(texto)


def borrar_por_nombre(api_url, nombre):
    for c in requests.get(api_url, timeout=10).json():
        if c["nombre"] == nombre:
            requests.delete(f"{api_url}/{c['_id']}", timeout=10)


# ---------------------------------------------------------------- HU-03 Listar
def test_la_pagina_carga_y_muestra_los_contactos(driver, crear_contacto):
    c = crear_contacto()
    abrir_app(driver)
    assert driver.find_element(By.TAG_NAME, "h1").text == "Directorio de Contactos"
    tarjeta = esperar_tarjeta(driver, c["nombre"])
    assert c["telefono"] in tarjeta.text


# ---------------------------------------------------------------- HU-01 Crear
def test_crear_contacto_desde_el_formulario(driver, api_url):
    nombre = nombre_unico("Maria")
    try:
        abrir_app(driver)
        escribir(driver, "nombre", nombre)
        escribir(driver, "telefono", "809-555-7788")
        escribir(driver, "correo", "maria@correo.com")
        escribir(driver, "empresa", "ITLA")
        escribir(driver, "notas", "Creado por Selenium")
        driver.find_element(By.ID, "btn-submit").click()

        esperar_mensaje(driver, "Contacto creado")
        tarjeta = esperar_tarjeta(driver, nombre)
        assert "809-555-7788" in tarjeta.text
        assert "maria@correo.com" in tarjeta.text
        # El formulario queda limpio para el siguiente registro
        assert driver.find_element(By.ID, "nombre").get_attribute("value") == ""
    finally:
        borrar_por_nombre(api_url, nombre)


# ---------------------------------------------------------------- HU-02 Validaciones
def test_no_permite_guardar_sin_campos_obligatorios(driver):
    abrir_app(driver)
    driver.find_element(By.ID, "btn-submit").click()

    form_valido = driver.execute_script(
        "return document.getElementById('form-contacto').checkValidity();")
    mensaje_nombre = driver.find_element(By.ID, "nombre").get_attribute("validationMessage")
    assert form_valido is False
    assert mensaje_nombre != ""
    assert "Contacto creado" not in driver.find_element(By.ID, "mensaje").text


def test_no_permite_guardar_con_correo_invalido(driver):
    abrir_app(driver)
    escribir(driver, "nombre", nombre_unico("Correo"))
    escribir(driver, "telefono", "809-000-0000")
    escribir(driver, "correo", "correo-invalido")
    driver.find_element(By.ID, "btn-submit").click()

    correo_valido = driver.execute_script(
        "return document.getElementById('correo').checkValidity();")
    assert correo_valido is False
    assert "Contacto creado" not in driver.find_element(By.ID, "mensaje").text


# ---------------------------------------------------------------- HU-07 Buscar
def test_buscar_contacto_por_nombre(driver, crear_contacto):
    buscado = crear_contacto(nombre=nombre_unico("Pedro Buscado"))
    otro = crear_contacto(nombre=nombre_unico("Luisa Otra"))
    abrir_app(driver)
    esperar_tarjeta(driver, buscado["nombre"])

    escribir(driver, "buscador", "pedro buscado")  # sin importar mayúsculas

    esperar_tarjeta(driver, buscado["nombre"])
    assert driver.find_elements(By.XPATH, xpath_tarjeta(otro["nombre"])) == []


def test_busqueda_sin_resultados_muestra_aviso(driver):
    abrir_app(driver)
    escribir(driver, "buscador", "zzz-nombre-que-no-existe-123")
    lista = driver.find_element(By.ID, "lista-contactos")
    assert "No hay contactos para mostrar" in lista.text


# ---------------------------------------------------------------- HU-05 Editar
def test_editar_contacto(driver, crear_contacto):
    c = crear_contacto(telefono="809-111-1111")
    abrir_app(driver)
    esperar_tarjeta(driver, c["nombre"]).find_element(By.CLASS_NAME, "btn-editar").click()

    assert driver.find_element(By.ID, "nombre").get_attribute("value") == c["nombre"]
    assert driver.find_element(By.ID, "btn-submit").text == "Guardar cambios"

    escribir(driver, "telefono", "829-999-9999")
    driver.find_element(By.ID, "btn-submit").click()

    esperar_mensaje(driver, "Contacto actualizado")
    WebDriverWait(driver, ESPERA).until(
        lambda d: "829-999-9999" in d.find_element(By.XPATH, xpath_tarjeta(c["nombre"])).text
    )
    assert driver.find_element(By.ID, "btn-submit").text == "Agregar contacto"


def test_cancelar_edicion_limpia_el_formulario(driver, crear_contacto):
    c = crear_contacto()
    abrir_app(driver)
    esperar_tarjeta(driver, c["nombre"]).find_element(By.CLASS_NAME, "btn-editar").click()

    cancelar = driver.find_element(By.ID, "btn-cancelar")
    assert cancelar.is_displayed()
    cancelar.click()

    assert driver.find_element(By.ID, "nombre").get_attribute("value") == ""
    assert driver.find_element(By.ID, "btn-submit").text == "Agregar contacto"
    assert not cancelar.is_displayed()


# ---------------------------------------------------------------- HU-06 Eliminar
def test_eliminar_contacto_confirmando(driver, crear_contacto, api_url):
    c = crear_contacto()
    abrir_app(driver)
    esperar_tarjeta(driver, c["nombre"]).find_element(By.CLASS_NAME, "btn-eliminar").click()

    alerta = WebDriverWait(driver, ESPERA).until(EC.alert_is_present())
    assert "eliminar" in alerta.text
    alerta.accept()

    esperar_mensaje(driver, "Contacto eliminado")
    WebDriverWait(driver, ESPERA).until(
        EC.invisibility_of_element_located((By.XPATH, xpath_tarjeta(c["nombre"])))
    )
    assert requests.get(f"{api_url}/{c['_id']}", timeout=10).status_code == 404


def test_cancelar_eliminacion_conserva_el_contacto(driver, crear_contacto, api_url):
    c = crear_contacto()
    abrir_app(driver)
    esperar_tarjeta(driver, c["nombre"]).find_element(By.CLASS_NAME, "btn-eliminar").click()

    WebDriverWait(driver, ESPERA).until(EC.alert_is_present()).dismiss()

    assert driver.find_element(By.XPATH, xpath_tarjeta(c["nombre"])).is_displayed()
    assert requests.get(f"{api_url}/{c['_id']}", timeout=10).status_code == 200
