"""Países: impuestos, importación, cambio de moneda, indicadores oficiales y comparación."""
from __future__ import annotations

import json
import re
from urllib.parse import quote

from . import comun, red
from .comun import ErrorDropship, MERCADOS

UE = {"ES", "FR", "DE", "IT", "NL", "PT", "UE", "PL", "CZ", "BE", "AT", "IE", "SE", "DK", "FI", "GR", "RO", "HU", "SK", "SI", "HR", "BG", "LT", "LV", "EE", "LU", "MT", "CY"}
PAISES = {"CN": "China", "HK": "Hong Kong", "UE": "Unión Europea", "ES": "España", "FR": "Francia", "DE": "Alemania", "IT": "Italia", "NL": "Países Bajos", "PT": "Portugal", "PL": "Polonia",
          "CZ": "Chequia", "BE": "Bélgica", "AT": "Austria", "IE": "Irlanda", "SE": "Suecia", "DK": "Dinamarca", "FI": "Finlandia", "GR": "Grecia", "RO": "Rumanía", "HU": "Hungría", "SK": "Eslovaquia",
          "SI": "Eslovenia", "HR": "Croacia", "BG": "Bulgaria", "LT": "Lituania", "LV": "Letonia", "EE": "Estonia", "LU": "Luxemburgo", "MT": "Malta", "CY": "Chipre", "GB": "Reino Unido", "US": "Estados Unidos",
          "CA": "Canadá", "AU": "Australia", "TR": "Turquía", "IN": "India", "VN": "Vietnam", "TH": "Tailandia", "JP": "Japón", "KR": "Corea del Sur", "TW": "Taiwán", "CH": "Suiza", "NO": "Noruega",
          "UA": "Ucrania", "MA": "Marruecos", "MX": "México", "BR": "Brasil", "PK": "Pakistán", "BD": "Bangladés", "ID": "Indonesia", "MY": "Malasia", "SG": "Singapur"}
OTROS_NOMBRES = {"eu": "UE", "europa": "UE", "europe": "UE", "uk": "GB", "inglaterra": "GB", "usa": "US", "eeuu": "US", "ee-uu": "US", "holanda": "NL", "republica-checa": "CZ", "china-continental": "CN",
                 "mainland-china": "CN", "spain": "ES", "france": "FR", "germany": "DE", "italy": "IT", "poland": "PL", "netherlands": "NL", "united-kingdom": "GB", "united-states": "US", "european-union": "UE"}
ISO3 = {"ES": "ESP", "FR": "FRA", "DE": "DEU", "IT": "ITA", "GB": "GBR", "US": "USA", "CA": "CAN", "AU": "AUS", "NL": "NLD", "PT": "PRT"}
INDICADORES = {
    "pib_ppa": ("NY.GDP.PCAP.PP.CD", "PIB por habitante ajustado al coste de vida ($ internacionales)"),
    "consumo": ("NE.CON.PRVT.PC.KD", "Consumo de los hogares por habitante ($ de 2015)"),
    "logistica": ("LP.LPI.OVRL.XQ", "Índice de desempeño logístico (1 a 5)"),
    "poblacion": ("SP.POP.TOTL", "Habitantes"),
}
_cambios: dict | None = None


def pais(codigo: str) -> dict:
    p = comun.config("mercados")["paises"].get(codigo)
    if not p:
        raise ErrorDropship(f"No hay configuración del país {codigo}. Los disponibles son: {', '.join(MERCADOS)}.")
    return p


