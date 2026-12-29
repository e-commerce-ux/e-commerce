"""Descargas de páginas y datos públicos, con límites de cortesía.

No se salta ningún bloqueo: si una web responde que no, el sistema lo dice y para.
"""
from __future__ import annotations

import os
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

from .comun import ErrorDropship

AGENTE = "dropship-intel/1.0 (lector de paginas publicas)"
MAXIMO = 4_000_000
_ultima: dict[str, float] = {}
_robots: dict[str, RobotFileParser] = {}


def bajar(url: str, espera: float = 0.0, plazo: float = 15) -> str:
    """Texto de una URL pública. `espera` = segundos mínimos entre peticiones a la misma web."""
    if os.environ.get("DROPSHIP_SIN_RED"):
        raise ErrorDropship("Sin conexión (modo de prueba).")
    u = urlparse(url)
    if u.scheme not in ("http", "https") or "." not in u.netloc:
        raise ErrorDropship(f"«{url}» no es una dirección web válida.")
    pausa = _ultima.get(u.netloc, 0) + espera - time.monotonic()
    if pausa > 0:
        time.sleep(pausa)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=plazo) as r:
            datos = r.read(MAXIMO + 1)
            juego = r.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as e:
        motivo = {403: "no permite la lectura automática", 404: "no existe", 429: "pide menos consultas o bloquea la lectura automática"}.get(e.code, f"responde con el error {e.code}")
        raise ErrorDropship(f"{u.netloc}: {url} {motivo}.")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ErrorDropship(f"No se puede abrir {u.netloc}: {getattr(e, 'reason', e)}.")
    finally:
        _ultima[u.netloc] = time.monotonic()
    return datos[:MAXIMO].decode(juego, errors="replace")


def estado(url: str, plazo: float = 10) -> int | None:
    """Código de respuesta de una web (200, 404...), o None si no se puede llegar a ella."""
    if os.environ.get("DROPSHIP_SIN_RED"):
        return None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=plazo) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def permitido(url: str) -> bool:
    """Respeta robots.txt. Si la web no lo tiene se puede leer; si no responde, mejor no insistir."""
    u = urlparse(url)
    base = f"{u.scheme}://{u.netloc}"
    if base not in _robots:
        r = RobotFileParser()
        try:
            r.parse(bajar(base + "/robots.txt").splitlines())
        except ErrorDropship:
            codigo = estado(base + "/robots.txt")
            r.allow_all = codigo is not None and 400 <= codigo < 500 and codigo != 429
            r.disallow_all = not r.allow_all
        _robots[base] = r
    return _robots[base].can_fetch(AGENTE, url)
