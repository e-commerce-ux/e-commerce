"""Plan de test publicitario y lectura de los resultados reales.

Los límites salen del CPA de equilibrio y de la estadística de sucesos raros, no de reglas
genéricas: con pocas ventas, el CPA que se ve en el panel engaña.
"""
from __future__ import annotations

from . import comun, estadistica as est, finanzas, mercados, puntuacion
from .comun import ErrorDropship

META = ("meta", "facebook", "instagram")


def limite_parada(ventas: int, riesgo: float) -> float:
    """Gasto, en múltiplos del CPA de equilibrio, desde el que esas ventas ya son demasiado pocas."""
    return est._busca(lambda m: est.poisson_acumulada(ventas, m) - riesgo, 0, ventas * 3 + 30)


def limite_escala(ventas: int, confianza: float) -> float:
    """Gasto máximo, en múltiplos del CPA de equilibrio, con el que esas ventas ya prueban rentabilidad."""
    return est._busca(lambda m: (1 - confianza) - (1 - est.poisson_acumulada(ventas - 1, m)), 0, ventas + 1)


def _redondea(x: float, paso: int = 5) -> int:
    return int(max(paso, round(x / paso) * paso))


def crear(ficha: dict, mercado: str | None = None) -> dict:
    mercado = mercado or ficha.get("mercado_objetivo", "ES")
    fin = finanzas.analizar(ficha, mercado)
    t = comun.config("finanzas")["test"]
    eq = fin["pedido"]["cpa_equilibrio"]
    if eq <= 0:
        raise ErrorDropship("No se puede planear un test: a ese precio no queda dinero para publicidad. Revisa precio y proveedor con /profit.")
    obj = finanzas.objetivo(fin["valores"], fin["pedido"], fin["margen_test"])
    ref = fin["cpa_referencia"]
    diario = _redondea(max(t["diario_minimo"], eq))
    tope = _redondea(eq * t["tope_en_equilibrios"], 10)
    minimo = _redondea(eq * limite_parada(0, t["riesgo_parar"]))
    cpa_plan = obj["cpa_max"] or eq
    ventas_previstas = max(1, round(tope / max(cpa_plan, fin["valores"]["cpa"])))
    unidad = fin["pedido"]["coste_puesto"]
    s, _ = puntuacion.serie_principal(ficha, mercado)
    a = puntuacion.analisis_serie(s) if s else None
    filas = []
    for n in t["ventas_tabla"]:
        escala = limite_escala(n, t["confianza_escalar"]) * eq if n >= t["ventas_minimas_escalar"] else None
        filas.append({"ventas": n, "parar": limite_parada(n, t["riesgo_parar"]) * eq, "escalar": escala})
    return {
        "mercado": mercado, "finanzas": fin, "cpa_equilibrio": eq, "cpa_objetivo": obj["cpa_max"], "roas_objetivo": obj["roas"],
        "roas_minimo": fin["roas_equilibrio"]["roas"], "diario": diario, "tope": tope, "minimo": minimo, "dias": max(4, round(tope / diario)),
        "creatividades": t["creatividades"], "angulos": t["angulos"], "tabla": filas,
        "cpc_maximo": eq * ref["conversion"]["medio"], "conversion_minima": ref["cpc"] / eq, "referencia": ref,
        "caja": tope + unidad * ventas_previstas + 2 * unidad, "ventas_previstas": ventas_previstas, "muestra": 2 * unidad,
        "temporada": a, "limites": t["embudo"], "prob_cero": est.poisson_acumulada(0, minimo / eq),
    }


def siguiente_pais(ficha: dict, actual: str) -> str | None:
    otros = [f for f in mercados.comparar(ficha) if f["pais"] != actual and f["cobertura"] >= 60]
    return otros[0]["nombre"] if otros else None


