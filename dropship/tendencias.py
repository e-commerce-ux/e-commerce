"""Lectura de series de interés (Google Trends): crecimiento, temporada y falsas alarmas.

Google Trends no da búsquedas reales: da un índice de 0 a 100 dentro de cada consulta. Sirve para
ver si algo sube, baja o es de temporada, no para saber cuánta gente lo busca.
"""
from __future__ import annotations

from datetime import date, timedelta
from statistics import mean, median

from . import comun


def _fechas(inicio: str, paso: float, n: int) -> list[date]:
    base = date.fromisoformat(inicio[:10])
    if 28 <= paso <= 31:
        return [date(base.year + (base.month - 1 + i) // 12, (base.month - 1 + i) % 12 + 1, 1) for i in range(n)]
    return [base + timedelta(days=round(paso * i)) for i in range(n)]


def _fin(f: date, paso: float) -> date:
    if 28 <= paso <= 31:
        return date(f.year + f.month // 12, f.month % 12 + 1, 1)
    return f + timedelta(days=round(paso))


def _media(v: list) -> float | None:
    return mean(v) if v else None


def _estacion(fechas: list, valores: list, por_ano: int) -> dict[int, float] | None:
    """Índice de cada mes frente a la media de su propio año (1 = mes normal).

    Se toma la mediana de los años: un pico de un solo año es una moda, no una temporada.
    """
    anos = min(len(valores) // por_ano, 5)
    if anos < 2:
        return None
    meses: dict[int, list] = {m: [] for m in range(1, 13)}
    for a in range(anos):
        fin = len(valores) - a * por_ano
        bloque = list(zip(fechas[fin - por_ano:fin], valores[fin - por_ano:fin]))
        base = mean(v for _, v in bloque)
        if base <= 0:
            continue
        for m in range(1, 13):
            delmes = [v for f, v in bloque if f.month == m]
            if delmes:
                meses[m].append(mean(delmes) / base)
    if not all(meses.values()):
        return None
    if min(len(x) for x in meses.values()) < 3:  # con dos años solo cuenta lo que se repite en los dos
        return {m: min(x, key=lambda i: abs(i - 1)) for m, x in meses.items()}
    return {m: median(x) for m, x in meses.items()}


def analizar(valores: list, inicio: str, paso_dias: float, ultimo_parcial: bool | None = None) -> dict:
    hoy = comun.hoy()
    fechas = _fechas(inicio, paso_dias, len(valores))
    v = [float(x) for x in valores]
    if ultimo_parcial or _fin(fechas[-1], paso_dias) > hoy:
        v, fechas = v[:-1], fechas[:-1]  # el último periodo aún no ha terminado
    por_ano = 12 if 28 <= paso_dias <= 31 else round(365 / paso_dias)
    trimestre = max(3, round(por_ano / 4))
    avisos: list[str] = []

    ultimos = v[-2 * por_ano:]
    constancia = 100 * sum(x > 0 for x in ultimos) / len(ultimos)
    ceros = next((i for i, x in enumerate(v) if x > 0), len(v))
    resto = v[ceros:]
    artificial = ceros >= max(6, len(v) * 0.15) and resto and sum(x > 0 for x in resto) / len(resto) > 0.85
    if artificial:
        avisos.append(f"La serie vale cero hasta {fechas[ceros]:%m/%Y} y luego arranca de golpe: casi siempre es que Google empezó entonces a medir "
                      "ese tema. No es crecimiento. Repite con la palabra de búsqueda en vez del tema.")
    escasa = constancia < 60
    if escasa:
        avisos.append(f"Solo hay búsquedas en el {constancia:.0f} % de los periodos: el volumen es tan bajo que no se puede hablar de tendencia.")

    interanual = largo = anual = None
    if len(v) >= por_ano + trimestre and not artificial and not escasa:
        antes, ahora = _media(v[-por_ano - trimestre:-por_ano]), _media(v[-trimestre:])
        if antes and antes >= 3:
            interanual = 100 * (ahora / antes - 1)
    anos = len(v) // por_ano
    if anos >= 2 and not artificial and not escasa:
        bloques = [mean(v[len(v) - (i + 1) * por_ano:len(v) - i * por_ano]) for i in range(anos)][::-1]
        if bloques[0] >= 3:
            largo = 100 * ((bloques[-1] / bloques[0]) ** (1 / (anos - 1)) - 1)
        if bloques[-2] >= 3:
            anual = 100 * (bloques[-1] / bloques[-2] - 1)
    opuestos = interanual is not None and anual is not None and (interanual >= 15 and anual < 0 or interanual <= -15 and anual > 0)
    if opuestos:
        avisos.append(f"El último trimestre y el año completo dicen lo contrario ({interanual:+.0f} % y {anual:+.0f} %): todavía no hay una tendencia clara.")
    elif not escasa and constancia < 80:
        avisos.append(f"Hay búsquedas en el {constancia:.0f} % de los periodos: el volumen es bajo y los porcentajes son orientativos.")

    indice = None if artificial or escasa and constancia < 35 else _estacion(fechas, v, por_ano)
    temporada, momento, pico_meses, lanzar = "sin datos", None, [], None
    if indice:
        ventana = comun.config("puntuacion")["ventana_estacional_meses"]
        def previsto(m0, desde, hasta):
            return mean(indice[(m0 - 1 + d) % 12 + 1] for d in range(desde, hasta + 1))
        momento = previsto(hoy.month, *ventana)
        alto, bajo = max(indice.values()), min(indice.values())
        temporada = "fuerte" if alto >= 1.7 and bajo <= 0.6 else "moderada" if alto >= 1.3 else "baja"
        pico_meses = [m for m, x in sorted(indice.items(), key=lambda t: -t[1])[:3] if x > 1.15]
        if temporada != "baja":
            lanzar = max(range(1, 13), key=lambda m: previsto(m, 0, 4))
            valle = min(range(1, 7), key=lambda d: indice[(hoy.month - 1 + d) % 12 + 1])
            mes_valle = (hoy.month - 1 + valle) % 12 + 1
            if indice[hoy.month] >= 1.2 and indice[mes_valle] <= 0.6:
                avisos.append(f"Estáis en plena temporada, pero se acaba: en {comun.MESES[mes_valle - 1]} el interés suele ser un "
                              f"{100 * (1 - indice[mes_valle]):.0f} % menor que la media del año. Mejor mes para lanzar: {comun.MESES[lanzar - 1]}.")
            elif momento < 0.8:
                avisos.append(f"Fuera de temporada: en los próximos meses se espera un {100 * (1 - momento):.0f} % menos de interés que la media del año. "
                              f"Mejor mes para lanzar: {comun.MESES[lanzar - 1]}.")

    reciente = v[-round(por_ano * 1.5):]
    tope, normal = max(reciente), median(v[:-len(reciente)] or v)
    cima = len(v) - len(reciente) + reciente.index(tope)
    otros_anos = [x for c in (cima - por_ano, cima + por_ano) for x in v[max(0, c - 2):max(0, c + 3)]]
    repetido = bool(otros_anos) and max(otros_anos) >= tope * 0.5  # el año anterior o el siguiente hubo un pico igual: es temporada
    viral = (temporada in ("baja", "sin datos") and not repetido and not artificial and not escasa and tope > 3 * max(normal, 5)
             and mean(v[-max(2, trimestre // 3):]) < tope * 0.5)
    if temporada == "sin datos" and repetido and tope > 2 * max(normal, 5):
        avisos.append("Parece de temporada, pero hay menos de dos años completos de datos: confírmalo con una consulta de 5 años.")
    if viral:
        avisos.append("Pico repentino que ya ha bajado: tiene pinta de moda pasajera.")
    elif not artificial and interanual is not None and interanual > 100 and sum(x >= tope / 2 for x in v[-por_ano:]) <= trimestre + 1 and not repetido:
        avisos.append("Subida fuerte y muy reciente: puede ser el principio de una tendencia o una moda. Volved a medirla en tres o cuatro semanas.")

    if artificial or escasa:
        clase = "datos insuficientes"
    elif viral:
        clase = "pico pasajero"
    elif interanual is None:
        clase = "producto nuevo, sin año anterior con el que comparar"
    elif opuestos:
        clase = "sin tendencia clara"
    elif interanual >= 15:
        clase = "creciente"
    elif interanual <= -15:
        clase = "decreciente"
    else:
        clase = "estable"
    return {"clase": clase, "constancia": round(constancia, 1), "crecimiento_interanual": None if interanual is None else round(interanual, 1),
            "crecimiento_largo_plazo": None if largo is None else round(largo, 1), "temporada": temporada,
            "momento_estacional": None if momento is None else round(momento, 2), "meses_pico": pico_meses, "mes_lanzamiento": lanzar,
            "fiable": not (artificial or viral or opuestos) and constancia >= 80, "avisos": avisos, "hasta": fechas[-1].isoformat(), "periodos": len(v)}


def texto(a: dict) -> str:
    """Resumen de una línea."""
    p = [a["clase"].capitalize()]
    if a["crecimiento_interanual"] is not None:
        p.append(f"{a['crecimiento_interanual']:+.0f} % frente al mismo trimestre del año pasado")
    if a["crecimiento_largo_plazo"] is not None:
        p.append(f"{a['crecimiento_largo_plazo']:+.0f} % anual a largo plazo")
    if a["temporada"] in ("moderada", "fuerte"):
        p.append(f"temporada {a['temporada']} (pico en {', '.join(comun.MESES[m - 1] for m in a['meses_pico'])})")
    return "; ".join(p) + "."
