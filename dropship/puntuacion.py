"""Product Opportunity Score (0-100), confianza de la investigación y veredicto.

Reglas que protegen de una nota engañosa:
- Sin dato no hay puntos: lo que falta suma 0, no una media optimista.
- Una estimación vale menos que un dato, y una hipótesis menos que una estimación.
- La confianza se calcula aparte y, si no llega al mínimo, el veredicto no puede ser TESTEAR.
"""
from __future__ import annotations

from urllib.parse import urlparse

from . import comun, finanzas, mercados, tendencias
from .comun import ErrorDropship
from .ficha import comparables, con_existencias, evidencia, proveedor_verificado


def _dominio(x) -> str:
    return urlparse(str(x)).netloc.lower().removeprefix("www.") or str(x)[:30]


def _medida(valor, tipo, fuente, fecha, nota="", propio=True) -> dict:
    return {"valor": valor, "tipo": tipo, "fuente": fuente, "fecha": str(fecha)[:10], "nota": nota, "propio": propio}


def serie_principal(ficha: dict, mercado: str) -> tuple[dict | None, bool]:
    """La serie más larga y reciente del país; si no hay, la de otro país."""
    lista = ficha.get("series", [])
    for propia, grupo in ((True, [s for s in lista if s["mercado"] == mercado]), (False, lista)):
        if grupo:
            return max(grupo, key=lambda s: (len(s["valores"]) * s["paso_dias"], s["fecha"])), propia
    return None, True


def analisis_serie(s: dict) -> dict:
    return tendencias.analizar(s["valores"], s["inicio"], s["paso_dias"], s.get("ultimo_parcial"))


def tipo_serie(s: dict) -> str:
    """Si el término abarca más que el producto («lámpara» para una lámpara con pinza), sus búsquedas son solo una estimación."""
    return "estimacion" if s.get("amplio") else "dato"