def texto(p: dict, ficha: dict) -> str:
    n, fin = ficha.get("narrativa", {}), p["finanzas"]
    m, pais = fin["moneda"], mercados.pais(p["mercado"])
    lista = lambda x: "; ".join(x) if isinstance(x, list) else x
    pendiente = "pendiente de definir con /analyze"
    a = p["temporada"]
    cuando = "sin datos de temporada: haced antes la consulta de Google Trends" if not a else (
        f"{comun.MESES[a['mes_lanzamiento'] - 1]} ({'; '.join(a['avisos'])})" if a["mes_lanzamiento"] and (a["momento_estacional"] or 1) < 0.9 else "cuando tengáis la muestra y la página listas")
    otro = siguiente_pais(ficha, p["mercado"])
    e = p["limites"]
    recargo = mercados.recargo_anuncios(p["mercado"])
    tiktok = comun.config("finanzas")["publicidad"]["tiktok"]
    lineas = [
        comun.tabla(["Decisión", "Valor"], [
            ["País del primer test", pais["nombre"]],
            ["Por qué", n.get("motivo_mercado") or pendiente],
            ["Plataforma", n.get("plataforma") or pendiente],
            ["Público", n.get("publico") or pendiente],
            ["Cuándo empezar", cuando],
            ["Precio de venta", comun.dinero(fin["valores"]["precio_venta"], m)],
            ["Presupuesto diario", f"{p['diario']} €"],
            ["Presupuesto máximo del test", f"{p['tope']} € (unos {p['dias']} días). Si no funciona, lo normal es parar hacia los {p['minimo']} €"],
            ["Dinero que conviene tener reservado", f"{comun.dinero(p['caja'])}: publicidad, dos muestras y la compra de unos {p['ventas_previstas']} pedidos antes de cobrarlos"],
            ["Creatividades", f"{p['creatividades']} vídeos, con {p['angulos']} ángulos distintos"],
            ["Ángulos", lista(n.get("angulos")) or pendiente],
            ["CPA objetivo", f"{comun.dinero(p['cpa_objetivo'])} (deja un {fin['margen_test']:.0%} neto)".replace("%", " %") if p["cpa_objetivo"] else "no hay CPA que deje ese margen"],
            ["CPA de equilibrio", comun.dinero(p["cpa_equilibrio"])],
            ["ROAS mínimo", f"{comun.numero(p['roas_minimo'])} para no perder; {comun.numero(p['roas_objetivo'])} para ganar lo previsto. Con IVA, como suele salir en el panel" if p["roas_objetivo"] else comun.numero(p["roas_minimo"])],
        ]),
        "", "**Cuándo parar y cuándo escalar.** Mirad las ventas acumuladas y el gasto total, no el CPA de un día.", "",
        comun.tabla(["Ventas conseguidas", "Parad si el gasto pasa de", "Podéis escalar si el gasto no llega a"],
                    [[f["ventas"], comun.dinero(f["parar"]) if f["parar"] < p["tope"] else f"{p['tope']} € (tope del test)", ("aún no: pocas ventas" if not f["escalar"] else comun.dinero(f["escalar"]) if f["escalar"] < p["tope"] else f"{p['tope']} € (tope del test)")] for f in p["tabla"]]),
        "", f"Parar sin ventas a los {p['minimo']} € deja solo un {p['prob_cero']:.0%} de riesgo de descartar un producto rentable.".replace("%", " %"),
        "Entre los dos límites, seguid con el mismo presupuesto. Si llegáis al tope sin poder escalar, parad y cambiad algo: anuncio, oferta o precio.",
        "", "**Qué mirar cada día**", "",
        comun.tabla(["Métrica", "Límite", "Si no se cumple"], [
            ["Coste por clic", f"menos de {comun.dinero(p['cpc_maximo'])}", "el anuncio no interesa lo suficiente: cambiad los tres primeros segundos"],
            ["Clics sobre impresiones", f"más del {comun.porcentaje(e['ctr_minimo'])}", "el ángulo no conecta: probad otro"],
            ["Añaden al carrito", f"más del {comun.porcentaje(e['carrito_minimo'])} de los clics", "la página, el precio o la confianza fallan"],
            ["Compran", f"más del {comun.porcentaje(p['conversion_minima'])} de los clics", "revisad gastos de envío, formas de pago y plazo de entrega"],
        ]),
        "", "Los límites de clics y carrito son referencias del sector (estimación). Los de coste por clic y compra salen de vuestro margen.",
        "", "**Antes de gastar**", "",
        "- Pedid dos muestras a vuestro nombre y cronometrad la entrega. Con ellas se graban los vídeos.",
        "- Haced una compra de prueba completa en la tienda y comprobad que el píxel registra la venta una sola vez.",
        "- Con este presupuesto los anuncios no saldrán de la fase de aprendizaje de Meta (unas 50 compras por semana). Es normal en un test: no los toquéis cada día.",
        *([f"- Meta factura aparte un {recargo:.0%} por los anuncios vistos en {pais['nombre']}. El comando de resultados ya lo suma.".replace("%", " %")] if recargo else []),
        f"- Si elegís TikTok, exige unos {tiktok['diario_minimo_grupo']} € al día por grupo de anuncios y {tiktok['diario_minimo_campana']} € por campaña.",
        "", f"**Cómo escalar:** subid el presupuesto un {e['subida_escala']:.0%} cada 2 o 3 días mientras el CPA de los últimos 3 días siga por debajo de {comun.dinero(p['cpa_equilibrio'])}.".replace("%", " %"),
        f"**Cuándo probar otro país:** cuando aquí hayáis podido escalar y mantenerlo dos semanas" + (f". El siguiente mejor situado es {otro}." if otro else ". Todavía no hay otro país investigado lo suficiente: usad /markets."),
        "Si el test falla por el coste de los anuncios pero el producto gusta (muchos carritos), también tiene sentido probarlo en otro país.",
    ]
    return "\n".join(lineas)


