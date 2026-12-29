"""Datos de prueba comunes. Son inventados y usan dominios example.com: no describen tiendas reales."""
import os
import shutil
import tempfile
import unittest

os.environ["DROPSHIP_SIN_RED"] = "1"
os.environ["DROPSHIP_HOY"] = "2026-12-29"

from dropship import comun, ficha, mercados  # noqa: E402

HOY = "2026-12-29"


def serie(valores, **k):
    return {"mercado": "ES", "termino": "prueba", "valores": valores, "inicio": "2021-12-01", "paso_dias": 30.44, "ultimo_parcial": False,
            "fuente": "https://trends.google.com/trends/explore?q=prueba", **k}


def proveedor(n=1, **k):
    return {"nombre": f"Proveedor {n}", "plataforma": "AliExpress", "url": f"https://example.com/proveedor/{n}", "precio_unitario": 8.0, "envio": 2.0, "moneda": "EUR", "moq": 1,
            "origen": "CN", "almacen": "ES", "plazo_min": 2, "plazo_max": 4, "valoracion": 4.8, "valoraciones": 900, "pedidos": 3000, "stock": 500, "branding": "si", "packaging": "si", "tipo": "dato", **k}


def competidor(n=1, precio=59.9, **k):
    return {"nombre": f"Tienda {n}", "url": f"https://tienda{n}.example.com/p", "pais": "ES", "precio": precio, "moneda": "EUR", "tipo": "dato",
            "anuncios": {"activos": 3, "dias_max": 60, "alcance_ue": 180000, "dias_alcance": 60, "url": f"https://www.facebook.com/ads/library/?id={n}"}, **k}


def evidencia(senal, valor, tipo="dato", mercado="ES", **k):
    base = {"senal": senal, "mercado": mercado, "valor": valor, "tipo": tipo, "fuente": f"https://example.com/{senal}"}
    if tipo != "dato":
        base["nota"] = "Motivo de prueba con texto suficiente"
    return {**base, **k}


def bueno():
    """Producto completo y con buenas cuentas: tiene que llegar a TESTEAR."""
    crece = [round(30 * 1.018 ** i + (3 if i % 12 in (10, 11) else 0)) for i in range(60)]
    return {
        "series": [serie(crece)] + [serie(crece, mercado=m) for m in ("FR", "DE", "IT")],
        "competidores": [competidor(1, 64.9), competidor(2, 69.9), competidor(3, 74.9)],
        "proveedores": [proveedor(1), proveedor(2, precio_unitario=8.5), proveedor(3, precio_unitario=9)],
        "cumplimiento": [{"requisito": "Responsable en la UE", "gravedad": "bloqueante", "estado": "resuelto", "fuente": "https://example.com/gpsr"}],
        "evidencias": [evidencia("anunciantes_activos", 6), evidencia("anunciantes_google", 3), evidencia("anuncios_30_dias", 15), evidencia("resenas_mercado", 2500), evidencia("precio_mercado", 68),
                       evidencia("hueco_de_marca", 0.8, "estimacion"), evidencia("demostrable_en_video", 1, "estimacion"), evidencia("problema_sin_resolver", 1, "estimacion"),
                       evidencia("potencial_marca", 1, "estimacion")],
    }


class ConDatos(unittest.TestCase):
    """Cada prueba usa una carpeta de datos propia y vacía."""

    def setUp(self):
        self.carpeta = tempfile.mkdtemp(prefix="dropship-")
        os.environ["DROPSHIP_DATOS"] = self.carpeta
        mercados._cambios = None

    def tearDown(self):
        os.environ.pop("DROPSHIP_DATOS", None)
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def producto(self, trozo=None, nombre="Producto de prueba"):
        ficha.nueva(nombre)
        return ficha.anotar(comun.slug(nombre), trozo) if trozo else ficha.cargar(nombre)
