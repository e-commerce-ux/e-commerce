"""Informe semanal: qué ha cambiado, las mejores oportunidades y qué hacer después."""
from __future__ import annotations

from datetime import date, timedelta

from . import comun, puntuacion

CADUCA = 30


def crear(fichas: list[dict]) -> tuple[str, str]:
    """Devuelve el nombre de la semana y el informe en Markdown."""
    dia = comun.hoy()
    ano, semana, _ = dia.isocalendar()
    desde = dia - timedelta(days=7)
    reciente = lambda x: date.fromisoformat(str(x)[:10]) > desde
    notas = [(f, puntuacion.puntuar(f)) for f in fichas]
    notas.sort(key=lambda t: (t[1]["veredicto"]["decision"] == "DESCARTAR", -t[1]["puntos"]))
    nuevos = [f for f in fichas if reciente(f["creado"])]
    tocados = [f for f in fichas if reciente(f["actualizado"]) and f not in nuevos]
    tests = [(f, t) for f in fichas for t in f.get("tests", []) if reciente(t["fecha"])]
    estados = {}
    for f in fichas:
        estados[f["estado"]] = estados.get(f["estado"], 0) + 1
    vivos = [(f, p) for f, p in notas if p["veredicto"]["decision"] != "DESCARTAR"]
    listos = [f["nombre"] for f, p in vivos if p["veredicto"]["decision"] == "TESTEAR"]

    def cambio(f, p):
        previas = [h for h in f.get("historial", []) if h["mercado"] == p["mercado"] and date.fromisoformat(h["fecha"]) <= desde]
        if not previas:
            return "primera semana"
        d = p["puntos"] - previas[-1]["puntos"]
        return "igual" if abs(d) < 1 else f"{d:+.0f} puntos"

    lineas = [f"# Informe semanal {ano}-S{semana:02d}", "", f"Del {desde + timedelta(days=1):%d/%m/%Y} al {dia:%d/%m/%Y}.", "",
              f"**{comun.cantidad(len(fichas), 'productos')} en el registro**: " + (", ".join(f"{n} {e.replace('_', ' ')}{'s' if n > 1 and e != 'en_test' else ''}" for e, n in sorted(estados.items(), key=lambda x: -x[1])) or "ninguno") + ".",
              f"**Listos para testear:** {', '.join(listos)}." if listos else "**Listos para testear:** ninguno. Ninguno reúne todavía puntos, confianza y margen suficientes.", "", "## Mejores oportunidades", ""]
    if vivos:
        lineas += [comun.tabla(["Producto", "Veredicto", "Puntos", "Confianza", "Potencial", "Cambio", "Podéis pagar por venta", "Neto con el CPA previsto"],
                               [[f["nombre"], p["veredicto"]["decision"], f"**{comun.numero(p['puntos'], 0)}**", p["confianza"], comun.numero(p["potencial"], 0), cambio(f, p),
                                 comun.dinero(p["finanzas"]["pedido"]["cpa_equilibrio"]) if p["finanzas"] else "sin datos", comun.dinero(p["finanzas"]["pedido"]["neto"]) if p["finanzas"] else "sin datos"] for f, p in vivos[:10]])]
    else:
        lineas.append("Ninguna. Usad /discover para buscar productos nuevos.")
    lineas += ["", "## Qué ha pasado esta semana", ""]
    descartes = [(f, p) for f, p in notas if p["veredicto"]["decision"] == "DESCARTAR" and (f in nuevos or f in tocados)]
    lineas += [f"- Nuevos: {', '.join(f['nombre'] for f in nuevos) or 'ninguno'}.", f"- Con datos nuevos: {', '.join(f['nombre'] for f in tocados) or 'ninguno'}."]
    lineas += [f"- Descartado **{f['nombre']}**: {p['veredicto']['motivos'][0]}" for f, p in descartes]
    lineas += [f"- Test de **{f['nombre']}** ({t['plataforma']}, {t['mercado']}): {comun.cantidad(t['ventas'], 'ventas')} con {comun.dinero(t['gasto'])}. {t['decision']}. {t['motivo']}" for f, t in tests]
    lineas += ["", "## Qué hacer la semana que viene", ""]
    pasos = []
    for f, p in vivos[:5]:
        if p["veredicto"]["decision"] == "TESTEAR":
            pasos.append(f"**{f['nombre']}**: preparar el test con /test-plan {f['slug']}.")
        elif f["estado"] == "validado":
            pasos.append(f"**{f['nombre']}**: escalar poco a poco y vigilar el CPA.")
        elif p["potencial"] >= 70 and p["faltan"]:
            falta = p["faltan"][0]
            pasos.append(f"**{f['nombre']}**: conseguir «{falta['nombre'].lower()}» con {falta['comando']} {f['slug']}. Puede subir hasta {comun.numero(falta['puntos'], 1)} puntos.")
        else:
            pasos.append(f"**{f['nombre']}**: {p['veredicto']['motivos'][0]}")
    if len(vivos) < 5:
        pasos.append("Buscar más productos con /discover: hay pocos candidatos vivos.")
    lineas += [f"{i}. {x}" for i, x in enumerate(pasos, 1)]
    viejos = [(f["nombre"], max(comun.dias_desde(x["fecha"]) for x in f["evidencias"] + f["competidores"] + f["proveedores"])) for f, _ in vivos if f["evidencias"] or f["competidores"] or f["proveedores"]]
    viejos = [(n, d) for n, d in viejos if d > CADUCA]
    if viejos:
        lineas += ["", "## Datos que conviene renovar", ""] + [f"- {n}: el más antiguo tiene {d} días." for n, d in viejos]
    lineas += ["", "Los puntos ordenan oportunidades; no prueban que un producto se venda con beneficio. Eso solo lo dice vuestro test.", ""]
    return f"{ano}-S{semana:02d}", "\n".join(lineas)