# ---------------------------------------------------------------- resultados reales

def evaluar(ficha: dict, d: dict) -> dict:
    """Decide con los resultados del test. `d`: gasto, ventas y, si los hay, ingresos, clics, impresiones, carritos."""
    mercado = d.get("mercado") or ficha.get("mercado_objetivo", "ES")
    if d["gasto"] <= 0 or d["ventas"] < 0 or int(d["ventas"]) != d["ventas"]:
        raise ErrorDropship("El gasto tiene que ser mayor que 0 y las ventas, un número entero.")
    t = comun.config("finanzas")["test"]
    ventas, plataforma = int(d["ventas"]), d.get("plataforma") or "Meta"
    recargo = mercados.recargo_anuncios(mercado) if plataforma.lower() in META else 0
    cambios = {}
    if d.get("ingresos") and ventas:
        cambios["precio_venta"] = {"valor": d["ingresos"] / ventas, "tipo": "dato", "fuente": "propio: resultados del test", "nota": "Ticket medio real del test"}
        cambios["envio_cobrado"] = {"valor": 0, "tipo": "dato", "fuente": "propio: resultados del test", "nota": "Ya incluido en el ticket medio"}
    fin = finanzas.analizar(ficha, mercado, cambios)
    eq = fin["pedido"]["cpa_equilibrio"]
    if eq <= 0:
        raise ErrorDropship("Con esos precios no queda margen para publicidad: el test no puede ser rentable.")
    gasto = float(d["gasto"]) * (1 + recargo)
    prob = est.prob_cpa_menor(gasto, ventas, eq)
    bajo, alto = est.intervalo_cpa(gasto, ventas, 0.8)
    parada, tope = limite_parada(ventas, t["riesgo_parar"]) * eq, t["tope_en_equilibrios"] * eq
    if ventas >= t["ventas_minimas_escalar"] and gasto <= limite_escala(ventas, t["confianza_escalar"]) * eq:
        decision = "ESCALAR"
        motivo = f"Con {ventas} ventas hay al menos un {t['confianza_escalar']:.0%} de seguridad de que el CPA real está por debajo del equilibrio."
    elif gasto >= parada:
        decision, motivo = "PARAR", f"Con ese gasto se esperaban más de {comun.cantidad(ventas, 'ventas')}: si el producto fuera rentable, esto pasaría menos de 1 vez de cada {round(1 / t['riesgo_parar'])}."
    elif gasto >= tope and (ventas == 0 or gasto / ventas > eq):
        decision, motivo = "PARAR", "Se ha agotado el presupuesto del test y cada venta cuesta más de lo que deja."
    else:
        decision = "SEGUIR"
        motivo = f"Todavía no hay ventas suficientes para decidir. Sin más ventas, parad al llegar a {comun.dinero(min(parada, tope) if ventas == 0 or gasto / ventas > eq else parada)}."
    e, pistas = t["embudo"], []
    clics, imp, car = d.get("clics"), d.get("impresiones"), d.get("carritos")
    if clics and imp and clics / imp < e["ctr_minimo"]:
        pistas.append(f"Solo hace clic el {comun.porcentaje(clics / imp, 2)}: el anuncio no engancha.")
    if clics and gasto / clics > eq * fin["cpa_referencia"]["conversion"]["medio"]:
        pistas.append(f"Cada clic cuesta {comun.dinero(gasto / clics)}, demasiado para vuestro margen.")
    if clics and car is not None and car / clics < e["carrito_minimo"]:
        pistas.append(f"Solo añade al carrito el {comun.porcentaje(car / clics)}: fallan la página, el precio o la confianza.")
    if car and ventas / car < e["compra_sobre_carrito_minima"]:
        pistas.append(f"Solo compra el {comun.porcentaje(ventas / car, 0)} de los que añaden al carrito: revisad envío, pago y plazo.")
    return {"fecha": comun.hoy().isoformat(), "inicio": d.get("inicio") or comun.hoy().isoformat(), "mercado": mercado, "plataforma": plataforma,
            "gasto_panel": float(d["gasto"]), "recargo": recargo, "gasto": gasto, "ventas": ventas, "ingresos": d.get("ingresos"), "clics": clics, "impresiones": imp, "carritos": car,
            "cpa": gasto / ventas if ventas else None, "cpa_bajo": bajo, "cpa_alto": alto, "cpa_equilibrio": eq, "prob_rentable": prob, "decision": decision, "motivo": motivo,
            "resultado": ventas * fin["pedido"]["contribucion"] - gasto, "pistas": pistas}


