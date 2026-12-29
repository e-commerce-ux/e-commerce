import unittest

from dropship import finanzas, mercados
from dropship.comun import ErrorDropship
from tests.base import ConDatos, competidor, evidencia, proveedor

BASE = {"precio_venta": 39.9, "envio_cobrado": 0, "cambio": 1, "iva": 0.21, "precio_incluye_iva": 1, "unidades": 1, "coste_producto": 9.5, "iva_compra": 0, "transporte": 3, "arancel_pct": 0,
        "arancel_fijo": 0, "packaging": 0, "fulfillment": 0, "pasarela_pct": 0.021, "pasarela_fija": 0.3, "devoluciones_pct": 0.1, "coste_devolucion": 5, "recuperacion_pct": 0, "rechazos_pct": 0,
        "coste_rechazo": 0, "incidencias_pct": 0.02, "otros_pedido": 0.08, "fijos_mes": 32, "ventas_mes": 100, "cpa": 12}


class Calculo(unittest.TestCase):
    def test_caso_hecho_a_mano(self):
        r = finanzas.calcular(BASE)
        # 39,90 / 1,21 = 32,9752 · menos 12,50 = 20,4752
        self.assertAlmostEqual(r["ingreso"], 32.9752, 4)
        self.assertAlmostEqual(r["impuesto"], 6.9248, 4)
        self.assertAlmostEqual(r["bruto"], 20.4752, 4)
        # comisión 39,90 × 2,1 % + 0,30 = 1,1379 · devoluciones 10 % × (32,9752 + 5) = 3,7975 · incidencias 2 % × 12,50 = 0,25
        self.assertAlmostEqual(r["contribucion"], 20.4752 - 1.1379 - 3.7975 - 0.25 - 0.08, 3)
        self.assertAlmostEqual(r["cpa_equilibrio"], r["contribucion"] - 0.32, 6)
        self.assertAlmostEqual(r["neto"], r["cpa_equilibrio"] - 12, 6)

    def test_facturacion_no_es_beneficio(self):
        r = finanzas.calcular(BASE)
        m = finanzas.mensual(BASE, r, 100, 12)
        self.assertAlmostEqual(m["facturacion"], 3990)
        self.assertAlmostEqual(m["beneficio"], 100 * r["neto"], 6)
        self.assertLess(m["beneficio"], 0.1 * m["facturacion"])

    def test_objetivos_cumplen_su_margen(self):
        r = finanzas.calcular(BASE)
        for margen in (0, 0.05, 0.1, 0.15, 0.2, 0.3):
            o = finanzas.objetivo(BASE, r, margen)
            otra = finanzas.calcular({**BASE, "cpa": o["cpa_max"]})
            self.assertAlmostEqual(otra["margen_neto"], margen, 9)
            self.assertAlmostEqual(o["roas"], 39.9 / o["cpa_max"], 9)
            self.assertAlmostEqual(o["roas"] / o["roas_sin_iva"], 1.21, 9)

    def test_objetivo_imposible(self):
        r = finanzas.calcular({**BASE, "coste_producto": 25})
        self.assertIsNone(finanzas.objetivo(BASE, r, 0.3)["cpa_max"])

    def test_precio_minimo(self):
        r = finanzas.calcular(BASE)
        precio = finanzas.precio_minimo(BASE, r, 12, 0.15)
        self.assertAlmostEqual(finanzas.calcular({**BASE, "precio_venta": precio})["margen_neto"], 0.15, 9)

    def test_sensibilidad_coincide_con_el_calculo_completo(self):
        for extra in ({}, {"rechazos_pct": 0.25, "coste_rechazo": 9, "recuperacion_pct": 0.5, "unidades": 2, "envio_cobrado": 4.9}, {"precio_incluye_iva": 0, "iva": 0.07, "cambio": 1.07}):
            v = {**BASE, **extra}
            r = finanzas.calcular(v)
            for precio in (25, 39.9, 80):
                for cpa in (0, 12, 40):
                    self.assertAlmostEqual(finanzas.neto_con(v, r, precio, cpa), finanzas.calcular({**v, "precio_venta": precio, "cpa": cpa})["neto"], 9)

    def test_impuesto_anadido_al_precio(self):
        r = finanzas.calcular({**BASE, "precio_incluye_iva": 0, "iva": 0.10})
        self.assertAlmostEqual(r["ingreso"], 39.9)
        self.assertAlmostEqual(r["cobrado_total"], 43.89)

    def test_formulas_solo_aritmeticas(self):
        with self.assertRaises((ValueError, KeyError)):
            finanzas.evalua("__import__('os')", {})