def cambio(moneda: str) -> dict:
    """Unidades de `moneda` por 1 €. Banco Central Europeo, con copia del día."""
    global _cambios
    if moneda == "EUR":
        return {"valor": 1, "tipo": "dato", "fuente": "", "nota": "La venta es en euros"}
    copia = comun.dir_datos() / "cache" / "divisas.json"
    if _cambios is None:
        try:
            _cambios = json.loads(copia.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cambios = {}
    if _cambios.get("consultado") != comun.hoy().isoformat():
        url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"
        try:
            x = red.bajar(url)
            _cambios = {"consultado": comun.hoy().isoformat(), "fecha": re.search(r"time='([\d-]+)'", x)[1], "fuente": url,
                        "tasas": {m: float(v) for m, v in re.findall(r"currency='(\w+)' rate='([\d.]+)'", x)}}
            comun.escribir_json(copia, _cambios)
        except (ErrorDropship, TypeError):
            if not _cambios.get("tasas"):
                _cambios = comun.config("mercados")["cambios_respaldo"]
    if moneda not in _cambios["tasas"]:
        raise ErrorDropship(f"El Banco Central Europeo no publica el cambio de {moneda}. Escribe el precio en euros.")
    return {"valor": _cambios["tasas"][moneda], "tipo": "dato", "fuente": _cambios["fuente"], "nota": f"Banco Central Europeo, {_cambios['fecha']}", "fecha": _cambios["fecha"]}


def mismo_bloque(a: str, b: str) -> bool:
    return a == b or (a in UE and b in UE)


def codigo_pais(texto) -> str | None:
    """«China», «CN» o «Unión Europea» → su código. None si no se reconoce."""
    limpio = lambda x: re.sub(r"[^a-z]+", "-", comun.sin_acentos(str(x or "")).lower()).strip("-")
    clave = limpio(texto)
    if clave.upper() in PAISES:
        return clave.upper()
    return OTROS_NOMBRES.get(clave) or next((c for c, n in PAISES.items() if clave and limpio(n) == clave), None)


def nombre_pais(codigo) -> str:
    return PAISES.get(codigo, codigo or "")


def almacen_de(p: dict) -> str:
    """Código del país desde el que sale el paquete, o vacío si no se sabe."""
    return codigo_pais(p.get("almacen")) or codigo_pais(p.get("origen")) or ""


def importacion(mercado: str, proveedor: dict) -> dict:
    """Aranceles e impuestos de compra según desde dónde sale el paquete."""
    origen, imp = almacen_de(proveedor), pais(mercado)["importacion"]
    if not origen:
        salida = {"arancel_fijo": {**imp["fijo"], "tipo": "hipotesis", "nota": "No se sabe desde dónde sale: se supone que viene de fuera. " + imp["fijo"]["nota"]}, "arancel_pct": dict(imp["pct"])}
    elif mismo_bloque(origen, mercado):
        nota = f"Sale de {nombre_pais(origen)}: no pasa aduana"
        salida = {k: {"valor": 0, "tipo": "dato", "fuente": proveedor["url"], "nota": nota} for k in ("arancel_fijo", "arancel_pct")}
    else:
        salida = {"arancel_fijo": dict(imp["fijo"]), "arancel_pct": dict(imp["pct"])}
    return salida


def recargo_anuncios(mercado: str) -> float:
    """Lo que Meta suma en factura por los anuncios vistos en ese país (0.03 = 3 %)."""
    return (pais(mercado).get("recargo_anuncios") or {}).get("valor", 0)


def cpa_referencia(mercado: str, pedido: float) -> dict:
    """CPA orientativo para un pedido de `pedido` euros. Es una estimación, nunca un dato vuestro.

    bajo = convertir como una tienda ya rodada; medio = como una tienda nueva; alto = como las que
    peor convierten. Solo se mueve la conversión: juntar todos los extremos exagera el resultado.
    """
    p = comun.config("finanzas")["publicidad"]
    cpc = p["cpc"][mercado]["valor"] * (1 + recargo_anuncios(mercado))
    rodada = comun.interpola(p["conversion_por_pedido"], pedido)
    conversion = {"bajo": rodada, "medio": rodada / p["factor_tienda_nueva"], "alto": rodada / p["factor_convierte_mal"]}
    return {**{k: round(cpc / c, 2) for k, c in conversion.items()}, "cpc": cpc, "conversion": conversion, "fuente": p["fuente"],
            "nota": f"Clic a {comun.dinero(cpc)} y conversión del {comun.porcentaje(conversion['medio'])}: referencia del sector para una tienda nueva, no vuestra"}


# ---------------------------------------------------------------- indicadores oficiales

def actualizar() -> dict:
    """Descarga los indicadores oficiales (Banco Mundial y Eurostat) y los guarda en config."""
    datos = {"consultado": comun.hoy().isoformat(), "paises": {m: {} for m in MERCADOS}}
    lista = ";".join(ISO3.values())
    al_reves = {v: k for k, v in ISO3.items()}
    for clave, (codigo, nombre) in INDICADORES.items():
        url = f"https://api.worldbank.org/v2/country/{lista}/indicator/{codigo}?format=json&mrnev=1&per_page=50"
        for r in json.loads(red.bajar(url, plazo=30))[1]:
            datos["paises"][al_reves[r["countryiso3code"]]][clave] = {"valor": round(r["value"], 2), "ano": r["date"], "nombre": nombre, "fuente": f"https://data.worldbank.org/indicator/{codigo}"}
    ue = [m for m in MERCADOS if m in UE]
    url = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ec_ib20?format=JSON&lang=EN&indic_is=I_BUY3&unit=PC_IND&ind_type=IND_TOTAL&sinceTimePeriod=2023"
           + "".join(f"&geo={quote(m)}" for m in ue))
    e = json.loads(red.bajar(url, plazo=30))
    geo, anos = e["dimension"]["geo"]["category"]["index"], list(e["dimension"]["time"]["category"]["index"])
    for m, i in geo.items():
        serie = [(a, e["value"].get(str(i * len(anos) + j))) for j, a in enumerate(anos)]
        ultimo = [x for x in serie if x[1] is not None][-1]
        datos["paises"][m]["compra_online"] = {"valor": ultimo[1], "ano": ultimo[0], "nombre": "Personas que han comprado por internet en los últimos tres meses (%)",
                                               "fuente": "https://ec.europa.eu/eurostat/databrowser/view/isoc_ec_ib20/default/table"}
    comun.escribir_json(comun.RAIZ / "config" / "indicadores.json", datos)
    return datos


