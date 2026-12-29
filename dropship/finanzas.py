"""Calculadora de rentabilidad por pedido y por mes.

Las fórmulas de FORMULAS son la única definición del cálculo: Python las evalúa y el Excel las
recibe tal cual. Por eso solo usan nombres, números y + - * / ( ).
Los porcentajes van en fracción (0.21 = 21 %) y los importes en euros, salvo el precio de venta y
el envío cobrado, que van en la moneda del país.
"""
from __future__ import annotations

import ast
import operator
from statistics import median

from . import comun
from .comun import ErrorDropship

# clave: (nombre visible, clase)   clase: local, eur, pct, num, si_no
CAMPOS = {
    "precio_venta": ("Precio de venta del pedido", "local"),
    "envio_cobrado": ("Envío que paga el cliente", "local"),
    "cambio": ("Moneda local por 1 €", "num"),
    "iva": ("IVA o impuesto al consumo", "pct"),
    "precio_incluye_iva": ("El precio mostrado incluye el impuesto (1 = sí, 0 = no)", "si_no"),
    "unidades": ("Unidades por pedido", "num"),
    "coste_producto": ("Precio de compra por unidad", "eur"),
    "iva_compra": ("IVA de compra que no recuperáis, por unidad", "eur"),
    "transporte": ("Transporte hasta el cliente, por pedido", "eur"),
    "arancel_pct": ("Arancel sobre el valor de compra", "pct"),
    "arancel_fijo": ("Arancel y gestión fijos, por pedido", "eur"),
    "packaging": ("Packaging, por pedido", "eur"),
    "fulfillment": ("Preparación del pedido (fulfillment)", "eur"),
    "pasarela_pct": ("Comisión de la pasarela de pago", "pct"),
    "pasarela_fija": ("Comisión fija de la pasarela, por pedido", "eur"),
    "devoluciones_pct": ("Pedidos que se devuelven", "pct"),
    "coste_devolucion": ("Transporte de cada devolución a vuestro cargo", "eur"),
    "recuperacion_pct": ("Valor del producto que se recupera al devolverlo", "pct"),
    "rechazos_pct": ("Pedidos contra reembolso que se rechazan", "pct"),
    "coste_rechazo": ("Coste de cada pedido rechazado", "eur"),
    "incidencias_pct": ("Pedidos perdidos o rotos que hay que reenviar", "pct"),
    "otros_pedido": ("Otros costes por pedido", "eur"),
    "fijos_mes": ("Gastos fijos al mes (Shopify, apps, herramientas)", "eur"),
    "ventas_mes": ("Ventas al mes entre las que se reparten los gastos fijos", "num"),
    "cpa": ("Coste publicitario por venta (CPA) previsto", "eur"),
}

