"""Revisión del equipo y de la configuración: qué funciona, qué falta y cómo arreglarlo."""
from __future__ import annotations

import json
import re
import subprocess
import sys

from . import comun, finanzas, puntuacion, red
from .comun import ErrorDropship, MERCADOS


def _config() -> list[str]:
    """Errores de los archivos de config que harían calcular mal sin avisar."""
    e = []
    p = comun.config("puntuacion")
    total = sum(c["puntos"] for c in p["criterios"].values())
    if total != 100:
        e.append(f"puntuacion.json: los criterios suman {total} puntos y tienen que sumar 100.")
    for k, c in p["criterios"].items():
        suma = sum(s["peso"] for s in c["senales"].values())
        if abs(suma - 1) > 0.001:
            e.append(f"puntuacion.json: los pesos de «{k}» suman {suma:.2f} y tienen que sumar 1.")
        for n, s in c["senales"].items():
            if "rubrica" not in s and any(not 0 <= y <= 1 for _, y in s["escala"]):
                e.append(f"puntuacion.json: la escala de «{n}» tiene notas fuera de 0 a 1.")
    paises = sum(v for k, v in p["mercados"].items() if not k.startswith("_"))
    if abs(paises - 1) > 0.001:
        e.append(f"puntuacion.json: los pesos de «mercados» suman {paises:.2f} y tienen que sumar 1.")
    f, m = comun.config("finanzas"), comun.config("mercados")
    propios = {"precio_venta", "coste_producto", "transporte", "cambio", "iva", "precio_incluye_iva", "cpa"}
    faltan = set(finanzas.CAMPOS) - propios - set(f["general"])
    if faltan:
        e.append(f"finanzas.json: faltan los supuestos {', '.join(sorted(faltan))}.")
    for k, s in f["general"].items():
        if k in finanzas.CAMPOS and finanzas.CAMPOS[k][1] == "pct" and not 0 <= s["valor"] <= 1:
            e.append(f"finanzas.json: «{k}» va en fracción (0.21 es un 21 %) y pone {s['valor']}.")
    for x in MERCADOS:
        if x not in m["paises"]:
            e.append(f"mercados.json: falta el país {x}.")
        if x not in f["publicidad"]["cpc"]:
            e.append(f"finanzas.json: falta el coste por clic de {x}.")
    return e


def _repositorio() -> tuple[str, str]:
    try:
        url = subprocess.run(["git", "-C", str(comun.RAIZ), "remote", "get-url", "origin"], capture_output=True, text=True, timeout=10).stdout.strip()
        ignorada = subprocess.run(["git", "-C", str(comun.RAIZ), "check-ignore", "-q", "investigacion/x"], timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return "aviso", "No encuentro Git: no se puede guardar el trabajo en GitHub."
    m = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?$", url)
    if not m:
        return "aviso", "Este proyecto no está conectado a GitHub."
    estado = red.estado(f"https://api.github.com/repos/{m[1]}")
    if estado == 200:
        if ignorada:
            return "aviso", "El repositorio de GitHub es público, así que la carpeta investigacion no se sube y tu socio no la ve. Ponedlo en privado y borrad la línea «investigacion/» de .gitignore para compartirla."
        return "error", "El repositorio es PÚBLICO y la investigación se está subiendo. Ponedlo en privado o añadid «investigacion/» a .gitignore."
    if estado == 404:
        return ("aviso", "El repositorio ya es privado. Borrad la línea «investigacion/» de .gitignore para compartir la investigación.") if ignorada else ("bien", "Repositorio privado: la investigación se comparte con tu socio.")
    return "aviso", "No se ha podido comprobar si el repositorio de GitHub es público."


def pasar() -> tuple[str, bool]:
    filas, bien = [], True
    def apunta(nombre, estado, texto):
        nonlocal bien
        bien = bien and estado != "error"
        filas.append([nombre, {"bien": "Bien", "aviso": "Aviso", "error": "ERROR"}[estado], texto])

    v = sys.version_info
    apunta("Python", "bien" if v >= (3, 10) else "error", f"Versión {v.major}.{v.minor}.{v.micro}" + ("" if v >= (3, 10) else ". Hace falta la 3.10 o posterior."))
    try:
        import xlsxwriter
        apunta("Excel", "bien", f"XlsxWriter {xlsxwriter.__version__}")
    except ImportError:
        apunta("Excel", "error", "Falta XlsxWriter. Instálalo con: python -m pip install --user -r requirements.txt")
    try:
        errores = _config()
    except (ErrorDropship, KeyError, TypeError) as x:
        errores = [str(x) if isinstance(x, ErrorDropship) else f"Falta un apartado en la configuración: {x}"]
    apunta("Configuración", "error" if errores else "bien", " ".join(errores) or "Pesos, escalas y países correctos")
    try:
        dias = comun.dias_desde(comun.config("mercados")["revisado"])
        apunta("Impuestos y aduanas", "aviso" if dias > 90 else "bien", f"Revisados hace {dias} días" + (". Toca volver a comprobarlos: las normas de paquetes cambian a menudo." if dias > 90 else ""))
    except (ErrorDropship, KeyError):
        pass
    from . import ficha
    malas = []
    for ruta in sorted(comun.dir_productos().glob("*/ficha.json")) if comun.dir_productos().exists() else []:
        try:
            puntuacion.puntuar(comun.leer_json(ruta))
        except (ErrorDropship, KeyError, TypeError, ValueError) as x:
            malas.append(f"{ruta.parent.name}: {x}")
    apunta("Registro de productos", "error" if malas else "bien", " ".join(malas) or f"{len(ficha.todas())} productos, todas las fichas se leen bien")
    estado = red.estado("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml")
    apunta("Internet", "bien" if estado == 200 else "aviso", "Banco Central Europeo accesible" if estado == 200 else "Sin conexión: se usa el último cambio de moneda guardado.")
    apunta("GitHub", *_repositorio())
    return comun.tabla(["Pieza", "Estado", "Detalle"], filas), bien
