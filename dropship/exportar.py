"""Exportación a Excel y CSV.

finanzas.xlsx lleva las mismas fórmulas que usa Python (FORMULAS), no resultados copiados: al
cambiar una celda amarilla se recalcula todo.
"""
from __future__ import annotations

import csv
import io
import re

from . import comun, finanzas, mercados, puntuacion
from .comun import ErrorDropship
from .ficha import proveedor_verificado

FORMATO = {"pct": "0.0%", "eur": '#,##0.00 "€"', "num": "#,##0.00##", "si_no": "0"}
EXPLICA = {
    "cobrado": "Precio más envío, pasado a euros", "cobrado_total": "Lo que sale de la cuenta del cliente. Esto es facturación, no beneficio",
    "ingreso": "Lo cobrado menos el IVA. Sobre esto se calculan los márgenes", "impuesto": "Se cobra al cliente y se entrega a Hacienda",
    "producto": "Unidades por el precio de compra", "aranceles": "Solo si el paquete viene de fuera", "logistica": "Transporte, packaging y preparación",
    "coste_puesto": "Todo lo que cuesta que el pedido llegue al cliente", "bruto": "Ingreso menos coste del pedido. Falta pagar todo lo demás",
    "margen_bruto": "Beneficio bruto entre ingreso", "pasarela": "Se paga sobre el total cobrado, IVA incluido", "devoluciones": "Se devuelve el dinero y se pierde el producto, repartido entre todos los pedidos",
    "rechazos": "Solo contra reembolso", "incidencias": "Pedidos que hay que volver a mandar", "contribucion": "Lo que queda para publicidad, gastos fijos y beneficio",
    "contribucion_pct": "El margen anterior entre el ingreso", "fijo_pedido": "Gastos fijos entre pedidos del mes", "cpa_equilibrio": "Pagando más que esto por venta, se pierde dinero",
    "neto": "CPA de equilibrio menos CPA. Antes de Impuesto de Sociedades o IRPF", "margen_neto": "Beneficio neto entre ingreso",
    "factor_precio": "Auxiliar para la hoja Sensibilidad", "costes_sin_precio": "Auxiliar para la hoja Sensibilidad",
}


def _libro(ruta):
    try:
        import xlsxwriter
    except ImportError:
        raise ErrorDropship("Falta la pieza que crea los Excel. Instálala con: python -m pip install --user -r requirements.txt")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    return xlsxwriter.Workbook(str(ruta), {"strings_to_formulas": False, "strings_to_urls": False, "strings_to_numbers": False})


def _cerrar(libro, ruta) -> None:
    from xlsxwriter.exceptions import FileCreateError
    try:
        libro.close()
    except (FileCreateError, PermissionError):
        raise ErrorDropship(f"No puedo guardar {ruta}: ciérralo en Excel y repite.")


class _Estilos:
    def __init__(self, libro):
        self.libro, self.hechos = libro, {}

    def __call__(self, **k):
        clave = tuple(sorted(k.items()))
        if clave not in self.hechos:
            self.hechos[clave] = self.libro.add_format({"font_name": "Arial", "font_size": 10, "valign": "top", **k})
        return self.hechos[clave]