# (clave, nombre visible, fórmula, clase)
FORMULAS = [
    ("cobrado", "Precio más envío, en euros", "(precio_venta+envio_cobrado)/cambio", "eur"),
    ("cobrado_total", "Lo que paga el cliente, con impuesto", "cobrado*(1+iva*(1-precio_incluye_iva))", "eur"),
    ("ingreso", "Ingreso real, sin impuesto", "cobrado/(1+iva*precio_incluye_iva)", "eur"),
    ("impuesto", "Impuesto que no es vuestro", "cobrado_total-ingreso", "eur"),
    ("producto", "Compra del producto", "unidades*(coste_producto+iva_compra)", "eur"),
    ("aranceles", "Aranceles y gestión de importación", "unidades*coste_producto*arancel_pct+arancel_fijo", "eur"),
    ("logistica", "Transporte, packaging y preparación", "transporte+packaging+fulfillment", "eur"),
    ("coste_puesto", "Coste del pedido puesto en casa del cliente", "producto+aranceles+logistica", "eur"),
    ("bruto", "Beneficio bruto", "ingreso-coste_puesto", "eur"),
    ("margen_bruto", "Margen bruto sobre el ingreso", "bruto/ingreso", "pct"),
    ("pasarela", "Comisión de la pasarela", "cobrado_total*pasarela_pct+pasarela_fija", "eur"),
    ("devoluciones", "Coste medio de las devoluciones", "devoluciones_pct*(ingreso+coste_devolucion-recuperacion_pct*producto)", "eur"),
    ("rechazos", "Coste medio de los rechazos contra reembolso", "rechazos_pct*(ingreso+coste_rechazo-recuperacion_pct*producto)", "eur"),
    ("incidencias", "Coste medio de las incidencias", "incidencias_pct*coste_puesto", "eur"),
    ("contribucion", "Margen antes de publicidad y gastos fijos", "bruto-pasarela-devoluciones-rechazos-incidencias-otros_pedido", "eur"),
    ("contribucion_pct", "Ese margen sobre el ingreso", "contribucion/ingreso", "pct"),
    ("fijo_pedido", "Gastos fijos que tocan a cada pedido", "fijos_mes/ventas_mes", "eur"),
    ("cpa_equilibrio", "CPA máximo de equilibrio", "contribucion-fijo_pedido", "eur"),
    ("neto", "Beneficio neto estimado por pedido", "cpa_equilibrio-cpa", "eur"),
    ("margen_neto", "Margen neto sobre el ingreso", "neto/ingreso", "pct"),
    # Lo que cambia y lo que no cambia al mover el precio: sirve para probar otros precios.
    ("factor_precio", "Parte de cada euro cobrado que queda para costes", "(1-devoluciones_pct-rechazos_pct)/(1+iva*precio_incluye_iva)-(1+iva*(1-precio_incluye_iva))*pasarela_pct", "num"),
    ("costes_sin_precio", "Costes por pedido que no dependen del precio", "coste_puesto*(1+incidencias_pct)+pasarela_fija+otros_pedido+fijo_pedido+devoluciones_pct*(coste_devolucion-recuperacion_pct*producto)+rechazos_pct*(coste_rechazo-recuperacion_pct*producto)", "eur"),
]
IMPRESCINDIBLES = ("precio_venta", "coste_producto", "transporte")
MONEDAS = {"ES": "EUR", "FR": "EUR", "DE": "EUR", "IT": "EUR", "NL": "EUR", "PT": "EUR", "GB": "GBP", "US": "USD", "CA": "CAD", "AU": "AUD"}