class ConFicha(ConDatos):
    def test_aduana_segun_el_almacen(self):
        desde_china = mercados.importacion("ES", proveedor(almacen="CN"))
        desde_espana = mercados.importacion("ES", proveedor(almacen="ES"))
        self.assertEqual(desde_china["arancel_fijo"]["valor"], 5)
        self.assertEqual(desde_espana["arancel_fijo"]["valor"], 0)
        self.assertEqual(mercados.importacion("ES", proveedor(almacen="PL"))["arancel_fijo"]["valor"], 0)
        self.assertEqual(mercados.importacion("ES", proveedor(almacen=None, origen=None))["arancel_fijo"]["tipo"], "hipotesis")

    def test_el_pais_se_entiende_por_nombre_o_codigo(self):
        for texto, codigo in (("China", "CN"), ("cn", "CN"), ("Unión Europea", "UE"), ("UE", "UE"), ("españa", "ES"), ("República Checa", "CZ"), ("EE. UU.", "US"), ("Países Bajos", "NL"), ("Marte", None), ("", None), (None, None)):
            self.assertEqual(mercados.codigo_pais(texto), codigo, texto)
        self.assertEqual(mercados.importacion("ES", proveedor(almacen="Unión Europea"))["arancel_fijo"]["valor"], 0)
        self.assertEqual(mercados.importacion("ES", proveedor(almacen="China"))["arancel_fijo"]["valor"], 5)

    def test_precio_de_venta_por_defecto(self):
        mercado = [evidencia("precio_mercado", 20)]
        f = self.producto({"proveedores": [proveedor()], "evidencias": mercado, "competidores": [competidor(1, 50), competidor(2, 60)]})
        self.assertEqual(finanzas.analizar(f, "ES")["valores"]["precio_venta"], 20)  # dos tiendas no dan un precio central
        otro = competidor(3, 500, otro_producto=True)
        f = self.producto({"proveedores": [proveedor()], "evidencias": mercado, "competidores": [competidor(1, 50), competidor(2, 60), otro]}, nombre="Dos y una ajena")
        self.assertEqual(finanzas.analizar(f, "ES")["valores"]["precio_venta"], 20)
        f = self.producto({"proveedores": [proveedor()], "evidencias": mercado, "competidores": [competidor(n, p) for n, p in ((1, 50), (2, 60), (3, 70), (4, 80))]}, nombre="Cuatro tiendas")
        self.assertEqual(finanzas.analizar(f, "ES")["valores"]["precio_venta"], 65)

    def test_iva_de_cada_pais(self):
        esperado = {"ES": 0.21, "FR": 0.20, "DE": 0.19, "IT": 0.22, "NL": 0.21, "PT": 0.23, "GB": 0.20}
        for pais, iva in esperado.items():
            self.assertEqual(mercados.pais(pais)["iva"]["valor"], iva)

    def test_faltan_datos(self):
        f = self.producto()
        with self.assertRaisesRegex(ErrorDropship, "Para calcular faltan"):
            finanzas.analizar(f, "ES")

    def test_capas_de_supuestos(self):
        f = self.producto({"proveedores": [proveedor()], "competidores": [competidor(1, 50), competidor(2, 60), competidor(3, 90)]})
        a = finanzas.analizar(f, "ES")
        self.assertEqual(a["valores"]["precio_venta"], 60)
        self.assertEqual(a["supuestos"]["precio_venta"]["tipo"], "estimacion")
        self.assertEqual(a["supuestos"]["coste_producto"]["tipo"], "dato")
        self.assertEqual(finanzas.analizar(f, "ES", {"precio_venta": 45})["valores"]["precio_venta"], 45)

    def test_otro_pais_sin_comprobar_es_hipotesis(self):
        f = self.producto({"proveedores": [proveedor()], "competidores": [competidor(1, 50)]})
        a = finanzas.analizar(f, "GB")
        self.assertEqual(a["supuestos"]["precio_venta"]["tipo"], "hipotesis")
        self.assertEqual(a["supuestos"]["coste_producto"]["tipo"], "hipotesis")
        self.assertAlmostEqual(a["pedido"]["cobrado"], 50, 1)
        self.assertEqual(a["moneda"], "GBP")

    def test_cpa_de_referencia(self):
        barato, caro = mercados.cpa_referencia("ES", 30), mercados.cpa_referencia("ES", 150)
        self.assertLess(barato["bajo"], barato["medio"])
        self.assertLess(barato["medio"], barato["alto"])
        self.assertLess(barato["medio"], caro["medio"])
        self.assertAlmostEqual(barato["cpc"], 0.51 * 1.03, 4)  # con el recargo de Meta en España
        self.assertAlmostEqual(mercados.cpa_referencia("DE", 30)["cpc"], 0.68, 4)

    def test_precio_necesario_a_partir_del_coste(self):
        costes = {"coste_producto": 8.0, "transporte": 0.0, "arancel_fijo": 5.0}
        for x in finanzas.precios_necesarios(None, "ES", costes):
            a = finanzas.analizar(None, "ES", {**costes, "precio_venta": x["precio"]})
            neto = a["pedido"]["cpa_equilibrio"] - x["cpa"]  # con ese precio y ese CPA queda justo el margen pedido
            self.assertAlmostEqual(neto / a["pedido"]["ingreso"], x["margen"], delta=0.002)
        precios = [x["precio"] for x in finanzas.precios_necesarios(None, "ES", costes)]
        self.assertEqual(precios, sorted(precios[:2]) + sorted(precios[2:]))
        self.assertLess(precios[0], precios[2])
        caro = finanzas.precios_necesarios(None, "ES", {**costes, "coste_producto": 20.0})
        self.assertGreater(caro[0]["precio"], precios[0])

    def test_porcentaje_mal_escrito(self):
        f = self.producto({"proveedores": [proveedor()], "competidores": [competidor()]})
        with self.assertRaisesRegex(ErrorDropship, "fracción"):
            finanzas.analizar(f, "ES", {"devoluciones_pct": 10})


if __name__ == "__main__":
    unittest.main()
