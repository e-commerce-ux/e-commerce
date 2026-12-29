"""Excel, CSV, informes, lector de tiendas y comandos, de principio a fin."""
import contextlib
import csv
import io
import json
import re
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree as ET

from dropship import comun, exportar, ficha, finanzas, informe, plan, red, semanal, tienda
from dropship.__main__ import main
from dropship.comun import ErrorDropship
from tests.base import ConDatos, bueno, competidor, proveedor

N = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class Hoja:
    """Lee un xlsx y recalcula sus fórmulas desde cero, como haría Excel."""

    def __init__(self, ruta):
        z = zipfile.ZipFile(ruta)
        raiz = ET.fromstring(z.read("xl/workbook.xml"))
        textos = ["".join(t.text or "" for t in s.iter(f"{{{N['x']}}}t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        self.hojas = [s.get("name") for s in raiz.find("x:sheets", N)]
        self.nombres = {d.get("name"): d.text.replace("$", "") for d in raiz.find("x:definedNames", N) if not d.get("name").startswith("_")}
        self.celdas, self.formulas = {}, {}
        for i, h in enumerate(self.hojas, 1):
            for c in ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml")).iter(f"{{{N['x']}}}c"):
                f, v = c.find("x:f", N), c.find("x:v", N)
                clave = f"{h}!{c.get('r')}"
                if f is not None:
                    self.formulas[clave] = f.text
                if v is not None:
                    self.celdas[clave] = textos[int(v.text)] if c.get("t") == "s" else v.text if c.get("t") == "str" else float(v.text)

    def valor(self, clave, vistos=()):
        assert clave not in vistos, f"referencia circular en {clave}"
        if clave not in self.formulas:
            return self.celdas.get(clave, 0)
        self.hoja, trozos = clave.split("!")[0], re.findall(r'"[^"]*"|\$?[A-Z]{1,2}\$?\d+(?![\w(])|[A-Za-z_]\w*|\d+\.?\d*(?:[eE][-+]?\d+)?|[-+*/(),><=]', self.formulas[clave])
        hoja = self.hoja

        def mira():
            return trozos[0] if trozos else None

        def compara():
            a = suma()
            if mira() in (">", "<", "="):
                op, b = trozos.pop(0), suma()
                return a > b if op == ">" else a < b if op == "<" else a == b
            return a

        def suma():
            a = producto()
            while mira() in ("+", "-"):
                a = a + producto() if trozos.pop(0) == "+" else a - producto()
            return a

        def producto():
            a = factor()
            while mira() in ("*", "/"):
                a = a * factor() if trozos.pop(0) == "*" else a / factor()
            return a

        def factor():
            t = trozos.pop(0)
            if t == "-":
                return -factor()
            if t == "(":
                a = compara()
                assert trozos.pop(0) == ")"
                return a
            if t.startswith('"'):
                return t[1:-1]
            if t == "IF":
                assert trozos.pop(0) == "("
                partes = [diferido()]
                while trozos.pop(0) == ",":
                    partes.append(diferido())
                return partes[1] if partes[0] else partes[2]
            if re.fullmatch(r"\$?[A-Z]{1,2}\$?\d+", t):
                return self.valor(f"{hoja}!{t.replace('$', '')}", (*vistos, clave))
            if re.match(r"\d", t):
                return float(t)
            return self.valor(self.nombres[t], (*vistos, clave))

        def diferido():
            try:
                return compara()
            except ZeroDivisionError:
                return None
        salida = compara()
        assert not trozos, (clave, trozos)
        return salida


class Excel(ConDatos):
    def comprueba(self, mercado="ES"):
        f = self.producto(bueno(), "Exportable")
        ruta, a = exportar.libro_finanzas(f, mercado)
        h = Hoja(ruta)
        self.assertEqual(h.hojas, ["Supuestos", "Resultado", "Objetivos", "Mensual", "Sensibilidad", "Leyenda"])
        self.assertGreater(len(h.formulas), 100)
        for clave in h.formulas:
            self.assertEqual(self.igual(h.valor(clave), h.celdas[clave]), True, (clave, h.formulas[clave], h.valor(clave), h.celdas[clave]))
        return h, a

    @staticmethod
    def igual(a, b):
        return a == b if isinstance(b, str) or isinstance(a, str) else abs(a - b) < 1e-6 * max(1, abs(b))

    def test_lo_guardado_coincide_con_las_formulas(self):
        self.comprueba()

    def test_otra_moneda(self):
        self.comprueba("GB")

    def test_al_cambiar_una_celda_sale_lo_mismo_que_en_python(self):
        h, a = self.comprueba()
        cambios = {"precio_venta": 49.5, "coste_producto": 13.2, "cpa": 41, "devoluciones_pct": 0.18, "unidades": 2, "rechazos_pct": 0.2, "coste_rechazo": 8, "fijos_mes": 210, "ventas_mes": 60}
        for k, x in cambios.items():
            h.celdas[h.nombres[k]] = float(x)
        v = {**a["valores"], **cambios}
        r = finanzas.calcular(v)
        for k in r:
            self.assertAlmostEqual(h.valor(h.nombres[k]), r[k], 7, k)
        for i, margen in enumerate((0, 0.05, 0.1, 0.15, 0.2, 0.3), 5):
            o = finanzas.objetivo(v, r, margen)
            self.assertTrue(self.igual(h.valor(f"Objetivos!B{i}"), o["cpa_max"] if o["cpa_max"] else "imposible"), margen)
            self.assertTrue(self.igual(h.valor(f"Objetivos!C{i}"), o["roas"] if o["cpa_max"] else "imposible"), margen)
        self.assertAlmostEqual(h.valor("Sensibilidad!E7"), r["neto"], 7)

    def test_csv_seguro_y_en_formato_espanol(self):
        t = bueno()
        t["competidores"].append(competidor(9, 1234.5, propuesta_valor="=HYPERLINK(\"http://x\")", nombre="+Oferta; con punto y coma"))
        self.producto(t, "Exportable")
        rutas = {Path(r).name: Path(r) for r in exportar.registro(ficha.todas())}
        self.assertEqual(set(rutas), {"dropship-intelligence.xlsx", "productos.csv", "proveedores.csv", "competidores.csv", "evidencias.csv", "paises.csv"})
        crudo = rutas["competidores.csv"].read_bytes()
        self.assertTrue(crudo.startswith(b"\xef\xbb\xbf"))
        filas = list(csv.DictReader(io.StringIO(crudo.decode("utf-8-sig")), delimiter=";"))
        peligrosa = next(x for x in filas if x["Precio"] == "1234,5")
        self.assertTrue(peligrosa["Propuesta de valor"].startswith("'="))
        self.assertEqual(peligrosa["Tienda"], "'+Oferta; con punto y coma")
        z = zipfile.ZipFile(rutas["dropship-intelligence.xlsx"])
        self.assertFalse(any(b"<f>" in z.read(n) for n in z.namelist() if "worksheets/sheet" in n))


class Informes(ConDatos):
    APARTADOS = ["1. Producto", "2. Oportunidad", "3. Mercados", "4. Competencia", "5. Proveedores", "6. Finanzas", "7. Estrategia", "8. Testing", "9. Veredicto"]

    def test_nueve_apartados_siempre(self):
        for trozo, nombre in ((None, "Vacío"), (bueno(), "Completo")):
            f = self.producto(trozo, nombre)
            t = informe.crear(f)
            self.assertEqual(re.findall(r"^## (\d\. \w+)", t, re.M), self.APARTADOS)
            self.assertNotIn("None", t)
            self.assertNotIn("nan", t.lower().split())
            self.assertIn("eso solo lo dirá vuestro test", t)

    def test_distingue_investigado_de_validado(self):
        f = self.producto(bueno(), "Completo")
        eq = plan.crear(f)["cpa_equilibrio"]
        plan.registrar(f, plan.evaluar(f, {"gasto": 4 * eq, "ventas": 12}))
        t = informe.crear(f)
        self.assertIn("Ha demostrado venderse con beneficio en vuestro propio test", t)
        self.assertIn("Resultados propios", t)

    def test_descartado_no_propone_gastar(self):
        t = bueno()
        for x in t["proveedores"]:
            x["precio_unitario"] = 80
        self.assertIn("No se recomienda gastar en un test", informe.crear(self.producto(t, "Caro")))

    def test_semanal(self):
        self.producto(bueno(), "Completo")
        self.producto(None, "Vacío")
        nombre, t = semanal.crear(ficha.todas())
        self.assertEqual(nombre, "2026-S53")
        self.assertIn("**2 productos en el registro**", t)
        self.assertLess(t.index("| Completo"), t.index("| Vacío"))
        self.assertIn("ninguno", semanal.crear([])[1])


FICHA = """<html lang="es"><head><meta property="og:title" content="Lámpara &amp; luz"><meta property="og:price:amount" content="1.029,95"><meta property="og:price:currency" content="EUR">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProductGroup","name":"Lámpara","hasVariant":[{"@type":"Product","offers":{"@type":"Offer","price":"29.95","priceCurrency":"EUR","availability":"https://schema.org/InStock"}},
{"@type":"Product","offers":{"price":"34.95","priceCurrency":"EUR"}}],"aggregateRating":{"ratingValue":"4.7","reviewCount":"1,204"}}</script></head>
<body><script>var x={"price":2995,"compare_at_price":4999}; Shopify.country = "ES"; fbq('init')</script>judge.me releasit-cod-form cdn.shopify.com</body></html>"""


class Tiendas(ConDatos):
    def test_ficha(self):
        p = tienda.leer_ficha(FICHA, "https://t.example.com/products/lampara")
        self.assertEqual((p["nombre"], p["precio"], p["moneda"], p["antes"], p["nota"], p["resenas"], p["disponible"]), ("Lámpara", 29.95, "EUR", 49.99, 4.7, 1204, True))

    def test_numeros(self):
        for texto, valor in (("29,95 €", 29.95), ("1.029,95", 1029.95), ("1,029.95", 1029.95), ("$39", 39), ("1.200", 1200), ("", None), (None, None), (18.5, 18.5)):
            self.assertEqual(tienda._numero(texto), valor, texto)

    def test_tienda_entera(self):
        paginas = {"https://t.example.com": FICHA, "https://t.example.com/sitemap.xml": "<sitemapindex><loc>https://t.example.com/sitemap_products_1.xml?from=1&amp;to=2</loc></sitemapindex>",
                   "https://t.example.com/sitemap_products_1.xml?from=1&to=2": "<urlset><url><loc>https://t.example.com/products/a</loc><lastmod>2026-12-01T10:00</lastmod></url><url><loc>https://t.example.com/products/b</loc><lastmod>2026-12-20T10:00</lastmod></url></urlset>",
                   "https://t.example.com/products/a": FICHA, "https://t.example.com/products/b": FICHA}
        with mock.patch.object(red, "permitido", return_value=True), mock.patch.object(red, "bajar", side_effect=lambda u, *a: paginas[u]):
            t = tienda.leer("t.example.com")
        self.assertEqual((t["pais"], t["productos_en_catalogo"], t["novedades"][0]["url"][-1], t["con_descuento"]), ("ES", 2, "b", 2))
        self.assertEqual(t["pixeles"], ["Meta"])
        self.assertIn("Contra reembolso", t["herramientas"])
        self.assertIn("No se muestran ventas ni facturación", tienda.texto(t))

    def test_respeta_robots(self):
        with mock.patch.object(red, "permitido", return_value=False), self.assertRaisesRegex(ErrorDropship, "robots.txt"):
            tienda.leer("https://t.example.com")
        red._robots.clear()
        with mock.patch.object(red, "bajar", return_value="User-agent: *\nDisallow: /privado"):
            self.assertTrue(red.permitido("https://r.example.com/products/a"))
            self.assertFalse(red.permitido("https://r.example.com/privado/a"))
        red._robots.clear()
        self.assertFalse(red.permitido("https://caida.example.com/x"))  # sin respuesta no se insiste
        red._robots.clear()


class Comandos(ConDatos):
    def lanza(self, *argumentos):
        salida, fallo = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(fallo):
            codigo = main(list(argumentos))
        return codigo, salida.getvalue(), fallo.getvalue()

    def test_recorrido_completo(self):
        self.assertEqual(self.lanza("nuevo", "Producto estrella", "--alias", "star product")[0], 0)
        codigo, _, fallo = self.lanza("nuevo", "producto estrellas")
        self.assertEqual(codigo, 1)
        self.assertIn("duplicado", fallo)
        ruta = comun.dir_datos() / ".tmp" / "x.json"
        comun.escribir_texto(ruta, json.dumps(bueno(), ensure_ascii=False))
        self.assertEqual(self.lanza("anotar", "star product", str(ruta))[0], 0)
        self.assertFalse(ruta.exists())
        for orden, espera in ((("ver", "producto-estrella"), "comprobados"), (("lista",), "TESTEAR"), (("buscar", "estrella"), "Producto estrella"), (("puntuar", "producto-estrella"), "TESTEAR"),
                              (("mercados", "producto-estrella"), "Mejor logística"), (("plan-test", "producto-estrella"), "Presupuesto máximo"), (("rentabilidad", "producto-estrella"), "Excel editable"),
                              (("rentabilidad", "producto-estrella", "--poner", "precio_venta=49,90", "devoluciones_pct=12%", "--simular"), "no se ha guardado"), (("informe", "producto-estrella"), "informe.md"),
                              (("exportar",), "productos.csv"), (("semanal",), "Informe semanal"), (("rentabilidad", "--poner", "coste_producto=8", "transporte=0"), "Sí: sale de China"),
                              (("rentabilidad", "--mercado", "GB", "--poner", "coste_producto=8", "transporte=0"), "No: sale de Reino Unido"),
                              (("rentabilidad", "--poner", "coste_producto=8", "transporte=0", "precio_venta=40"), "se supone que viene de fuera"), (("senales",), "hueco_de_marca"), (("divisas",), "USD"),
                              (("resultado-test", "producto-estrella", "--gasto", "120,50", "--ventas", "3", "--clics", "150", "--impresiones", "9000", "--carritos", "9"), "SEGUIR")):
            codigo, salida, fallo = self.lanza(*orden)
            self.assertEqual(codigo, 0, (orden, fallo))
            self.assertIn(espera, salida, orden)
        self.assertEqual(ficha.cargar("producto-estrella")["estado"], "en_test")

    def test_poner_guarda_y_simular_no(self):
        self.producto({"proveedores": [proveedor()], "competidores": [competidor()]}, "Uno")
        self.lanza("rentabilidad", "uno", "--poner", "precio_venta=44,95", "--simular")
        self.assertEqual(ficha.cargar("uno")["finanzas"], {})
        self.lanza("rentabilidad", "uno", "--poner", "precio_venta=44,95")
        self.assertEqual(ficha.cargar("uno")["finanzas"]["ES"]["supuestos"]["precio_venta"]["valor"], 44.95)

    def test_errores_claros(self):
        for orden in (("rentabilidad", "nada"), ("rentabilidad", "--poner", "precio=3"), ("rentabilidad", "--poner", "precio_venta"), ("rentabilidad", "--poner", "precio_venta=hola"), ("mercados",), ("exportar",), ("anotar", "nada", "no-existe.json")):
            codigo, _, fallo = self.lanza(*orden)
            self.assertEqual(codigo, 1, orden)
            self.assertIn("No se ha podido completar", fallo)


if __name__ == "__main__":
    unittest.main()
