"""Piezas comunes: rutas, configuración, fechas, formatos y escritura segura."""
from __future__ import annotations

import json
import os
import re
import time
import unicodedata
from contextlib import contextmanager
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MERCADOS = ["ES", "FR", "DE", "IT", "GB", "US", "CA", "AU", "NL", "PT"]
TIPOS = ("dato", "estimacion", "hipotesis")
ETIQUETA_TIPO = {"dato": "Dato", "estimacion": "Estimación", "hipotesis": "Hipótesis"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


class ErrorDropship(Exception):
    """Fallo explicado en lenguaje claro para quien usa el sistema."""


def dir_datos() -> Path:
    """Carpeta de investigación. DROPSHIP_DATOS permite usar otra en las pruebas."""
    return Path(os.environ.get("DROPSHIP_DATOS") or RAIZ / "investigacion")


def dir_productos() -> Path:
    return dir_datos() / "productos"


def hoy() -> date:
    fija = os.environ.get("DROPSHIP_HOY")
    return date.fromisoformat(fija) if fija else date.today()


def config(nombre: str) -> dict:
    ruta = RAIZ / "config" / f"{nombre}.json"
    try:
        return json.loads(ruta.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise ErrorDropship(f"Falta el archivo de configuración {ruta}.")
    except json.JSONDecodeError as e:
        raise ErrorDropship(f"config/{nombre}.json tiene un error de escritura en la línea {e.lineno}: {e.msg}.")


def leer_json(ruta: Path) -> dict:
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise ErrorDropship(f"No existe el archivo {ruta}.")
    except json.JSONDecodeError as e:
        raise ErrorDropship(f"{ruta} no es un JSON válido (línea {e.lineno}: {e.msg}).")


def escribir_texto(ruta: Path, texto: str) -> Path:
    """Escribe primero en un archivo temporal: un corte a mitad no estropea el original."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(f"{ruta.name}.{os.getpid()}.tmp")
    temporal.write_text(texto, encoding="utf-8", newline="\n")
    for intento in range(10):
        try:
            os.replace(temporal, ruta)
            return ruta
        except PermissionError:  # OneDrive o un visor tienen el archivo abierto un instante
            time.sleep(0.1 * (intento + 1))
    temporal.unlink(missing_ok=True)
    raise ErrorDropship(f"No puedo guardar {ruta}: ciérralo si lo tienes abierto y repite.")


def escribir_json(ruta: Path, datos: dict) -> Path:
    return escribir_texto(ruta, json.dumps(datos, ensure_ascii=False, indent=1) + "\n")


@contextmanager
def cerrojo(ruta: Path, espera: float = 20.0):
    """Evita que dos investigaciones en paralelo pisen la misma ficha."""
    marca = Path(str(ruta) + ".lock")
    marca.parent.mkdir(parents=True, exist_ok=True)
    limite = time.monotonic() + espera
    while True:
        try:
            os.close(os.open(marca, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except (FileExistsError, PermissionError):
            try:
                if time.time() - marca.stat().st_mtime > 60:  # resto de un proceso interrumpido
                    marca.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            if time.monotonic() > limite:
                raise ErrorDropship("Otra tarea está guardando esta ficha. Espera unos segundos y repite.")
            time.sleep(0.05)
    try:
        yield
    finally:
        for _ in range(20):
            try:
                marca.unlink(missing_ok=True)
                break
            except PermissionError:
                time.sleep(0.05)


def sin_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def slug(texto: str) -> str:
    limpio = re.sub(r"[^a-z0-9]+", "-", sin_acentos(texto).lower()).strip("-")
    if not limpio:
        raise ErrorDropship("El nombre del producto está vacío o no tiene letras.")
    return limpio[:60].strip("-")


def numero(valor, decimales: int = 2) -> str:
    """Formato español: 1.234,56. Lo que no se sabe se escribe «sin datos», nunca 0."""
    if valor is None:
        return "sin datos"
    texto = f"{valor:,.{decimales}f}"
    if float(f"{valor:.{decimales}f}") == 0:
        texto = texto.replace("-", "")
    return texto.replace(",", "·").replace(".", ",").replace("·", ".")


SINGULAR = {"anunciantes": "anunciante", "anuncios": "anuncio", "proveedores": "proveedor", "reseñas": "reseña", "días": "día", "personas": "persona", "pedidos": "pedido", "unidades": "unidad", "países": "país",
            "tiendas": "tienda", "ventas": "venta", "productos": "producto", "competidores": "competidor"}


def cantidad(valor, unidad: str, decimales: int | None = None) -> str:
    """«1 anuncio», «3 anuncios», «0,53 veces»."""
    if decimales is None:
        decimales = 0 if float(valor).is_integer() else 2
    primera, _, resto = unidad.partition(" ")
    if valor == 1:
        unidad = " ".join(filter(None, [SINGULAR.get(primera, primera), resto]))
    return f"{numero(valor, decimales)} {unidad}"


def dinero(valor, moneda: str = "EUR") -> str:
    if valor is None:
        return "sin datos"
    simbolo = {"EUR": "€", "GBP": "£", "USD": "$", "CAD": "$ CA", "AUD": "$ AU"}.get(moneda, moneda)
    return f"{numero(valor)} {simbolo}"


def porcentaje(valor, decimales: int = 1) -> str:
    """Recibe una fracción: 0.21 se escribe 21,0 %."""
    return "sin datos" if valor is None else f"{numero(valor * 100, decimales)} %"


def tabla(cabecera: list, filas: list) -> str:
    """Tabla en Markdown. Las barras verticales del contenido se escapan."""
    def celda(x):
        return "" if x is None else str(x).replace("|", "\\|").replace("\n", " ")
    lineas = ["| " + " | ".join(map(celda, cabecera)) + " |", "|" + "---|" * len(cabecera)]
    lineas += ["| " + " | ".join(map(celda, f)) + " |" for f in filas]
    return "\n".join(lineas)


def interpola(escala: list, x: float) -> float:
    """Convierte un valor medido en una nota de 0 a 1 siguiendo los puntos de la escala."""
    puntos = sorted((float(a), float(b)) for a, b in escala)
    if x <= puntos[0][0]:
        return puntos[0][1]
    for (x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return puntos[-1][1]


def dias_desde(fecha: str) -> int:
    return (hoy() - date.fromisoformat(fecha[:10])).days
