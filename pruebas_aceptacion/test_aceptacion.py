"""
PRUEBAS DE ACEPTACIÓN - AutoParts
=================================
¿En qué se diferencian de las pruebas unitarias (backend/tienda/tests.py)?
  - Las UNITARIAS prueban piezas sueltas del código (un modelo, una vista) usando
    una base de datos de prueba que Django crea y borra.
  - Las de ACEPTACIÓN prueban la aplicación YA DESPLEGADA (el contenedor corriendo),
    como lo haría un usuario real: abren páginas y llaman a la API por HTTP.
    Responden a la pregunta: "¿esta versión cumple lo que el negocio necesita?"

En el pipeline se ejecutan contra el entorno de STAGING. Si alguna falla,
el job de producción NO se ejecuta (el despliegue se detiene).

Ejecutar a mano (con la app corriendo en el puerto 8000):
    BASE_URL=http://localhost:8000 python -m unittest pruebas_aceptacion/test_aceptacion.py -v
"""
import os
import unittest
import uuid

import requests

# URL del entorno que se va a validar (el pipeline la entrega como variable de entorno)
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = 15  # segundos máximos por petición


def url(ruta):
    return f"{BASE_URL}{ruta}"


class PaginasPublicasAceptacion(unittest.TestCase):
    """Criterio de aceptación 1: un cliente puede navegar la tienda."""

    def test_home_carga(self):
        r = requests.get(url("/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)
        self.assertIn("AutoParts", r.text)

    def test_catalogo_carga(self):
        r = requests.get(url("/catalogo/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)

    def test_pagina_login_carga(self):
        r = requests.get(url("/login/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)

    def test_pagina_inexistente_devuelve_404(self):
        r = requests.get(url("/esta-pagina-no-existe/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 404)


class HealthCheckAceptacion(unittest.TestCase):
    """Criterio de aceptación 0: el servicio desplegado está vivo y conectado a su base de datos."""

    def test_health_check(self):
        r = requests.get(url("/api/health/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")


class ApiProductosAceptacion(unittest.TestCase):
    """Criterio de aceptación 2: el catálogo puede leer los productos desde la API."""

    def test_api_productos_responde_json(self):
        r = requests.get(url("/api/productos/"), timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)
        self.assertIn("application/json", r.headers.get("Content-Type", ""))

    def test_api_productos_parametro_invalido_no_rompe(self):
        # Regresión del hotfix 1.1.1: antes respondía 500
        r = requests.get(url("/api/productos/"), params={"per_page": "abc"}, timeout=TIMEOUT)
        self.assertEqual(r.status_code, 200)


class RegistroYLoginAceptacion(unittest.TestCase):
    """Criterio de aceptación 3: un cliente nuevo puede registrarse e iniciar sesión,
    y las credenciales incorrectas se rechazan (requisito de seguridad)."""

    def test_registro_y_login_de_cliente_nuevo(self):
        sufijo = uuid.uuid4().hex[:8]          # usuario distinto en cada ejecución
        email = f"cliente_{sufijo}@prueba.cl"
        clave = "Aceptacion1!"                 # cumple: mayúscula + símbolo

        registro = requests.post(url("/api/registro/"), timeout=TIMEOUT, data={
            "usuario": f"cliente_{sufijo}", "contraseña": clave, "email": email,
        })
        self.assertEqual(registro.status_code, 201, registro.text)
        self.assertIn("token", registro.json())

        login = requests.post(url("/api/login/"), timeout=TIMEOUT, data={
            "usuario": email, "contraseña": clave,
        })
        self.assertEqual(login.status_code, 200, login.text)
        self.assertIn("token", login.json())

    def test_login_con_clave_incorrecta_es_rechazado(self):
        r = requests.post(url("/api/login/"), timeout=TIMEOUT, data={
            "usuario": "nadie@prueba.cl", "contraseña": "incorrecta",
        })
        self.assertEqual(r.status_code, 401)

    def test_registro_con_clave_debil_es_rechazado(self):
        r = requests.post(url("/api/registro/"), timeout=TIMEOUT, data={
            "usuario": "debil", "contraseña": "sinmayuscula", "email": "debil@prueba.cl",
        })
        self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
