"""Informe final de un producto, con los nueve apartados acordados."""
from __future__ import annotations

from . import comun, finanzas, mercados, plan, puntuacion
from .comun import ErrorDropship
from .ficha import con_existencias, proveedor_verificado

SIN = "sin datos"


def _lista(x) -> str:
    if not x:
        return "Pendiente: se completa con /analyze."
    return "\n".join(f"- {i}" for i in x) if isinstance(x, list) else str(x)


def _marca(x: dict, texto: str = "") -> str:
    nombre = comun.ETIQUETA_TIPO.get(x.get("tipo"), "Hipótesis")
    fuente = x.get("fuente") or x.get("url") or ""
    return f"[{nombre}]({fuente})" if str(fuente).startswith("http") else nombre


def _competencia(ficha: dict) -> str:
    cs = ficha.get("competidores", [])
    if not cs:
        return "Sin investigar todavía. Usad /competitors."
    filas = []
    for c in sorted(cs, key=lambda c: -((c.get("anuncios") or {}).get("dias_max") or 0)):
        a = c.get("anuncios") or {}
        anuncios = comun.numero(a["activos"], 0) if a.get("activos") is not None else SIN
        filas.append([f"[{c['nombre']}]({c['url']})" + (" (otro producto)" if c.get("otro_producto") else ""), mercados.nombre_pais(c.get("pais")) or SIN, comun.dinero(c.get("precio"), c.get("moneda", "EUR")),
                      comun.dinero(c["precio_antes"], c.get("moneda", "EUR")) if c.get("precio_antes") else "", f"[{anuncios}]({a['url']})" if a.get("url") else anuncios,
                      comun.numero(a["dias_max"], 0) if a.get("dias_max") is not None else SIN, comun.numero(a["alcance_ue"], 0) if a.get("alcance_ue") else SIN, _marca(c)])
    partes = [comun.tabla(["Tienda", "País", "Precio", "Tachado", "Anuncios activos", "Días del más antiguo", "Alcance en la UE", "Tipo"], filas), ""]
    for c in cs:
        d = [("propuesta de valor", c.get("propuesta_valor")), ("ángulos", c.get("angulos")), ("creatividades", c.get("creatividades")),
             ("ofertas", c.get("ofertas")), ("venta adicional", c.get("upsells")), ("diferencia", c.get("diferenciacion"))]
        con = [f"{k}: {'; '.join(v) if isinstance(v, list) else v}".rstrip(" .") for k, v in d if v]
        if con:
            partes.append(f"- **{c['nombre']}**{' (otro producto para lo mismo: no cuenta en precios ni en demanda)' if c.get('otro_producto') else ''}. " + ". ".join(x[0].upper() + x[1:] for x in con) + ".")
    partes += ["", "Un anuncio activo, aunque lleve semanas, no prueba que sea rentable. La facturación de estas tiendas no es pública y no se estima."]
    return "\n".join(partes)


def _proveedores(ficha: dict, mercado: str) -> str:
    ps = finanzas.ordenar_proveedores(ficha, mercado)
    if not ps:
        return "Sin investigar todavía. Usad /suppliers."
    filas, notas = [], []
    for p in ps[:3]:
        plazo = SIN if p.get("plazo_max") is None else f"{comun.numero(p['plazo_min'], 0)}-{comun.numero(p['plazo_max'], 0)} días" if p.get("plazo_min") not in (None, p["plazo_max"]) else comun.cantidad(p["plazo_max"], "días")
        valor = SIN if not p.get("valoracion") else comun.numero(p["valoracion"], 1) + (f" ({comun.numero(p['valoraciones'], 0)})" if p.get("valoraciones") else "")
        filas.append([f"[{p['nombre']}]({p['url']})", p["plataforma"], comun.dinero(p.get("precio_unitario"), p.get("moneda") or "EUR"), comun.dinero(p.get("envio"), p.get("moneda") or "EUR"),
                      comun.dinero(finanzas.coste_entregado(p)), comun.numero(p["moq"], 0) if p.get("moq") else SIN, mercados.nombre_pais(mercados.almacen_de(p)) or SIN, plazo,
                      f"{p.get('branding', 'desconocido')} / {p.get('packaging', 'desconocido')}".replace("si", "sí"), valor, comun.numero(p["pedidos"], 0) if p.get("pedidos") is not None else SIN,
                      p.get("responsable_ue") or "no consta", "Comprobado" if proveedor_verificado(p) else _marca(p)])
        riesgos = list(p.get("riesgos") or [])
        if not con_existencias(p) and not any("unidad" in x.lower() for x in riesgos):
            riesgos.insert(0, f"Solo le quedan {comun.cantidad(p['stock'], 'unidades')}")
        if riesgos:
            notas.append(f"- **{p['nombre']}**: {'. '.join(x.rstrip(' .') for x in riesgos)}.")
    t = comun.tabla(["Proveedor", "Plataforma", "Precio", "Envío", "Entregado", "Pedido mínimo", "Sale de", "Plazo", "Marca / packaging", "Valoración", "Pedidos", "Responsable en la UE", "Estado"], filas)
    extra = f"\n\nHay {len(ps) - 3} más en la ficha." if len(ps) > 3 else ""
    faltan = "" if len(ps) >= 3 else f"\n\nSolo se han encontrado {len(ps)}; el objetivo son tres."
    return t + ("\n\nRiesgos:\n" + "\n".join(notas) if notas else "") + extra + faltan