# ---------------------------------------------------------------- comparación de países para un producto

def _propias(ficha: dict, m: str) -> dict:
    """Las evidencias de un país; si una señal se repite, la más reciente."""
    return {e["senal"]: e for e in sorted((e for e in ficha.get("evidencias", []) if e["mercado"] == m), key=lambda e: e["fecha"])}


def demanda(ficha: dict, m: str) -> tuple[float | None, str]:
    """Nota de demanda de un país, de 0 a 1, y el tipo del dato más sólido que la apoya. None si no se ha mirado."""
    from . import puntuacion
    conf = comun.config("puntuacion")
    propias, notas, tipos = _propias(ficha, m), [], []
    for senal, escala in (("interes_pais", "_escala_interes"), ("anunciantes_activos", "_escala_anunciantes")):
        if senal in propias:
            tipo = propias[senal]["tipo"]
            notas.append(comun.interpola(conf["mercados"][escala], propias[senal]["valor"]) * conf["factor_tipo"][tipo])
            tipos.append(tipo)
    s, propia = puntuacion.serie_principal(ficha, m)
    if s and propia:
        tipo = puntuacion.tipo_serie(s)
        notas.append(comun.interpola(conf["criterios"]["demanda"]["senales"]["constancia_busqueda"]["escala"], puntuacion.analisis_serie(s)["constancia"]) * conf["factor_tipo"][tipo])
        tipos.append(tipo)
    if not notas:
        return None, "hipotesis"
    return sum(notas) / len(notas) * {1: 0.6, 2: 0.85}.get(len(notas), 1), min(tipos, key=comun.TIPOS.index)  # con una sola fuente, menos nota


def hay_demanda(nota: float | None) -> bool:
    return (nota or 0) >= comun.config("puntuacion")["mercados"]["_demanda_clara"]