def medir(ficha: dict, mercado: str) -> tuple[dict, dict | None]:
    """Valor de cada señal disponible, y el análisis financiero si se puede hacer."""
    conf = comun.config("puntuacion")
    m: dict[str, dict] = {}
    for c in conf["criterios"].values():
        for nombre, s in c["senales"].items():
            if s["origen"] == "evidencia":
                e, propio = evidencia(ficha, nombre, mercado)
                if e:
                    m[nombre] = _medida(e["valor"], e["tipo"], e.get("fuente"), e["fecha"], e.get("nota", ""), propio)

    s, propia = serie_principal(ficha, mercado)
    if s:
        a, tipo = analisis_serie(s), tipo_serie(s)
        m["constancia_busqueda"] = _medida(a["constancia"], tipo, s["fuente"], s["fecha"], s.get("termino", ""), propia)
        moda = a["clase"] == "pico pasajero"
        for k in ("crecimiento_interanual", "crecimiento_largo_plazo", "momento_estacional"):
            valor = -30 if moda and k != "momento_estacional" else a[k]
            if valor is not None:
                m[k] = _medida(valor, tipo if a["fiable"] or moda else "hipotesis", s["fuente"], s["fecha"], "Moda pasajera" if moda else "", propia)
    miradas = {x: mercados.demanda(ficha, x) for x in comun.MERCADOS}
    if any(nota is not None for nota, _ in miradas.values()):
        ultima = max([x["fecha"] for x in ficha.get("series", [])] + [e["fecha"] for e in ficha.get("evidencias", []) if e["senal"] in ("interes_pais", "anunciantes_activos")])
        con = {x: tipo for x, (nota, tipo) in miradas.items() if mercados.hay_demanda(nota)}
        m["mercados_con_demanda"] = _medida(len(con), max(["dato", *con.values()], key=comun.TIPOS.index), "ficha", ultima, ", ".join(con))

    vendidos = [p for p in ficha.get("proveedores", []) if p.get("pedidos") is not None and p.get("tipo") == "dato"]
    if vendidos:
        p = max(vendidos, key=lambda x: x["pedidos"])
        m["ventas_marketplace"] = _medida(p["pedidos"], "dato", p["url"], p["fecha"], p["plataforma"])
    alcances = []
    for c in comparables(ficha):
        a = c.get("anuncios") or {}
        dias = a.get("dias_alcance") or a.get("dias_max")
        if a.get("alcance_ue") and dias:
            alcances.append((a["alcance_ue"] / dias, a.get("url") or c["url"], c["fecha"], c["nombre"]))
    if alcances:
        x = max(alcances)
        m["alcance_diario_anuncios"] = _medida(round(x[0]), "dato", x[1], x[2], x[3])

    verificados = [p for p in ficha.get("proveedores", []) if proveedor_verificado(p) and con_existencias(p) and not p.get("descartado") and finanzas.destino_comprobado(p, mercado, ficha)]
    if ficha.get("proveedores"):
        fecha = max(p["fecha"] for p in ficha["proveedores"])
        vendedores = {(p["plataforma"].lower(), p["nombre"].split("(")[0].strip().lower()) for p in verificados}  # dos artículos del mismo vendedor son un proveedor
        m["proveedores_verificados"] = _medida(len(vendedores), "dato", "ficha", fecha)
    for nombre, campo, elige in (("plazo_entrega", "plazo_max", min), ("valoracion_proveedor", "valoracion", max), ("pedidos_proveedor", "pedidos", max)):
        con = [p for p in verificados if p.get(campo) is not None]
        if con:
            p = elige(con, key=lambda x: x[campo])
            m[nombre] = _medida(p[campo], "dato", p["url"], p["fecha"], p["nombre"])
    marcas = [[p.get("branding", "desconocido"), p.get("packaging", "desconocido")] for p in ficha.get("proveedores", [])]
    sabidas = [x for x in marcas if set(x) != {"desconocido"}]
    if sabidas:
        m["personalizacion"] = _medida(max({0: 0, 1: 0.7, 2: 1}[x.count("si")] for x in sabidas), "dato", "ficha", max(p["fecha"] for p in ficha["proveedores"]))

    fin = None
    try:
        fin = finanzas.analizar(ficha, mercado)
    except ErrorDropship:
        pass
    if fin:
        r, tipo = fin["pedido"], fin["tipo_costes"]
        fecha = min(str(fin["supuestos"][k].get("fecha") or fin["fecha"]) for k in ("coste_producto", "transporte"))
        m["contribucion_pct"] = _medida(round(100 * r["contribucion_pct"], 1), tipo, "calculadora", fecha)
        m["cpa_equilibrio"] = _medida(round(r["cpa_equilibrio"], 2), tipo, "calculadora", fecha)
        ref = fin["valores"]["cpa"]
        if ref > 0:
            peor = max(tipo, fin["supuestos"]["cpa"]["tipo"], key=comun.TIPOS.index)
            m["holgura_cpa"] = _medida(round(r["cpa_equilibrio"] / ref, 2), peor, "calculadora", fecha)
        e, propio = evidencia(ficha, "precio_mercado", mercado)
        if e and propio:
            nuestro = fin["valores"]["precio_venta"] + fin["valores"]["envio_cobrado"]
            m["precio_vs_mercado"] = _medida(round(e["valor"] / nuestro, 2), e["tipo"], e.get("fuente"), e["fecha"])
    return m, fin


def puntuar(ficha: dict, mercado: str | None = None) -> dict:
    conf = comun.config("puntuacion")
    mercado = mercado or ficha.get("mercado_objetivo", "ES")
    medidas, fin = medir(ficha, mercado)
    criterios, faltan = [], []
    puntos = potencial = confianza = 0.0
    for clave, c in conf["criterios"].items():
        logrado = posible = seguro = 0.0
        detalle, fuentes = [], set()
        for nombre, s in c["senales"].items():
            peso, x = s["peso"], medidas.get(nombre)
            if x is None:
                posible += peso
                faltan.append({"senal": nombre, "nombre": s["nombre"], "puntos": c["puntos"] * peso, "comando": s.get("comando", c["comando"])})
                detalle.append({"senal": nombre, "nombre": s["nombre"], "valor": None, "unidad": s["unidad"], "nota": None})
                continue
            nota = float(x["valor"]) if "rubrica" in s else comun.interpola(s["escala"], x["valor"])
            factor = conf["factor_tipo"][x["tipo"]] * (1 if x["propio"] else conf["factor_otro_mercado"])
            logrado += peso * nota * factor
            posible += peso * nota
            seguro += peso * factor * comun.interpola(conf["frescura_dias"], max(0, comun.dias_desde(x["fecha"])))
            fuentes.add(_dominio(x["fuente"]))
            detalle.append({**x, "explicacion": x["nota"], "senal": nombre, "nombre": s["nombre"], "unidad": s["unidad"], "nota": round(nota, 2), "resta": c["puntos"] * peso * (1 - nota * factor)})
        tope = c.get("tope_con_una_fuente")
        limitado = bool(tope and len(fuentes) == 1 and logrado > tope)
        if limitado:
            logrado = tope
        criterios.append({"clave": clave, "nombre": c["nombre"], "maximo": c["puntos"], "puntos": round(c["puntos"] * logrado, 1),
                          "potencial": round(c["puntos"] * max(posible, logrado), 1), "confianza": round(100 * seguro), "limitado": limitado, "senales": detalle})
        puntos += c["puntos"] * logrado
        potencial += c["puntos"] * max(posible, logrado)
        confianza += c["puntos"] * seguro
    total = {"mercado": mercado, "fecha": comun.hoy().isoformat(), "puntos": round(puntos, 1), "potencial": round(potencial, 1),
             "confianza": round(confianza), "criterios": criterios, "faltan": sorted(faltan, key=lambda x: -x["puntos"])}
    suficiente = total["confianza"] >= conf["veredicto"]["confianza_minima"]
    total["clasificacion"] = next(n for corte, n in conf["clasificacion"] if round(total["puntos"]) >= corte) if suficiente else "Sin datos suficientes para clasificarlo"
    total["veredicto"] = veredicto(ficha, total, fin, medidas)
    total["finanzas"] = fin
    return total


