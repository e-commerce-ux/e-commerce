import copy
import unittest

from dropship import comun, estadistica as est, ficha, finanzas, mercados, plan, puntuacion, revision, tendencias
from dropship.comun import ErrorDropship
from tests.base import ConDatos, bueno, competidor, evidencia, proveedor, serie


class Puntuacion(ConDatos):
    def test_configuracion_correcta(self):
        self.assertEqual(revision._config(), [])
        c = comun.config("puntuacion")["criterios"]
        self.assertEqual({k: v["puntos"] for k, v in c.items()}, {"demanda": 20, "tendencia": 15, "competencia": 15, "margen": 20, "publicidad": 10, "proveedores": 10, "diferenciacion": 10})

    def test_sin_datos_no_hay_puntos_ni_clasificacion(self):
        p = puntuacion.puntuar(self.producto())
        self.assertEqual((p["puntos"], p["confianza"]), (0, 0))
        self.assertEqual(p["veredicto"]["decision"], "INVESTIGAR MÁS")
        self.assertIn("Sin datos suficientes", p["clasificacion"])

    def test_producto_completo_llega_a_testear(self):
        p = puntuacion.puntuar(self.producto(bueno()))
        self.assertGreaterEqual(p["puntos"], 70)
        self.assertGreaterEqual(p["confianza"], 60)
        self.assertEqual(p["veredicto"]["decision"], "TESTEAR", p["veredicto"])

    def test_nota_alta_con_pocos_datos_no_basta(self):
        trozo = bueno()
        trozo["evidencias"] = [{**e, "tipo": "hipotesis", "nota": "Suposición sin comprobar todavía"} for e in trozo["evidencias"]]
        for x in trozo["proveedores"] + trozo["competidores"]:
            x.update(tipo="hipotesis", nota="Suposición sin comprobar todavía")
        p = puntuacion.puntuar(self.producto(trozo))
        self.assertNotEqual(p["veredicto"]["decision"], "TESTEAR")
        self.assertLess(p["puntos"], 70)

    def test_cada_freno_impide_testear(self):
        casos = {
            "sin proveedor comprobado": lambda t: [x.update(envio=None) for x in t["proveedores"]],
            "sin requisitos legales": lambda t: t.pop("cumplimiento"),
            "requisito bloqueante pendiente": lambda t: t["cumplimiento"][0].update(estado="pendiente"),
            "sin precio de competidores": lambda t: [x.update(precio=None) for x in t["competidores"]],
        }
        for i, (nombre, rompe) in enumerate(casos.items()):
            t = copy.deepcopy(bueno())
            rompe(t)
            p = puntuacion.puntuar(self.producto(t, f"Caso {'abcd'[i] * 9}"))
            self.assertEqual(p["veredicto"]["decision"], "INVESTIGAR MÁS", nombre)

    def test_descartes(self):
        t = bueno()
        t["cumplimiento"] = [{"requisito": "Prohibido en Meta", "gravedad": "bloqueante", "estado": "confirmado"}]
        self.assertEqual(puntuacion.puntuar(self.producto(t))["veredicto"]["decision"], "DESCARTAR")
        t = bueno()
        for x in t["proveedores"]:
            x["precio_unitario"] = 80
        p = puntuacion.puntuar(self.producto(t, "Carísimo"))
        self.assertEqual(p["veredicto"]["decision"], "DESCARTAR")
        self.assertIn("incluso sin pagar publicidad", p["veredicto"]["motivos"][0])

    def test_los_datos_viejos_bajan_la_confianza(self):
        t, viejo = bueno(), bueno()
        for apartado in ("evidencias", "competidores", "proveedores", "series"):
            for x in viejo[apartado]:
                x["fecha"] = "2026-03-01"
        a = puntuacion.puntuar(self.producto(t))
        b = puntuacion.puntuar(self.producto(viejo, "Antiguo"))
        self.assertLess(b["confianza"], 40)
        self.assertGreater(a["confianza"], b["confianza"])
        self.assertNotEqual(b["veredicto"]["decision"], "TESTEAR")

    def test_estimacion_vale_menos_que_dato(self):
        a = puntuacion.puntuar(self.producto({"evidencias": [evidencia("anunciantes_activos", 5)]}))
        b = puntuacion.puntuar(self.producto({"evidencias": [evidencia("anunciantes_activos", 5, "estimacion")]}, "Otro distinto"))
        competencia = lambda p: next(c["puntos"] for c in p["criterios"] if c["clave"] == "competencia")
        self.assertAlmostEqual(competencia(b), competencia(a) * 0.7, delta=0.1)  # los puntos van redondeados
        self.assertLess(b["puntos"], a["puntos"])

    def test_proveedor_sin_existencias_va_detras(self):
        f = self.producto({"proveedores": [proveedor(1, precio_unitario=6, stock=3), proveedor(2, precio_unitario=8, stock=900)]})
        self.assertEqual(finanzas.ordenar_proveedores(f, "ES")[0]["nombre"], "Proveedor 2")

    def test_sin_existencias_no_puntua_ni_se_puede_testear(self):
        t = bueno()
        for x in t["proveedores"]:
            x["stock"] = 4
        p = puntuacion.puntuar(self.producto(t))
        self.assertEqual(next(c["puntos"] for c in p["criterios"] if c["clave"] == "proveedores"), 0)
        self.assertEqual(p["veredicto"]["decision"], "INVESTIGAR MÁS")
        self.assertIn("menos de 20 unidades", " ".join(p["veredicto"]["motivos"]))
        t["proveedores"][0]["stock"] = None  # si no enseña existencias no se le penaliza: se pregunta
        self.assertEqual(puntuacion.medir(self.producto(t, "Otro sin dato"), "ES")[0]["proveedores_verificados"]["valor"], 1)

    def test_un_anunciante_suelto_no_es_demanda(self):
        f = self.producto({"evidencias": [evidencia("anunciantes_activos", 1, mercado=m) for m in comun.MERCADOS]})
        self.assertEqual(puntuacion.medir(f, "ES")[0]["mercados_con_demanda"]["valor"], 0)
        f = self.producto({"evidencias": [evidencia("anunciantes_activos", 15, mercado=m) for m in ("ES", "FR")]}, "Con anunciantes")
        self.assertEqual(puntuacion.medir(f, "ES")[0]["mercados_con_demanda"]["valor"], 2)
        dice = dict(mercados.respuestas(mercados.comparar(f)))
        self.assertIn("España, Francia", dice["Señales de demanda"])
        self.assertTrue(dice["Países investigados"].startswith("2 de 10"))
        f = self.producto({"evidencias": [evidencia("anunciantes_activos", 3)]}, "Un solo país")
        self.assertIn("no se puede comparar", dict(mercados.respuestas(mercados.comparar(f)))["Dónde hay menos anunciantes (con alguno activo)"])

    def test_dos_articulos_del_mismo_vendedor_son_un_proveedor(self):
        f = self.producto({"proveedores": [proveedor(1, nombre="Tienda Sol"), proveedor(2, nombre="Tienda Sol (70 cm)"), proveedor(3, nombre="Otra")]})
        self.assertEqual(puntuacion.medir(f, "ES")[0]["proveedores_verificados"]["valor"], 2)

    def test_un_termino_amplio_es_solo_una_estimacion(self):
        exacta, amplia = bueno(), bueno()
        for s in amplia["series"]:
            s["amplio"] = True
        a, b = puntuacion.puntuar(self.producto(exacta)), puntuacion.puntuar(self.producto(amplia, "Término amplio"))
        self.assertLess(b["puntos"], a["puntos"])
        self.assertEqual(puntuacion.medir(self.producto(amplia, "Otro amplio"), "ES")[0]["constancia_busqueda"]["tipo"], "estimacion")

    def test_solo_descarta_por_precio_si_falla_con_publicidad_barata(self):
        def con(precio):  # mismas cuentas, competidores más baratos
            t = bueno()
            t["competidores"] = [competidor(i, precio) for i in (1, 2, 3)]
            t["finanzas"] = {"ES": {"supuestos": {"precio_venta": {"valor": 64.9, "tipo": "estimacion", "nota": "Precio previsto"}}}}
            return puntuacion.puntuar(self.producto(t, f"A {precio}"))["veredicto"]
        fin = finanzas.analizar(self.producto(bueno(), "Referencia"), "ES", {"precio_venta": 64.9})
        self.assertLess(fin["precio_minimo_bueno"], fin["precio_minimo"])
        entre = (fin["precio_minimo_bueno"] + fin["precio_minimo"]) / 2 / 1.1
        self.assertEqual(con(round(entre, 2))["decision"], "INVESTIGAR MÁS")
        self.assertEqual(con(round(fin["precio_minimo_bueno"] / 1.3, 2))["decision"], "DESCARTAR")

    def test_el_descarte_a_mano_se_respeta(self):
        f = self.producto({**bueno(), "estado": "descartado", "motivo_descarte": "El fabricante dejó de hacerlo en noviembre."})
        p = puntuacion.puntuar(f)
        puntuacion.registrar(f, p)
        self.assertEqual((p["veredicto"]["decision"], f["estado"]), ("DESCARTAR", "descartado"))
        self.assertIn("dejó de hacerlo", p["veredicto"]["motivos"][0])
        f = ficha.anotar(f["slug"], {"estado": "idea"})  # vuelve a la lista
        self.assertEqual(puntuacion.puntuar(f)["veredicto"]["decision"], "TESTEAR")

    def test_estado_y_potencial(self):
        f = self.producto(bueno())
        p = puntuacion.puntuar(f)
        puntuacion.registrar(f, p)
        self.assertEqual(f["estado"], "candidato")
        self.assertGreaterEqual(p["potencial"], p["puntos"])
        f["estado"] = "validado"
        puntuacion.registrar(f, p)
        self.assertEqual(f["estado"], "validado")


