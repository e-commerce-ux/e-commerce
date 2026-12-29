import threading
import unittest

from dropship import comun, ficha, mercados, puntuacion
from dropship.comun import ErrorDropship
from tests.base import ConDatos, competidor, evidencia, proveedor, serie


class Registro(ConDatos):
    def test_duplicados(self):
        ficha.nueva("Quitapelusas eléctrico", ["fabric shaver"])
        for repetido in ("quitapelusas electricos", "Quita pelusas eléctrico", "Fabric shaver USB"):
            with self.assertRaisesRegex(ErrorDropship, "duplicado|registro"):
                ficha.nueva(repetido)
        ficha.nueva("Cepillo para perros")
        self.assertEqual(len(ficha.todas()), 2)

    def test_se_encuentra_por_nombre_o_alias(self):
        ficha.nueva("Quitapelusas eléctrico", ["fabric shaver"])
        for x in ("quitapelusas-electrico", "Quitapelusas Eléctrico", "Fabric Shaver", "quitapelusas"):
            self.assertEqual(ficha.cargar(x)["slug"], "quitapelusas-electrico")
        with self.assertRaisesRegex(ErrorDropship, "No hay ninguna ficha"):
            ficha.cargar("proyector")

    def test_nombre_peligroso(self):
        f = ficha.nueva("../../fuera: <b>x</b>")
        self.assertTrue(ficha.ruta(f["slug"]).resolve().is_relative_to(comun.dir_productos().resolve()))

    def test_todo_o_nada(self):
        self.producto()
        with self.assertRaisesRegex(ErrorDropship, "No se ha guardado nada"):
            ficha.anotar("Producto de prueba", {"proveedores": [proveedor()], "evidencias": [evidencia("anunciantes_activos", "muchos")]})
        self.assertEqual(ficha.cargar("Producto de prueba")["proveedores"], [])

    def test_un_dato_necesita_enlace(self):
        self.assertTrue(ficha.revisar(ficha.completar({"evidencias": [evidencia("anunciantes_activos", 5, fuente="lo he visto")]})))
        self.assertFalse(ficha.revisar(ficha.completar({"evidencias": [evidencia("anunciantes_activos", 5)]})))
        cero = lambda **k: ficha.revisar(ficha.completar({"evidencias": [evidencia("anunciantes_activos", 0, **k)]}))
        self.assertTrue(cero())  # un 0 sin explicar puede ser una página bloqueada
        self.assertFalse(cero(nota="De 28 anuncios leídos, ninguno era del producto"))
        self.assertTrue(ficha.revisar({"estado": "descartado"}))  # descartar exige decir por qué
        self.assertTrue(ficha.revisar({"motivo_descarte": "No deja margen con ese coste."}))
        self.assertFalse(ficha.revisar({"estado": "descartado", "motivo_descarte": "No deja margen con ese coste."}))

    def test_no_entran_ventas_inventadas(self):
        for campo in ("facturacion", "ventas", "beneficio", "ingresos"):
            self.assertTrue(ficha.revisar(ficha.completar({"competidores": [competidor(**{campo: 100000})]})), campo)
        self.assertFalse(ficha.revisar(ficha.completar({"competidores": [competidor(ventas=100, fuente_ventas="https://example.com/informe")]})))

    def test_reglas_de_evidencia(self):
        malas = [evidencia("cpa_equilibrio", 20), evidencia("hueco_de_marca", 0.5), evidencia("hueco_de_marca", 3, "estimacion"), evidencia("inventada", 1),
                 evidencia("anunciantes_activos", 5, mercado="XX"), evidencia("anunciantes_activos", 5, fecha="2027-01-01"), evidencia("anunciantes_activos", True)]
        for x in malas:
            self.assertTrue(ficha.revisar(ficha.completar({"evidencias": [x]})), x)

    def test_paises_se_guardan_como_codigo_y_se_comprueban(self):
        f = self.producto({"proveedores": [proveedor(origen="China", almacen="Unión Europea")], "competidores": [competidor(pais="España")]})
        self.assertEqual((f["proveedores"][0]["origen"], f["proveedores"][0]["almacen"], f["competidores"][0]["pais"]), ("CN", "UE", "ES"))
        for malo in ({"proveedores": [proveedor(2, almacen="China, España")]}, {"proveedores": [proveedor(2, almacen="Marte")]}, {"competidores": [competidor(2, pais="Tienda online")]}):
            with self.assertRaisesRegex(ErrorDropship, "no reconozco el país"):
                ficha.anotar(f["slug"], malo)
        for malo in ("ES", ["China"]):
            with self.assertRaisesRegex(ErrorDropship, "envia_a"):
                ficha.anotar(f["slug"], {"proveedores": [proveedor(2, envia_a=malo)]})

    def test_otro_producto_informa_pero_no_cuenta(self):
        ajeno = competidor(9, 5, otro_producto=True, anuncios={"activos": 1, "dias_max": 10, "dias_alcance": 10, "alcance_ue": 900000})
        f = self.producto({"competidores": [competidor(1), ajeno]})
        self.assertEqual([c["nombre"] for c in ficha.comparables(f)], ["Tienda 1"])
        self.assertEqual(puntuacion.medir(f, "ES")[0]["alcance_diario_anuncios"]["valor"], 3000)
        self.assertEqual(next(x for x in mercados.comparar(f) if x["pais"] == "ES")["competidores"], 1)
        with self.assertRaisesRegex(ErrorDropship, "otro_producto"):
            ficha.anotar(f["slug"], {"competidores": [competidor(3, otro_producto="si")]})

    def test_validado_no_se_pone_a_mano(self):
        self.assertTrue(ficha.revisar({"estado": "validado"}))
        self.assertTrue(ficha.revisar({"series": [serie([1, 2, 3])]}))
        self.assertTrue(ficha.revisar({"cosa_rara": 1}))

    def test_repetir_actualiza_en_vez_de_duplicar(self):
        self.producto({"proveedores": [proveedor(precio_unitario=8)]})
        f = ficha.anotar("Producto de prueba", {"proveedores": [proveedor(precio_unitario=7, stock=None)]})
        self.assertEqual(len(f["proveedores"]), 1)
        self.assertEqual(f["proveedores"][0]["precio_unitario"], 7)
        self.assertEqual(f["proveedores"][0]["stock"], 500)

    def test_dos_tareas_a_la_vez(self):
        self.producto()
        fallos = []

        def guarda(i):
            try:
                ficha.anotar("Producto de prueba", {"proveedores": [proveedor(i)], "competidores": [competidor(i)]})
            except Exception as e:  # noqa: BLE001
                fallos.append(e)
        hilos = [threading.Thread(target=guarda, args=(i,)) for i in range(12)]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        self.assertEqual(fallos, [])
        f = ficha.cargar("Producto de prueba")
        self.assertEqual((len(f["proveedores"]), len(f["competidores"])), (12, 12))


if __name__ == "__main__":
    unittest.main()
