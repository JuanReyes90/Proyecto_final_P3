"""
Pruebas automatizadas de la API REST (/api/contactos) con pytest + requests.
Cada prueba indica la historia de usuario (HU) que valida.
"""
import time

import pytest
import requests

from conftest import nombre_unico

pytestmark = pytest.mark.api

ID_INEXISTENTE = "64b7f0f0f0f0f0f0f0f0f0f0"  # ObjectId válido que no existe


# ---------------------------------------------------------------- Listar (HU-03)
def test_listar_contactos_devuelve_200_y_una_lista(api_url):
    r = requests.get(api_url, timeout=10)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_lista_ordenada_del_mas_reciente_al_mas_antiguo(api_url, crear_contacto):
    primero = crear_contacto()
    segundo = crear_contacto()
    ids = [c["_id"] for c in requests.get(api_url, timeout=10).json()]
    assert ids.index(segundo["_id"]) < ids.index(primero["_id"])


# ---------------------------------------------------------------- Crear (HU-01, HU-02)
def test_crear_contacto_valido_devuelve_201(api_url, crear_contacto):
    nombre = nombre_unico("Ana")
    c = crear_contacto(nombre=nombre, telefono="809-555-1234",
                       correo="ana@correo.com", empresa="ITLA", notas="Compañera")
    assert c["nombre"] == nombre
    assert c["correo"] == "ana@correo.com"
    assert "_id" in c and "createdAt" in c and "updatedAt" in c


def test_crear_quita_espacios_sobrantes(api_url, crear_contacto):
    nombre = nombre_unico("Espacios")
    c = crear_contacto(nombre=f"   {nombre}   ", telefono="  809-555-0001  ")
    assert c["nombre"] == nombre
    assert c["telefono"] == "809-555-0001"


@pytest.mark.parametrize("cuerpo, campo", [
    ({"telefono": "809-555-0000"}, "nombre"),
    ({"nombre": "QA-AUTO Sin telefono"}, "telefono"),
])
def test_crear_sin_campo_obligatorio_devuelve_400(api_url, cuerpo, campo):
    r = requests.post(api_url, json=cuerpo, timeout=10)
    assert r.status_code == 400
    assert "obligatorio" in r.json()["error"]


def test_crear_con_correo_invalido_devuelve_400(api_url):
    r = requests.post(api_url, json={"nombre": nombre_unico(), "telefono": "809",
                                     "correo": "correo-sin-arroba"}, timeout=10)
    assert r.status_code == 400
    assert "Correo inválido" in r.json()["error"]


# ---------------------------------------------------------------- Ver detalle (HU-04)
def test_obtener_contacto_por_id(api_url, crear_contacto):
    c = crear_contacto()
    r = requests.get(f"{api_url}/{c['_id']}", timeout=10)
    assert r.status_code == 200
    assert r.json()["nombre"] == c["nombre"]


def test_obtener_id_inexistente_devuelve_404(api_url):
    r = requests.get(f"{api_url}/{ID_INEXISTENTE}", timeout=10)
    assert r.status_code == 404
    assert r.json()["mensaje"] == "Contacto no encontrado"


def test_obtener_id_mal_formado_devuelve_400(api_url):
    r = requests.get(f"{api_url}/esto-no-es-un-id", timeout=10)
    assert r.status_code == 400
    assert r.json()["mensaje"] == "ID de contacto no válido"


# ---------------------------------------------------------------- Editar (HU-05)
def test_actualizar_contacto_devuelve_200_con_los_cambios(api_url, crear_contacto):
    c = crear_contacto()
    r = requests.put(f"{api_url}/{c['_id']}",
                     json={"telefono": "829-111-2222", "empresa": "Nueva"}, timeout=10)
    assert r.status_code == 200
    assert r.json()["telefono"] == "829-111-2222"
    assert r.json()["empresa"] == "Nueva"
    assert r.json()["nombre"] == c["nombre"]


def test_actualizar_con_correo_invalido_devuelve_400(api_url, crear_contacto):
    c = crear_contacto()
    r = requests.put(f"{api_url}/{c['_id']}", json={"correo": "malo"}, timeout=10)
    assert r.status_code == 400


def test_actualizar_id_inexistente_devuelve_404(api_url):
    r = requests.put(f"{api_url}/{ID_INEXISTENTE}", json={"nombre": "X"}, timeout=10)
    assert r.status_code == 404


# ---------------------------------------------------------------- Eliminar (HU-06)
def test_eliminar_contacto_y_ya_no_existe(api_url, crear_contacto):
    c = crear_contacto()
    r = requests.delete(f"{api_url}/{c['_id']}", timeout=10)
    assert r.status_code == 200
    assert r.json()["mensaje"] == "Contacto eliminado correctamente"
    assert requests.get(f"{api_url}/{c['_id']}", timeout=10).status_code == 404


def test_eliminar_id_inexistente_devuelve_404(api_url):
    r = requests.delete(f"{api_url}/{ID_INEXISTENTE}", timeout=10)
    assert r.status_code == 404


# ---------------------------------------------------------------- No funcional (RNF-01)
def test_tiempo_de_respuesta_del_listado_menor_a_2_segundos(api_url):
    inicio = time.perf_counter()
    r = requests.get(api_url, timeout=10)
    duracion = time.perf_counter() - inicio
    assert r.status_code == 200
    assert duracion < 2, f"La API tardó {duracion:.2f} s"