def comparar(ficha: dict) -> list[dict]:
    """Nota de 0 a 100 por país. Lo que no se ha investigado suma 0 y queda señalado."""
    from . import finanzas, puntuacion
    from .ficha import comparables
    conf = comun.config("puntuacion")
    pesos = {k: v for k, v in conf["mercados"].items() if not k.startswith("_")}
    escalas = {n: s.get("escala") for c in conf["criterios"].values() for n, s in c["senales"].items()}
    ind = comun.config("indicadores")["paises"]
    rico = max(ind[m]["pib_ppa"]["valor"] for m in MERCADOS)
    factor = conf["factor_tipo"]
    filas = []
    for m in MERCADOS:
        propias = _propias(ficha, m)
        s, propia = puntuacion.serie_principal(ficha, m)
        a = puntuacion.analisis_serie(s) if s and propia else None
        n, f = {}, {"pais": m, "nombre": pais(m)["nombre"], "serie": a}
        nota, _ = demanda(ficha, m)
        if nota is not None:
            n["demanda"] = nota
        if "anunciantes_activos" in propias:
            n["poca_competencia"] = comun.interpola(escalas["anunciantes_activos"], propias["anunciantes_activos"]["valor"]) * factor[propias["anunciantes_activos"]["tipo"]]
        if a and a["crecimiento_interanual"] is not None:
            n["crecimiento"] = comun.interpola(escalas["crecimiento_interanual"], a["crecimiento_interanual"]) * (1 if a["fiable"] else factor["hipotesis"])
        n["poder_adquisitivo"] = ind[m]["pib_ppa"]["valor"] / rico
        provs = finanzas.ordenar_proveedores(ficha, m)
        cerca = any(mismo_bloque(almacen_de(p), m) for p in provs) if provs else m in UE
        n["logistica"] = comun.interpola([[3.2, 0.4], [4.2, 1]], ind[m]["logistica"]["valor"]) * (1 if cerca else 0.4)
        n["facilidad_entrada"] = pais(m)["facilidad_entrada"]["valor"] * factor["estimacion"]
        anotada = lambda s: propias.get(s, {}).get("valor")
        f.update({"notas": n, "puntos": round(100 * sum(pesos[k] * n.get(k, 0) for k in pesos)), "cobertura": round(100 * sum(pesos[k] for k in pesos if k in n)),
                  "interes": anotada("interes_pais"), "anunciantes": anotada("anunciantes_activos"), "precio_mercado": anotada("precio_mercado"), "sin_aduana": cerca,
                  "competidores": sum(c.get("pais") == m for c in comparables(ficha))})
        try:
            fin = finanzas.analizar(ficha, m)
            f["cpa_equilibrio"], f["holgura_cpa"] = fin["pedido"]["cpa_equilibrio"], fin["pedido"]["cpa_equilibrio"] / fin["valores"]["cpa"] if fin["valores"]["cpa"] else None
            f["supuesto"] = "hipotesis" in (fin["supuestos"]["precio_venta"]["tipo"], fin["tipo_costes"])
        except ErrorDropship:
            f["cpa_equilibrio"] = f["holgura_cpa"] = f["supuesto"] = None
        filas.append(f)
    return sorted(filas, key=lambda f: -f["puntos"])