def libro_finanzas(ficha: dict, mercado: str | None = None):
    """Calculadora editable de un producto en un país. Devuelve la ruta y el análisis."""
    mercado = mercado or ficha.get("mercado_objetivo", "ES")
    a = finanzas.analizar(ficha, mercado)
    v, r = a["valores"], a["pedido"]
    todo = {**v, **r}
    ruta = comun.dir_productos() / ficha["slug"] / ("finanzas.xlsx" if mercado == ficha.get("mercado_objetivo") else f"finanzas-{mercado}.xlsx")
    libro = _libro(ruta)
    f = _Estilos(libro)
    moneda = f'#,##0.00 "{mercados.pais(mercado)["moneda"]}"' if a["moneda"] != "EUR" else FORMATO["eur"]
    formato = lambda clase: moneda if clase == "local" else FORMATO[clase]
    cab = f(bold=True, bg_color="#E7E6E6", bottom=1, text_wrap=True)
    titulo, nota = f(bold=True, font_size=14), f(italic=True, font_color="#595959")
    editable = lambda clase: f(font_color="#0000FF", bg_color="#FFFF00", num_format=formato(clase))
    texto = f(text_wrap=True)
    pais = mercados.pais(mercado)["nombre"]

    # --- Supuestos
    h = libro.add_worksheet("Supuestos")
    h.set_column("A:A", 48); h.set_column("B:B", 14); h.set_column("C:C", 12); h.set_column("D:D", 62); h.set_column("E:E", 50)
    h.write("A1", f"{ficha['nombre']} · {pais}", titulo)
    h.write("A2", "Cambiad solo las celdas amarillas. Todo lo demás se recalcula solo.", nota)
    for c, x in enumerate(["Supuesto", "Valor", "Tipo", "De dónde sale", "Enlace"]):
        h.write(3, c, x, cab)
    for i, (k, (nombre, clase)) in enumerate(finanzas.CAMPOS.items(), start=4):
        s = a["supuestos"][k]
        h.write(i, 0, nombre, texto)
        h.write_number(i, 1, v[k], editable(clase))
        h.write(i, 2, comun.ETIQUETA_TIPO[s["tipo"]], texto)
        h.write_string(i, 3, str(s.get("nota") or ""), texto)
        h.write_string(i, 4, str(s.get("fuente") or ""), f(font_color="#595959"))
        libro.define_name(k, f"=Supuestos!$B${i + 1}")
        if clase == "pct":
            h.data_validation(i, 1, i, 1, {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1, "error_title": "Porcentaje", "error_message": "Escribid un porcentaje entre 0 % y 100 %."})
        elif clase == "si_no":
            h.data_validation(i, 1, i, 1, {"validate": "list", "source": [1, 0]})
    h.freeze_panes(4, 1)

    # --- Resultado
    h = libro.add_worksheet("Resultado")
    h.set_column("A:A", 48); h.set_column("B:B", 16); h.set_column("C:C", 72)
    h.write("A1", f"Resultado por pedido · {pais}", titulo)
    h.write("A2", "Importes en euros. Facturación no es beneficio.", nota)
    for c, x in enumerate(["Concepto", "Valor", "Qué es"]):
        h.write(3, c, x, cab)
    fuertes = {"ingreso", "bruto", "cpa_equilibrio", "neto"}
    for i, (k, nombre, formula, clase) in enumerate(finanzas.FORMULAS, start=4):
        negrita = {"bold": True} if k in fuertes else {}
        h.write(i, 0, nombre, f(text_wrap=True, **negrita))
        h.write_formula(i, 1, "=" + formula, f(num_format=FORMATO[clase], **negrita), r[k])
        h.write(i, 2, EXPLICA.get(k, ""), f(font_color="#595959", text_wrap=True))
        libro.define_name(k, f"=Resultado!$B${i + 1}")
    h.freeze_panes(4, 1)
    rojo = {"type": "cell", "criteria": "<", "value": 0, "format": libro.add_format({"font_color": "#C00000"})}
    h.conditional_format(4, 1, 3 + len(finanzas.FORMULAS), 1, rojo)

    # --- Objetivos
    h = libro.add_worksheet("Objetivos")
    h.set_column("A:D", 24)
    h.write("A1", "Qué CPA y qué ROAS hacen falta", titulo)
    h.write("A2", "El ROAS con IVA es el que suelen mostrar Meta y TikTok, porque Shopify les envía el total del pedido.", nota)
    for c, x in enumerate(["Margen neto que queréis", "CPA máximo", "ROAS necesario (con IVA)", "ROAS real (sin IVA)"]):
        h.write(3, c, x, cab)
    for i, o in enumerate(a["objetivos"], start=4):
        n = i + 1
        cpa = r["cpa_equilibrio"] - o["margen"] * r["ingreso"]
        h.write_number(i, 0, o["margen"], editable("pct"))
        h.write_formula(i, 1, f'=IF(cpa_equilibrio-A{n}*ingreso>0,cpa_equilibrio-A{n}*ingreso,"imposible")', f(num_format=FORMATO["eur"], align="right"), cpa if cpa > 0 else "imposible")
        h.write_formula(i, 2, f'=IF(cpa_equilibrio-A{n}*ingreso>0,cobrado_total/(cpa_equilibrio-A{n}*ingreso),"imposible")', f(num_format="0.00", align="right"), o["roas"] if cpa > 0 else "imposible")
        h.write_formula(i, 3, f'=IF(cpa_equilibrio-A{n}*ingreso>0,ingreso/(cpa_equilibrio-A{n}*ingreso),"imposible")', f(num_format="0.00", align="right"), o["roas_sin_iva"] if cpa > 0 else "imposible")

    # --- Mensual
    h = libro.add_worksheet("Mensual")
    h.set_column("A:A", 38); h.set_column("B:H", 18)
    h.write("A1", "Beneficio al mes", titulo)
    h.write("A2", "Sin Impuesto de Sociedades ni IRPF. El CPA suele subir al aumentar el presupuesto: no deis por hecho el mismo con 1.000 ventas.", nota)
    for c, x in enumerate(["Escenario", "CPA", "Ventas al mes", "Facturación con IVA", "Ingreso sin IVA", "Publicidad", "Beneficio neto", "Margen neto"]):
        h.write(3, c, x, cab)
    for i, m in enumerate(a["mensual"], start=4):
        n = i + 1
        h.write(i, 0, m["escenario"], texto)
        if m["escenario"] in ("CPA previsto", "Vuestro CPA medido"):
            h.write_formula(i, 1, "=cpa", f(num_format=FORMATO["eur"]), v["cpa"])
        elif m["escenario"].startswith("CPA que deja"):
            h.write_formula(i, 1, f"=cpa_equilibrio-{a['margen_test']}*ingreso", f(num_format=FORMATO["eur"]), m["cpa"])
        else:
            h.write_number(i, 1, m["cpa"], editable("eur"))
        h.write_number(i, 2, m["ventas"], f(font_color="#0000FF", bg_color="#FFFF00", num_format="#,##0"))
        for c, formula, clave, forma in ((3, f"=C{n}*cobrado_total", "facturacion", "eur"), (4, f"=C{n}*ingreso", "ingreso", "eur"), (5, f"=C{n}*B{n}", "publicidad", "eur"),
                                         (6, f"=C{n}*(contribucion-B{n})-fijos_mes", "beneficio", "eur"), (7, f"=G{n}/E{n}", "margen", "pct")):
            h.write_formula(i, c, formula, f(num_format=FORMATO[forma], **({"bold": True} if c == 6 else {})), m[clave])
    h.conditional_format(4, 6, 3 + len(a["mensual"]), 7, rojo)
    h.freeze_panes(4, 1)

    # --- Sensibilidad
    h = libro.add_worksheet("Sensibilidad")
    h.set_column("A:A", 24); h.set_column("B:H", 14)
    h.write("A1", "Beneficio neto por pedido según precio y CPA", titulo)
    h.write("A2", "Cada fila es un precio de venta y cada columna, un CPA. En rojo, se pierde dinero.", nota)
    h.write(3, 0, "Precio de venta \\ CPA", cab)
    partes = [0.25, 0.5, 0.75, 1, 1.25, 1.5]
    for c, q in enumerate(partes, start=1):
        h.write_formula(3, c, f"=cpa*{q}", f(bold=True, bg_color="#E7E6E6", num_format=FORMATO["eur"], bottom=1), v["cpa"] * q)
    for i, q in enumerate([0.8, 0.9, 1, 1.15, 1.3, 1.5, 2], start=4):
        h.write_formula(i, 0, f"=precio_venta*{q}", f(bold=True, num_format=moneda), v["precio_venta"] * q)
        for c, w in enumerate(partes, start=1):
            col = chr(65 + c)
            h.write_formula(i, c, f"=($A{i + 1}+envio_cobrado)/cambio*factor_precio-costes_sin_precio-{col}$4", f(num_format=FORMATO["eur"]),
                            finanzas.neto_con(v, r, v["precio_venta"] * q, v["cpa"] * w))
    h.conditional_format(4, 1, 10, len(partes), rojo)

    # --- Leyenda
    h = libro.add_worksheet("Leyenda")
    h.set_column("A:A", 24); h.set_column("B:B", 100)
    h.write("A1", "Cómo leer este archivo", titulo)
    for i, (x, y) in enumerate([
        ("Celda amarilla", "Se puede cambiar. El texto azul es un valor escrito a mano; el negro, un cálculo."),
        ("Dato", "Se ve en la página enlazada en la fecha de la investigación."), ("Estimación", "Referencia del sector o cálculo a partir de datos."), ("Hipótesis", "Suposición que tenéis que comprobar."),
        ("CPA", "Lo que gastáis en publicidad para conseguir una venta."), ("CPA previsto", "Es una referencia del sector hasta que hagáis un test. Después, poned el vuestro en la hoja Supuestos."),
        ("ROAS", "Ventas atribuidas entre gasto en anuncios. No es beneficio."), ("Porcentajes", "Se escriben como 21 % o 0,21."), ("Fecha", f"{comun.hoy():%d/%m/%Y}")], start=2):
        h.write(i, 0, x, f(bold=True)); h.write(i, 1, y, texto)
    _cerrar(libro, ruta)
    return ruta, a