def _mercados(ficha: dict) -> str:
    filas = mercados.comparar(ficha)
    return "\n".join(["\n".join(f"- **{p}:** {r}." for p, r in mercados.respuestas(filas)), "", mercados.tabla(filas), "",
                      "La nota ordena los países con lo investigado hasta ahora; lo que no se ha mirado cuenta como 0. «Investigado» indica cuánto falta."])


def _finanzas(fin: dict | None) -> str:
    if not fin:
        return "No se puede calcular todavía: falta el precio de compra, el envío o el precio de venta. Usad /profit."
    return "\n".join([f"**{finanzas.conclusion(fin)}**", "", finanzas.tabla_pedido(fin), "", "Qué CPA y qué ROAS hacen falta para cada objetivo:", "", finanzas.tabla_objetivos(fin), "",
                      "Beneficio al mes. Facturación no es beneficio:", "", finanzas.tabla_mensual(fin), "", "<details><summary>Todos los supuestos y su origen</summary>", "", finanzas.tabla_supuestos(fin), "", "</details>", "",
                      "No incluye el Impuesto de Sociedades ni el IRPF. Los números se pueden cambiar en finanzas.xlsx."])


def crear(ficha: dict, mercado: str | None = None) -> str:
    p = puntuacion.puntuar(ficha, mercado)
    n, v = ficha.get("narrativa", {}), p["veredicto"]
    terminos = ", ".join(f"{k}: «{x}»" for k, x in ficha.get("terminos", {}).items())
    if v["decision"] == "DESCARTAR":
        prueba = "No se recomienda gastar en un test. Los motivos están en el veredicto."
    else:
        try:
            prueba = plan.texto(plan.crear(ficha, p["mercado"]), ficha)
            if v["decision"] != "TESTEAR":
                prueba = "**Plan provisional: no lo lancéis todavía.** Antes hay que resolver lo que indica el veredicto.\n\n" + prueba
        except ErrorDropship as e:
            prueba = str(e)
    if ficha.get("tests"):
        prueba += "\n\n**Resultados propios**\n\n" + "\n\n".join(f"{t['plataforma']}, {mercados.pais(t['mercado'])['nombre']}, {t['fecha']}\n\n{plan.texto_resultado(t)}" for t in ficha["tests"])
    demostrado = ("Ha demostrado venderse con beneficio en vuestro propio test." if ficha["estado"] == "validado"
                  else "Nada de esto demuestra que el producto se venda con beneficio: eso solo lo dirá vuestro test.")
    notas = [e for e in ficha.get("evidencias", []) if e["senal"] == "nota"]
    cumplimiento = "\n".join(f"- {c['requisito']} ({c['gravedad']}, {c['estado'].replace('_', ' ')})" + (f": {c['nota']}" if c.get("nota") else "")
                             + (f" [fuente]({c['fuente']})" if c.get("fuente") else "") for c in ficha.get("cumplimiento", [])) or "Sin revisar todavía."
    partes = [
        f"# {ficha['nombre']}", "",
        f"{puntuacion.titular(p)} · {comun.hoy():%d/%m/%Y}", "",
        "*Dato* = se ve en la fuente enlazada. *Estimación* = cálculo o referencia del sector. *Hipótesis* = suposición por comprobar.", "",
        "## 1. Producto", "", ficha.get("descripcion") or "Sin descripción todavía.", "", f"Se busca como: {terminos}." if terminos else "", "",
        "## 2. Oportunidad", "", "**Problema que resuelve**", "", _lista(n.get("problema")), "", "**Por qué puede funcionar**", "", _lista(n.get("oportunidad")), "", "**Cómo diferenciarse**", "", _lista(n.get("diferenciacion")), "",
        "## 3. Mercados", "", _mercados(ficha), "",
        "## 4. Competencia", "", _competencia(ficha), "",
        "## 5. Proveedores", "", _proveedores(ficha, p["mercado"]), "",
        "## 6. Finanzas", "", _finanzas(p["finanzas"]), "",
        "## 7. Estrategia", "", _lista(n.get("estrategia")), "", f"**Plataforma:** {n.get('plataforma') or 'pendiente'}", "", f"**Público:** {n.get('publico') or 'pendiente'}", "",
        "**Ángulos**", "", _lista(n.get("angulos")), "", "**Creatividades que hay que producir**", "", _lista(n.get("creatividades")), "", "**Venta adicional**", "", _lista(n.get("upsells")), "",
        "## 8. Testing", "", prueba, "",
        "## 9. Veredicto", "", n.get("razonamiento") or "", "", puntuacion.texto(p), "", demostrado, "", "**Requisitos legales y de seguridad**", "", cumplimiento, "", "**Riesgos**", "", _lista(n.get("riesgos")), ""]
    if notas:
        partes += ["## Notas de investigación", ""] + [f"- {e['texto']} ({e['mercado']}, {e['fecha']}, {_marca(e)})" for e in notas] + [""]
    return "\n".join(partes).replace("\n\n\n", "\n\n").replace("\n\n\n", "\n\n")