def veredicto(ficha: dict, p: dict, fin: dict | None, medidas: dict) -> dict:
    """TESTEAR / INVESTIGAR MÁS / DESCARTAR, con los motivos."""
    u = comun.config("puntuacion")["veredicto"]
    cumplimiento = ficha.get("cumplimiento", [])
    descarte, frenos = [], []
    seguro = p["confianza"] >= u["confianza_minima"]
    puntos, potencial = round(p["puntos"]), round(p["potencial"])  # se decide con la misma cifra que se enseña

    if ficha.get("descarte"):
        descarte.append(ficha["descarte"]["motivo"])
    if fin and fin["pedido"]["contribucion"] <= 0:
        descarte.append("Se pierde dinero en cada pedido incluso sin pagar publicidad.")
    for c in cumplimiento:
        if c["gravedad"] == "bloqueante" and c["estado"] == "confirmado":
            descarte.append(f"Problema legal o de política confirmado: {c['requisito']}.")
    if seguro and puntos < u["puntos_descarte"]:
        peores = sorted((s for c in p["criterios"] for s in c["senales"] if s["valor"] is not None), key=lambda s: -s["resta"])[:3]
        descarte.append(f"Puntúa {puntos} de 100 con datos suficientes. Lo que más resta: " + "; ".join(f"{s['nombre'][0].lower() if s['nombre'][1].islower() else s['nombre'][0]}{s['nombre'][1:]}, {comun.cantidad(s['valor'], s['unidad'])}" for s in peores) + ".")
    if potencial < u["potencial_minimo"]:
        descarte.append(f"Aunque todo lo que falta saliera perfecto, no pasaría de {potencial} puntos.")
    precios = [c["precio"] for c in comparables(ficha) if c.get("precio") and c.get("tipo") == "dato"
               and c.get("moneda", "EUR") == finanzas.MONEDAS[p["mercado"]]]
    if fin and fin["tipo_costes"] == "dato" and len(precios) >= 3:
        # El CPA es una referencia del sector: solo se descarta si tampoco sale con publicidad barata.
        for precio, cpa, lista in ((fin["precio_minimo_bueno"], fin["cpa_bueno"], descarte), (fin["precio_minimo"], fin["valores"]["cpa"], frenos)):
            if precio and precio > max(precios) * 1.1:
                lista.append(f"Para ganar un {comun.porcentaje(fin['margen_test'], 0)} neto pagando {comun.dinero(cpa)} de publicidad por venta habría que venderlo a "
                             f"{comun.dinero(precio, fin['moneda'])}, más caro que todos los competidores encontrados (el más caro: {comun.dinero(max(precios), fin['moneda'])}).")
                break

    if puntos < u["puntos_para_testear"]:
        frenos.append(f"Tiene {puntos} puntos y hacen falta {u['puntos_para_testear']}.")
    if not seguro:
        frenos.append(f"La confianza de la investigación es {p['confianza']} de 100 y hace falta {u['confianza_minima']}.")
    n = medidas.get("proveedores_verificados", {}).get("valor", 0)
    if n < u["proveedores_verificados_minimos"]:
        hay = any(map(proveedor_verificado, ficha.get("proveedores", [])))
        frenos.append(f"A los proveedores comprobados les quedan menos de {u['existencias_minimas']} unidades: no alcanza ni para el test." if hay
                      else "No hay ningún proveedor con precio y envío comprobados.")
    if not fin:
        frenos.append("No se puede calcular la rentabilidad: falta precio de compra, envío o precio de venta.")
    elif fin["pedido"]["cpa_equilibrio"] < u["cpa_equilibrio_minimo"]:
        frenos.append(f"Solo podéis pagar {comun.dinero(fin['pedido']['cpa_equilibrio'])} de publicidad por venta; el mínimo prudente es {comun.dinero(u['cpa_equilibrio_minimo'])}.")
    if not precios:
        frenos.append("Falta comprobar el precio de al menos un competidor.")
    if not cumplimiento:
        frenos.append("Falta revisar los requisitos legales y de seguridad del producto.")
    frenos += [f"Pendiente de resolver, impide vender: {c['requisito']}." for c in cumplimiento if c["gravedad"] == "bloqueante" and c["estado"] == "pendiente"]
    momento = medidas.get("momento_estacional")
    if momento and momento["valor"] < u["momento_estacional_minimo"]:
        frenos.append("Está fuera de temporada: conviene esperar para lanzarlo.")
    decision = "DESCARTAR" if descarte else "INVESTIGAR MÁS" if frenos else "TESTEAR"
    return {"decision": decision, "motivos": descarte or frenos or [f"{puntos} puntos con una confianza de {p['confianza']} sobre 100, y ningún bloqueo."],
            "antes_de_lanzar": [c["requisito"] for c in cumplimiento if c["gravedad"] != "bloqueante" and c["estado"] == "pendiente"]}