class Tendencias(unittest.TestCase):
    def test_crece(self):
        a = tendencias.analizar([round(20 * 1.02 ** i) for i in range(60)], "2021-12-01", 30.44)
        self.assertGreater(a["crecimiento_interanual"], 15)

    def test_moda_pasajera(self):
        for antes in (42, 47, 52):  # pico hace 15, 10 y 5 meses
            v = ([3] * antes + [8, 45, 100, 80, 40, 18, 9, 6, 5, 4, 4, 3, 3, 3, 3, 3, 3, 3])[:60]
            self.assertEqual(tendencias.analizar(v, "2021-12-01", 30.44)["clase"], "pico pasajero", antes)

    def test_temporada_no_es_moda(self):
        ano = [100, 90, 50, 25, 15, 10, 10, 12, 20, 40, 70, 95]
        a = tendencias.analizar(ano * 5, "2022-01-01", 30.44)
        self.assertEqual((a["clase"], a["temporada"]), ("estable", "fuerte"))
        self.assertIn(12, a["meses_pico"])

    def test_con_pocas_busquedas_no_hay_tendencia(self):
        casi_vacia = ([0, 0, 0, 9, 0, 0, 7, 0, 0, 0, 0, 0] * 5)[:59] + [5]
        a = tendencias.analizar(casi_vacia, "2021-12-01", 30.44)
        self.assertEqual((a["clase"], a["crecimiento_interanual"], a["crecimiento_largo_plazo"], a["fiable"]), ("datos insuficientes", None, None, False))

    def test_un_trimestre_bueno_no_tapa_un_ano_malo(self):
        cae = [round(80 * 0.965 ** i) for i in range(60)]
        cae[-15:-12] = [4, 3, 4]
        a = tendencias.analizar(cae, "2021-12-01", 30.44)
        self.assertGreater(a["crecimiento_interanual"], 15)
        self.assertEqual((a["clase"], a["fiable"]), ("sin tendencia clara", False))

    def test_ceros_iniciales_no_son_crecimiento(self):
        a = tendencias.analizar([0] * 52 + [60, 70, 80, 90, 95, 100, 98, 97], "2021-12-01", 30.44)
        self.assertFalse(a["fiable"])