# ---------------------------------------------------------------- registro completo

def _segura(x):
    """Un texto copiado de una web que empiece por = o + no debe ejecutarse al abrir el CSV."""
    if isinstance(x, str) and re.match(r"^[=+\-@\t\r]", x):
        return "'" + x
    return x


def _csv(cabecera: list, filas: list) -> str:
    salida = io.StringIO()
    w = csv.writer(salida, delimiter=";", lineterminator="\n")
    w.writerow(cabecera)
    for fila in filas:
        w.writerow(["" if x is None else str(round(x, 4)).replace(".", ",") if isinstance(x, float) else _segura(x) for x in fila])
    return salida.getvalue()


def _tablas(fichas: list[dict]) -> dict[str, tuple[list, list]]:
    conf = comun.config("puntuacion")
    productos, proveedores, competidores, evidencias, paises = [], [], [], [], []
    for f in fichas:
        p = puntuacion.puntuar(f)
        fin = p["finanzas"]
        productos.append([f["nombre"], f["estado"], p["mercado"], p["veredicto"]["decision"], p["puntos"], p["potencial"], p["confianza"], p["clasificacion"],
                          *[c["puntos"] for c in p["criterios"]],
                          *([fin["valores"]["precio_venta"], fin["moneda"], fin["pedido"]["coste_puesto"], fin["pedido"]["cpa_equilibrio"], fin["valores"]["cpa"], fin["pedido"]["neto"], fin["pedido"]["margen_neto"]] if fin else [None] * 7),
                          len(f["competidores"]), len(f["proveedores"]), sum(map(proveedor_verificado, f["proveedores"])), p["veredicto"]["motivos"][0], f.get("categoria", ""), f["creado"], f["actualizado"], f["slug"]])
        for x in f["proveedores"]:
            proveedores.append([f["nombre"], x["nombre"], x["plataforma"], x["url"], x.get("precio_unitario"), x.get("envio"), x.get("moneda", "EUR"), finanzas.coste_entregado(x), x.get("moq"), mercados.nombre_pais(x.get("origen")), mercados.nombre_pais(x.get("almacen")),
                                x.get("plazo_min"), x.get("plazo_max"), x.get("branding", "desconocido"), x.get("packaging", "desconocido"), x.get("valoracion"), x.get("valoraciones"), x.get("pedidos"), x.get("stock"), x.get("fabricante"), x.get("responsable_ue"),
                                "; ".join(x.get("riesgos") or []), comun.ETIQUETA_TIPO[x["tipo"]], x["fecha"]])
        for x in f["competidores"]:
            an = x.get("anuncios") or {}
            lista = lambda k: "; ".join(x[k]) if isinstance(x.get(k), list) else x.get(k)
            competidores.append([f["nombre"], x["nombre"], x["url"], "no" if x.get("otro_producto") else "sí", mercados.nombre_pais(x.get("pais")), x.get("precio"), x.get("precio_antes"), x.get("moneda", "EUR"), x.get("propuesta_valor"), an.get("activos"), an.get("dias_max"), an.get("alcance_ue"), an.get("url"),
                                 lista("angulos"), lista("creatividades"), lista("ofertas"), lista("upsells"), lista("diferenciacion"), comun.ETIQUETA_TIPO[x["tipo"]], x["fecha"]])
        nombres = {n: s["nombre"] for c in conf["criterios"].values() for n, s in c["senales"].items()} | {n: s["nombre"] for n, s in conf["auxiliares"].items()} | {"nota": "Nota"}
        for x in f["evidencias"]:
            evidencias.append([f["nombre"], nombres.get(x["senal"], x["senal"]), x["mercado"], x.get("valor"), comun.ETIQUETA_TIPO[x["tipo"]], x.get("fuente"), x["fecha"], x.get("texto") or x.get("nota")])
        for m in mercados.comparar(f):
            paises.append([f["nombre"], m["nombre"], m["puntos"], m["cobertura"], m["interes"], m["serie"]["clase"] if m["serie"] else None, m["serie"]["crecimiento_interanual"] if m["serie"] else None,
                           m["anunciantes"], m["competidores"], m["precio_mercado"], m["cpa_equilibrio"], "no" if m["sin_aduana"] else "sí"])
    productos.sort(key=lambda x: -x[4])
    return {
        "productos": (["Producto", "Estado", "Mercado", "Veredicto", "Puntos", "Potencial", "Confianza", "Clasificación", *[c["nombre"] for c in conf["criterios"].values()], "Precio de venta", "Moneda", "Coste puesto en casa (€)", "CPA de equilibrio (€)",
                       "CPA previsto (€)", "Beneficio neto por pedido (€)", "Margen neto", "Competidores", "Proveedores", "Proveedores comprobados", "Motivo principal", "Categoría", "Creado", "Actualizado", "Identificador"], productos),
        "proveedores": (["Producto", "Proveedor", "Plataforma", "Enlace", "Precio unitario", "Envío", "Moneda", "Entregado (€)", "Pedido mínimo", "Origen", "Almacén", "Plazo mínimo (días)", "Plazo máximo (días)", "Marca propia", "Packaging propio", "Valoración",
                         "Valoraciones", "Pedidos", "Existencias", "Fabricante", "Responsable en la UE", "Riesgos", "Tipo", "Consultado"], proveedores),
        "competidores": (["Producto", "Tienda", "Enlace", "Mismo producto", "País", "Precio", "Precio tachado", "Moneda", "Propuesta de valor", "Anuncios activos", "Días del anuncio más antiguo", "Alcance en la UE", "Enlace a los anuncios", "Ángulos", "Creatividades", "Ofertas", "Venta adicional",
                          "Diferenciación", "Tipo", "Consultado"], competidores),
        "evidencias": (["Producto", "Señal", "Mercado", "Valor", "Tipo", "Fuente", "Consultado", "Nota"], evidencias),
        "paises": (["Producto", "País", "Nota", "Investigado (%)", "Interés en Google", "Tendencia", "Crecimiento interanual (%)", "Anunciantes en Meta", "Competidores", "Precio de mercado", "CPA de equilibrio (€)", "Pasa aduana"], paises),
    }