def respuestas(filas: list[dict]) -> list[tuple[str, str]]:
    """Las ocho preguntas del estudio geográfico, contestadas solo con lo que se ha medido, y en cuántos países."""
    def nombres(lista, n=10):
        return ", ".join(f["nombre"] for f in lista[:n]) or "sin datos todavía"
    medidos = [f for f in filas if f["anunciantes"] is not None]
    crecen = [f for f in filas if f["serie"] and f["serie"]["fiable"] and (f["serie"]["crecimiento_interanual"] or 0) >= 10]
    con_serie = [f for f in filas if f["serie"]]
    captar = sorted([f for f in filas if f["holgura_cpa"] is not None], key=lambda f: -f["holgura_cpa"])
    cubren = [f for f in captar if f["holgura_cpa"] >= 1]
    veces = lambda f: f"{f['nombre']} (podéis pagar {comun.numero(f['holgura_cpa'], 1)} veces el CPA de referencia)"
    if cubren:
        facil = ", ".join(map(veces, cubren[:3]))
    elif captar:
        facil = f"en ninguno con este precio y este coste: lo que podéis pagar por venta no llega al CPA de referencia. El menos malo es {veces(captar[0])}"
    else:
        facil = "sin datos todavía: hace falta el precio de venta y un proveedor"
    rico = sorted(filas, key=lambda f: -f["notas"]["poder_adquisitivo"])
    logi = sorted(filas, key=lambda f: -f["notas"]["logistica"])
    no_crecen = "ninguno de los medidos crece claramente" if con_serie else "sin datos todavía"
    menos = ", ".join(f"{f['nombre']} ({comun.numero(f['anunciantes'], 0)})" for f in sorted([f for f in medidos if f["anunciantes"] > 0], key=lambda f: f["anunciantes"])[:3]) or "sin datos todavía"
    if len(medidos) == 1:
        menos = f"no se puede comparar: solo se ha mirado {medidos[0]['nombre']}"
    mirados = [f for f in filas if f["anunciantes"] is not None or f["serie"]]
    return [
        ("Países investigados", "los diez" if len(mirados) == len(filas) else f"{len(mirados)} de {len(filas)}" + (f" ({nombres(mirados)}). Las respuestas solo valen para ellos" if mirados else "")),
        ("Señales de demanda", nombres(sorted([f for f in filas if hay_demanda(f["notas"].get("demanda"))], key=lambda f: -f["notas"]["demanda"])) if medidos or con_serie else "sin datos todavía"),
        ("Dónde se anuncia", ", ".join(f"{f['nombre']} ({comun.cantidad(f['anunciantes'], 'anunciantes')})" for f in sorted(medidos, key=lambda f: -f["anunciantes"]) if f["anunciantes"]) or ("en ninguno de los medidos" if medidos else "sin datos todavía")),
        ("Dónde hay competidores comprobados", ", ".join(f"{f['nombre']} ({f['competidores']})" for f in filas if f["competidores"]) or "sin datos todavía"),
        ("Dónde crece", nombres(crecen) if crecen else no_crecen),
        ("Dónde hay menos anunciantes (con alguno activo)", menos),
        ("Mayor poder adquisitivo", nombres(rico, 3) + " (Banco Mundial)"),
        ("Dónde sería más fácil captar clientes", facil),
        ("Mejor logística", nombres(logi, 3) + " (Banco Mundial y ubicación de los almacenes)"),
    ]


def tabla(filas: list[dict]) -> str:
    si = lambda x, d=0: comun.numero(x, d) if x is not None else "sin datos"
    t = comun.tabla(["País", "Nota", "Investigado", "Interés en Google", "Tendencia", "Anunciantes en Meta", "Precio de mercado", "CPA máximo", "Aduana"],
                       [[f["nombre"], f"**{f['puntos']}**", f"{f['cobertura']} %", si(f["interes"]),
                         "sin datos" if not f["serie"] else f"{f['serie']['clase']}" + (f" ({f['serie']['crecimiento_interanual']:+.0f} %)" if f["serie"]["crecimiento_interanual"] is not None and f["serie"]["fiable"] else ""),
                         si(f["anunciantes"]), comun.dinero(f["precio_mercado"], pais(f["pais"])["moneda"]) if f["precio_mercado"] is not None else "sin datos",
                         ("≈ " if f["supuesto"] else "") + comun.dinero(f["cpa_equilibrio"]) if f["cpa_equilibrio"] is not None else "sin datos", "no" if f["sin_aduana"] else "sí"] for f in filas])
    return t + ("\n\n≈ Calculado con el mismo precio y el mismo envío que en el mercado objetivo: es una hipótesis." if any(f["supuesto"] for f in filas) else "")