def registrar(ficha: dict, p: dict) -> None:
    """Deja constancia de la nota y mueve el estado, sin tocar lo que ya está en test o validado."""
    entrada = {k: p[k] for k in ("fecha", "mercado", "puntos", "potencial", "confianza")} | {"decision": p["veredicto"]["decision"]}
    ficha["historial"] = [h for h in ficha.get("historial", []) if (h["fecha"], h["mercado"]) != (entrada["fecha"], entrada["mercado"])] + [entrada]
    if ficha["estado"] in ("idea", "investigado", "candidato", "descartado") and p["mercado"] == ficha.get("mercado_objetivo"):
        con_datos = bool(ficha.get("competidores") and ficha.get("proveedores"))
        ficha["estado"] = {"TESTEAR": "candidato", "DESCARTAR": "descartado"}.get(p["veredicto"]["decision"], "investigado" if con_datos else "idea")


def titular(p: dict) -> str:
    clase = "" if p["clasificacion"].upper() == p["veredicto"]["decision"] else f" · {p['clasificacion']}"
    return f"**{p['veredicto']['decision']}** · {comun.numero(p['puntos'], 0)} de 100 puntos · confianza {p['confianza']} de 100{clase}"


def texto(p: dict, detalle: bool = True) -> str:
    v = p["veredicto"]
    lineas = [titular(p)]
    if p["potencial"] - p["puntos"] >= 1:
        lineas.append(f"Con los datos que faltan podría llegar, como mucho, a {comun.numero(p['potencial'], 0)}.")
    lineas += ["", comun.tabla(["Criterio", "Puntos", "Máximo", "Confianza"],
                               [[c["nombre"] + (" (una sola fuente: nota limitada)" if c["limitado"] else ""), comun.numero(c["puntos"], 1), c["maximo"], f"{c['confianza']} %"] for c in p["criterios"]])]
    if detalle:
        filas = []
        for c in p["criterios"]:
            for s in c["senales"]:
                if s["valor"] is None:
                    filas.append([s["nombre"], "sin datos", "", "0"])
                    continue
                enlace = f"[{comun.ETIQUETA_TIPO[s['tipo']]}]({s['fuente']})" if str(s["fuente"]).startswith("http") else comun.ETIQUETA_TIPO[s["tipo"]]
                filas.append([s["nombre"], comun.cantidad(s["valor"], s["unidad"]) + ("" if s["propio"] else " (de otro país)"), enlace, comun.numero(s["nota"] * 10, 1)])
        lineas += ["", comun.tabla(["Señal", "Valor medido", "Tipo", "Nota sobre 10"], filas)]
    lineas += ["", "Motivos:"] + [f"- {x}" for x in v["motivos"]]
    if v["antes_de_lanzar"]:
        lineas += ["", "Antes de vender hay que resolver:"] + [f"- {x}" for x in v["antes_de_lanzar"]]
    if v["decision"] == "INVESTIGAR MÁS" and p["faltan"]:
        lineas += ["", "Datos que más ayudarían:"] + [f"- {f['nombre']}: hasta {comun.numero(f['puntos'], 1)} puntos ({f['comando']})" for f in p["faltan"][:5]]
    return "\n".join(lineas)