def registrar(ficha: dict, r: dict) -> None:
    """Guarda el test. «validado» solo se alcanza por aquí, con ventas propias."""
    clave = lambda x: (x.get("inicio"), x.get("mercado"), x.get("plataforma"))
    ficha["tests"] = [t for t in ficha.get("tests", []) if clave(t) != clave(r)] + [r]
    ficha["estado"] = {"ESCALAR": "validado", "SEGUIR": "en_test", "PARAR": "investigado"}[r["decision"]]


def texto_resultado(r: dict) -> str:
    cpa = "sin ventas" if r["cpa"] is None else comun.dinero(r["cpa"])
    rango = f"más de {comun.dinero(r['cpa_bajo'])}" if r["cpa_alto"] is None else f"entre {comun.dinero(r['cpa_bajo'])} y {comun.dinero(r['cpa_alto'])}"
    aparte = f" (el panel muestra {comun.dinero(r['gasto_panel'])}; Meta factura aparte un {r['recargo'] * 100:.0f} %)" if r.get("recargo") else ""
    lineas = [f"**{r['decision']}**. {r['motivo']}".replace("%", " %"), "",
              comun.tabla(["Resultado del test", ""], [
                  ["Gasto y ventas", f"{comun.dinero(r['gasto'])} y {comun.cantidad(r['ventas'], 'ventas')}{aparte}"], ["CPA observado", cpa], ["CPA real probable (8 de cada 10 veces)", rango],
                  ["CPA de equilibrio", comun.dinero(r["cpa_equilibrio"])], ["Probabilidad de que sea rentable", f"{100 * r['prob_rentable']:.0f} %"],
                  ["Ganancia o pérdida del test, sin gastos fijos", comun.dinero(r["resultado"])]])]
    if r["pistas"]:
        lineas += ["", "Qué se puede mejorar:" if r["decision"] == "ESCALAR" else "Dónde parece fallar:"] + [f"- {x}" for x in r["pistas"]]
    if r["decision"] == "ESCALAR":
        lineas += ["", "Ojo: aún pueden llegar devoluciones durante 14 días. Escalad poco a poco."]
    return "\n".join(lineas)