class Test(ConDatos):
    def test_estadistica(self):
        self.assertAlmostEqual(est.poisson_acumulada(0, 3), 0.0498, 4)
        self.assertAlmostEqual(est.poisson_acumulada(2, 1), 0.9197, 4)
        bajo, alto = est.intervalo_cpa(200, 10)
        self.assertTrue(bajo < 20 < alto)
        self.assertIsNone(est.intervalo_cpa(50, 0)[1])
        self.assertGreater(est.prob_cpa_menor(100, 20, 15), 0.99)
        self.assertLess(est.prob_cpa_menor(300, 2, 15), 0.01)

    def test_limites_del_plan(self):
        f = self.producto(bueno())
        p = plan.crear(f)
        self.assertAlmostEqual(p["minimo"] / p["cpa_equilibrio"], 3, 0)
        self.assertLess(p["cpa_objetivo"], p["cpa_equilibrio"])
        self.assertTrue(all(x["parar"] < y["parar"] for x, y in zip(p["tabla"], p["tabla"][1:])))
        self.assertIn("Parad si el gasto pasa de", plan.texto(p, f))

    def test_decisiones(self):
        f = self.producto(bueno())
        eq = plan.crear(f)["cpa_equilibrio"]
        casos = [(3.2 * eq, 0, "PARAR"), (1.5 * eq, 0, "SEGUIR"), (4 * eq, 12, "ESCALAR"), (9 * eq, 8, "SEGUIR"), (12 * eq, 9, "PARAR"), (2 * eq, 4, "SEGUIR")]
        for gasto, ventas, esperado in casos:
            r = plan.evaluar(f, {"gasto": gasto, "ventas": ventas, "plataforma": "TikTok"})
            self.assertEqual(r["decision"], esperado, (gasto / eq, ventas, r["motivo"]))

    def test_validado_solo_con_ventas_propias(self):
        f = self.producto(bueno())
        eq = plan.crear(f)["cpa_equilibrio"]
        plan.registrar(f, plan.evaluar(f, {"gasto": 4 * eq, "ventas": 12}))
        self.assertEqual(f["estado"], "validado")
        plan.registrar(f, plan.evaluar(f, {"gasto": 40 * eq, "ventas": 12}))
        self.assertEqual((f["estado"], len(f["tests"])), ("investigado", 1))

    def test_recargo_de_meta(self):
        f = self.producto(bueno())
        self.assertAlmostEqual(plan.evaluar(f, {"gasto": 100, "ventas": 3})["gasto"], 103)
        self.assertAlmostEqual(plan.evaluar(f, {"gasto": 100, "ventas": 3, "plataforma": "TikTok"})["gasto"], 100)

    def test_resultados_absurdos(self):
        f = self.producto(bueno())
        for malo in ({"gasto": 0, "ventas": 1}, {"gasto": 10, "ventas": -1}, {"gasto": 10, "ventas": 1.5}):
            with self.assertRaises(ErrorDropship):
                plan.evaluar(f, malo)


if __name__ == "__main__":
    unittest.main()