def registro(fichas: list[dict]):
    """Todos los productos en un Excel con cinco hojas y en cinco CSV."""
    if not fichas:
        raise ErrorDropship("Todavía no hay productos en el registro. Empieza con /discover o /analyze.")
    carpeta = comun.dir_datos() / "exportaciones"
    tablas = _tablas(fichas)
    ruta = carpeta / "dropship-intelligence.xlsx"
    libro = _libro(ruta)
    f = _Estilos(libro)
    cab = f(bold=True, bg_color="#E7E6E6", bottom=1, text_wrap=True)
    for nombre, (cabecera, filas) in tablas.items():
        h = libro.add_worksheet({"paises": "Países"}.get(nombre, nombre.capitalize()))
        for c, x in enumerate(cabecera):
            h.write(0, c, x, cab)
            largo = max([len(x)] + [len(str(fila[c])) for fila in filas if fila[c] is not None]) if filas else len(x)
            h.set_column(c, c, min(max(10, largo + 2), 45))
        for i, fila in enumerate(filas, start=1):
            for c, x in enumerate(fila):
                if x is None:
                    continue
                if isinstance(x, (int, float)):
                    h.write_number(i, c, x, f(num_format="0.0%" if cabecera[c] == "Margen neto" else "#,##0.00" if isinstance(x, float) else "#,##0"))
                else:
                    h.write_string(i, c, str(x), f())
        h.freeze_panes(1, 1)
        h.autofilter(0, 0, max(1, len(filas)), len(cabecera) - 1)
    _cerrar(libro, ruta)
    rutas = [ruta]
    for nombre, (cabecera, filas) in tablas.items():
        destino = carpeta / f"{nombre}.csv"
        comun.escribir_texto(destino, "\ufeff" + _csv(cabecera, filas))
        rutas.append(destino)
    return rutas