_OPERACIONES = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def evalua(formula: str, valores: dict) -> float:
    """Evalúa una fórmula aritmética sin ejecutar código."""
    def paso(n):
        if isinstance(n, ast.BinOp):
            return _OPERACIONES[type(n.op)](paso(n.left), paso(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -paso(n.operand)
        if isinstance(n, ast.Name):
            return float(valores[n.id])
        if isinstance(n, ast.Constant):
            return float(n.value)
        raise ValueError(f"Fórmula no permitida: {formula}")
    return paso(ast.parse(formula, mode="eval").body)


def calcular(v: dict) -> dict:
    """Todas las magnitudes de un pedido medio, a partir de los valores de CAMPOS."""
    if v["ventas_mes"] <= 0 or v["cambio"] <= 0 or v["precio_venta"] <= 0:
        raise ErrorDropship("El precio, el cambio de moneda y las ventas al mes tienen que ser mayores que 0.")
    todo = dict(v)
    for clave, _, formula, _ in FORMULAS:
        todo[clave] = evalua(formula, todo)
    return {clave: todo[clave] for clave, *_ in FORMULAS}


def objetivo(v: dict, r: dict, margen: float) -> dict:
    """CPA máximo y ROAS necesario para quedarse con ese margen neto."""
    cpa = r["cpa_equilibrio"] - margen * r["ingreso"]
    posible = cpa > 0
    return {"margen": margen, "cpa_max": cpa if posible else None,
            "roas": r["cobrado_total"] / cpa if posible else None,
            "roas_sin_iva": r["ingreso"] / cpa if posible else None}


def mensual(v: dict, r: dict, ventas: float, cpa: float) -> dict:
    beneficio = ventas * (r["contribucion"] - cpa) - v["fijos_mes"]
    return {"ventas": ventas, "cpa": cpa, "facturacion": ventas * r["cobrado_total"], "ingreso": ventas * r["ingreso"],
            "publicidad": ventas * cpa, "beneficio": beneficio, "margen": beneficio / (ventas * r["ingreso"])}


def neto_con(v: dict, r: dict, precio: float, cpa: float) -> float:
    """Beneficio neto por pedido con otro precio y otro CPA."""
    return (precio + v["envio_cobrado"]) / v["cambio"] * r["factor_precio"] - r["costes_sin_precio"] - cpa


def precio_minimo(v: dict, r: dict, cpa: float, margen: float) -> float | None:
    """Precio de venta desde el que salen las cuentas con ese CPA y ese margen neto."""
    queda = r["factor_precio"] - margen / (1 + v["iva"] * v["precio_incluye_iva"])
    if queda <= 0:
        return None
    return (cpa + r["costes_sin_precio"]) / queda * v["cambio"] - v["envio_cobrado"]


# ---------------------------------------------------------------- de dónde sale cada supuesto

def _sup(valor, tipo, fuente="", nota="") -> dict:
    return {"valor": valor, "tipo": tipo, "fuente": fuente, "nota": nota}


def _en_euros(importe: float, moneda: str) -> float:
    if moneda in (None, "", "EUR"):
        return importe
    from .mercados import cambio
    return importe / cambio(moneda)["valor"]


def sirve_a(p: dict, mercado: str) -> bool:
    """Falso solo si consta que no envía a ese país."""
    destinos = p.get("envia_a")
    return not destinos or mercado in destinos or "GLOBAL" in destinos


def destino_comprobado(p: dict, mercado: str, ficha: dict) -> bool:
    """El precio y el envío se vieron para ese país. Sin «envia_a», solo vale el mercado objetivo."""
    destinos = p.get("envia_a")
    return mercado in destinos if destinos else mercado == ficha.get("mercado_objetivo", mercado)


def coste_entregado(p: dict) -> float | None:
    """Lo que cuesta una unidad entregada, en euros. None si falta el precio o el envío."""
    if p.get("precio_unitario") is None or p.get("envio") is None:
        return None
    return _en_euros(p["precio_unitario"] + p["envio"], p.get("moneda"))


def ordenar_proveedores(ficha: dict, mercado: str) -> list[dict]:
    """Primero los verificados que sirven a ese país y tienen existencias; luego, coste, plazo y fiabilidad."""
    from .ficha import con_existencias, proveedor_verificado
    lista = [p for p in ficha.get("proveedores", []) if sirve_a(p, mercado) and not p.get("descartado")]
    costes = [c for c in map(coste_entregado, lista) if c]
    minimo = min(costes) if costes else 1

    def nota(p):
        c = coste_entregado(p)
        coste = minimo / c if c else 0
        plazo = comun.interpola([[3, 1], [7, 0.8], [12, 0.4], [25, 0]], p["plazo_max"]) if p.get("plazo_max") is not None else 0.2
        fiable = comun.interpola([[4, 0], [4.8, 1]], p["valoracion"]) if p.get("valoracion") else 0.3
        return 0.4 * coste + 0.3 * plazo + 0.3 * fiable
    return sorted(lista, key=lambda p: (not proveedor_verificado(p), not destino_comprobado(p, mercado, ficha), not con_existencias(p), p.get("moq", 1) not in (None, 0, 1), -nota(p)))


def supuestos(ficha: dict | None, mercado: str, cambios: dict | None = None) -> dict:
    """Reúne los supuestos por capas: configuración, país, proveedor, ficha y cambios puntuales."""
    from . import mercados
    from .ficha import comparables, evidencia, proveedor_verificado
    conf, pais = comun.config("finanzas"), mercados.pais(mercado)
    s = {k: dict(x) for k, x in conf["general"].items()}
    s["iva"] = dict(pais["iva"])
    s["precio_incluye_iva"] = dict(pais["precio_incluye_iva"])
    s["cambio"] = mercados.cambio(MONEDAS[mercado])
    s.update({k: dict(x) for k, x in pais.get("finanzas", {}).items()})

    provs = ordenar_proveedores(ficha, mercado) if ficha else []
    elegido = next((p for p in provs if p.get("precio_unitario")), None)
    if elegido:
        tipo = "dato" if proveedor_verificado(elegido) else "estimacion"
        nombre = f"{elegido['nombre']} ({elegido['plataforma']})"
        if not destino_comprobado(elegido, mercado, ficha):
            tipo, nombre = "hipotesis", nombre + f": falta comprobar el envío a {pais['nombre']}"
        visto = {"fecha": elegido["fecha"]}  # la antigüedad del precio cuenta en la confianza
        s["coste_producto"] = _sup(round(_en_euros(elegido["precio_unitario"], elegido.get("moneda")), 4), tipo, elegido["url"], nombre) | visto
        if elegido.get("envio") is not None:
            s["transporte"] = _sup(round(_en_euros(elegido["envio"], elegido.get("moneda")), 4), tipo, elegido["url"], nombre) | visto
        s.update(mercados.importacion(mercado, elegido))
    for k, x in ((ficha or {}).get("finanzas", {}).get(mercado, {}).get("supuestos") or {}).items():
        s[k] = dict(x)
    if "precio_venta" not in s and ficha:
        precios = [c["precio"] for c in comparables(ficha)
                   if c.get("precio") and c.get("moneda", "EUR") == MONEDAS[mercado] and c.get("pais", mercado) == mercado]
        general, propio = evidencia(ficha, "precio_mercado", mercado)
        if general and propio and general["mercado"] == mercado and len(precios) < 3:  # con una o dos tiendas no hay precio central
            s["precio_venta"] = _sup(general["valor"], "estimacion", general.get("fuente", ""), "Precio central del mercado")
        elif precios:
            s["precio_venta"] = _sup(round(median(precios), 2), "estimacion", "", f"Precio central de {comun.cantidad(len(precios), 'competidores')} de la ficha")
        elif mercado != ficha.get("mercado_objetivo", mercado):
            base = ficha["mercado_objetivo"]
            origen = supuestos(ficha, base).get("precio_venta")
            if origen:
                local = origen["valor"] / mercados.cambio(MONEDAS[base])["valor"] * s["cambio"]["valor"]
                s["precio_venta"] = _sup(round(local, 2), "hipotesis", "", f"El mismo precio que en {mercados.pais(base)['nombre']}, al cambio")
    for k, x in (cambios or {}).items():
        if k not in CAMPOS:
            raise ErrorDropship(f"Supuesto desconocido «{k}». Los válidos son: {', '.join(CAMPOS)}.")
        s[k] = x if isinstance(x, dict) else _sup(x, "hipotesis", "", "Valor puesto a mano")
    if "cpa" not in s and "precio_venta" in s and s["cambio"]["valor"]:
        paga = (s["precio_venta"]["valor"] + s["envio_cobrado"]["valor"]) / s["cambio"]["valor"] * (1 + s["iva"]["valor"] * (1 - s["precio_incluye_iva"]["valor"]))
        ref = mercados.cpa_referencia(mercado, paga)
        s["cpa"] = _sup(ref["medio"], "estimacion", ref["fuente"], ref["nota"])
    for k, x in s.items():
        if CAMPOS[k][1] == "pct" and not 0 <= x["valor"] <= 1:
            raise ErrorDropship(f"«{CAMPOS[k][0]}» va en fracción: escribe 0.21 para un 21 % (pone {x['valor']}).")
        if CAMPOS[k][1] in ("eur", "local", "num") and x["valor"] < 0:
            raise ErrorDropship(f"«{CAMPOS[k][0]}» no puede ser negativo.")
    return s


def analizar(ficha: dict | None, mercado: str, cambios: dict | None = None) -> dict:
    """Análisis completo de un país: supuestos, pedido, objetivos, meses y precio mínimo."""
    from . import mercados
    conf = comun.config("finanzas")
    s = supuestos(ficha, mercado, cambios)
    faltan = [k for k in IMPRESCINDIBLES if k not in s]
    if faltan:
        raise ErrorDropship("Para calcular faltan: " + "; ".join(f"{CAMPOS[k][0].lower()} ({k})" for k in faltan)
                            + ". Anota un proveedor con precio y envío, o ponlo a mano: --poner " + " ".join(f"{k}=…" for k in faltan))
    v = {k: float(s[k]["valor"]) for k in CAMPOS}
    r = calcular(v)
    ref = mercados.cpa_referencia(mercado, r["cobrado_total"])
    propio = s["cpa"]["tipo"] == "dato"
    escenarios = [("Vuestro CPA medido", v["cpa"])] if propio else [
        ("Convertís como una tienda ya rodada", ref["bajo"]), ("CPA previsto", v["cpa"]), ("Convertís mal", ref["alto"])]
    margen_test = conf["margen_objetivo_test"]
    obj_test = objetivo(v, r, margen_test)["cpa_max"]
    if obj_test:
        escenarios.append((f"CPA que deja un {margen_test * 100:.0f} % neto", obj_test))
    tipos = [s[k]["tipo"] for k in ("coste_producto", "transporte")]
    cpa_bueno = v["cpa"] if propio else min(ref["bajo"], v["cpa"])
    return {
        "mercado": mercado, "moneda": MONEDAS[mercado], "fecha": comun.hoy().isoformat(), "supuestos": s, "valores": v, "pedido": r,
        "roas_equilibrio": objetivo(v, r, 0),
        "objetivos": [objetivo(v, r, m) for m in conf["margenes_objetivo"]],
        "mensual": [{"escenario": n, **mensual(v, r, q, c)} for n, c in escenarios for q in conf["ventas_mensuales"]],
        "cpa_referencia": ref, "margen_test": margen_test,
        "cpa_bueno": cpa_bueno, "precio_minimo_bueno": precio_minimo(v, r, cpa_bueno, margen_test),
        "precio_minimo": precio_minimo(v, r, v["cpa"], margen_test), "precio_equilibrio": precio_minimo(v, r, v["cpa"], 0),
        "tipo_costes": max(tipos, key=comun.TIPOS.index),
    }


def precios_necesarios(ficha: dict | None, mercado: str, cambios: dict | None = None) -> list[dict]:
    """A cuánto hay que vender para no perder y para ganar el margen objetivo, con publicidad barata y con la prevista.

    El CPA de referencia sube con el precio, así que se repite el cálculo hasta que los dos encajan.
    """
    salida = []
    for margen in (0, comun.config("finanzas")["margen_objetivo_test"]):
        for clave in ("cpa_bueno", "cpa"):
            precio = 40.0
            for _ in range(60):
                a = analizar(ficha, mercado, {**(cambios or {}), "precio_venta": precio})
                cpa = a["cpa_bueno"] if clave == "cpa_bueno" else a["valores"]["cpa"]
                nuevo = precio_minimo(a["valores"], a["pedido"], cpa, margen)
                if nuevo is None or abs(nuevo - precio) < 0.005:
                    break
                precio = max(nuevo, 0.01)
            salida.append({"margen": margen, "publicidad": clave, "cpa": cpa, "precio": nuevo and round(nuevo, 2), "moneda": a["moneda"]})
    return salida


# ---------------------------------------------------------------- presentación

def _celda(valor, clase: str, moneda: str) -> str:
    if clase == "pct":
        return comun.porcentaje(valor)
    if clase == "local":
        return comun.dinero(valor, moneda)
    if clase == "eur":
        return comun.dinero(valor)
    if clase == "si_no":
        return "sí" if valor else "no"
    return comun.numero(valor, 0 if float(valor).is_integer() else 4)


def tabla_precios(casos: dict[str, list[dict]]) -> str:
    """Una fila por caso (con aduana, sin aduana) y por objetivo."""
    filas = {}
    for caso, necesarios in casos.items():
        for x in necesarios:
            filas.setdefault((caso, "No perder dinero" if not x["margen"] else f"Ganar un {comun.porcentaje(x['margen'], 0)} neto"), []).append(
                f"**{comun.dinero(x['precio'], x['moneda'])}** (CPA {comun.dinero(x['cpa'])})" if x["precio"] else "imposible")
    return comun.tabla(["¿Pasa aduana?", "Para…", "Con publicidad barata", "Con la publicidad prevista"], [[*k, *v] for k, v in filas.items()])


def tabla_supuestos(a: dict) -> str:
    filas = []
    for k, (nombre, clase) in CAMPOS.items():
        x = a["supuestos"][k]
        origen = f"[{x.get('nota') or 'fuente'}]({x['fuente']})" if str(x.get("fuente", "")).startswith("http") else (x.get("nota") or x.get("fuente"))
        filas.append([nombre, _celda(x["valor"], clase, a["moneda"]), comun.ETIQUETA_TIPO[x["tipo"]], origen])
    return comun.tabla(["Supuesto", "Valor", "Tipo", "De dónde sale"], filas)


def tabla_pedido(a: dict) -> str:
    r = a["pedido"]
    orden = ["cobrado_total", "impuesto", "ingreso", "producto", "aranceles", "logistica", "bruto", "pasarela", "devoluciones", "rechazos",
             "incidencias", "contribucion", "fijo_pedido", "cpa_equilibrio"]
    nombres = {k: n for k, n, *_ in FORMULAS}
    restan = {"impuesto", "producto", "aranceles", "logistica", "pasarela", "devoluciones", "rechazos", "incidencias", "fijo_pedido"}
    fuertes = {"ingreso", "bruto", "cpa_equilibrio"}
    filas = []
    for k in orden:
        if k in ("rechazos", "aranceles") and r[k] == 0:
            continue
        texto = ("− " if k in restan else "") + comun.dinero(r[k])
        filas.append([f"**{nombres[k]}**" if k in fuertes else nombres[k], f"**{texto}**" if k in fuertes else texto])
    if a["valores"]["otros_pedido"]:
        filas.insert(-3, [CAMPOS["otros_pedido"][0], "− " + comun.dinero(a["valores"]["otros_pedido"])])
    filas += [[f"CPA previsto ({comun.ETIQUETA_TIPO[a['supuestos']['cpa']['tipo']].lower()})", "− " + comun.dinero(a["valores"]["cpa"])],
              ["**Beneficio neto estimado por pedido**", f"**{comun.dinero(r['neto'])}** ({comun.porcentaje(r['margen_neto'])} del ingreso)"]]
    return comun.tabla(["Por pedido", "Importe"], filas)


def tabla_objetivos(a: dict) -> str:
    filas = []
    for o in a["objetivos"]:
        nombre = "Equilibrio (0 %)" if o["margen"] == 0 else f"{o['margen']:.0%} neto".replace("%", " %")
        filas.append([nombre, *(["imposible"] * 3 if o["cpa_max"] is None else
                                [comun.dinero(o["cpa_max"]), comun.numero(o["roas"]), comun.numero(o["roas_sin_iva"])])])
    return comun.tabla(["Margen que queréis", "CPA máximo", "ROAS necesario (con IVA)", "ROAS real (sin IVA)"], filas)


def tabla_mensual(a: dict) -> str:
    return comun.tabla(["Escenario", "CPA", "Ventas al mes", "Facturación con IVA", "Publicidad", "Beneficio neto"],
                       [[m["escenario"], comun.dinero(m["cpa"]), comun.numero(m["ventas"], 0), comun.dinero(m["facturacion"]),
                         comun.dinero(m["publicidad"]), f"**{comun.dinero(m['beneficio'])}**"] for m in a["mensual"]])


def conclusion(a: dict) -> str:
    """Una o dos frases que dicen si las cuentas salen."""
    r, v, ref = a["pedido"], a["valores"], a["cpa_referencia"]
    m = a["moneda"]
    if r["contribucion"] <= 0:
        return f"No hay negocio a {comun.dinero(v['precio_venta'], m)}: se pierde dinero en cada pedido incluso con publicidad gratis."
    if r["cpa_equilibrio"] <= 0:
        return "El producto deja margen, pero no cubre los gastos fijos con ese volumen de ventas."
    base = f"Podéis pagar hasta {comun.dinero(r['cpa_equilibrio'])} de publicidad por venta sin perder dinero. "
    minimo = f" Para ganar un {a['margen_test']:.0%} neto con ese CPA haría falta vender a {comun.dinero(a['precio_minimo'], m)}.".replace("%", " %") if a["precio_minimo"] else ""
    if r["neto"] < 0:
        return base + f"El CPA previsto es {comun.dinero(v['cpa'])}, así que perderíais {comun.dinero(-r['neto'])} por pedido.{minimo}"
    if r["margen_neto"] < a["margen_test"]:
        return base + f"Con el CPA previsto ({comun.dinero(v['cpa'])}) quedan {comun.dinero(r['neto'])}: es un margen estrecho.{minimo}"
    aviso = f" Aun así, si la página convierte mal el CPA rondaría los {comun.dinero(ref['alto'])} y perderíais dinero." if ref["alto"] > r["cpa_equilibrio"] else ""
    return base + f"Con el CPA previsto ({comun.dinero(v['cpa'])}) quedan {comun.dinero(r['neto'])} por pedido.{aviso}"
