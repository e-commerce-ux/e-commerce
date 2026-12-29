"""Lector de tiendas de la competencia: catálogo, precios, novedades y herramientas.

Solo abre páginas públicas que robots.txt permite, de una en una y con pausa. No calcula ventas
ni facturación: esos datos no son públicos.
"""
from __future__ import annotations

import html
import json
import re
from statistics import median
from urllib.parse import urljoin, urlparse

from . import comun, red
from .comun import ErrorDropship

HERRAMIENTAS = {
    "Contra reembolso": r"releasit|cod[-_ ]?form|contra ?reembolso|pago al recibir",
    "Packs y descuentos por cantidad": r"kaching|bundler|quantity[-_ ]?break|vitals|rebolt",
    "Venta añadida tras la compra": r"reconvert|aftersell|zipify|honeycomb",
    "Reseñas": r"judge\.me|judgeme|loox|yotpo|stamped\.io|ali-?reviews|trustpilot|okendo",
    "Correo y SMS": r"klaviyo|omnisend|mailchimp|privy",
    "Pago aplazado": r"klarna|sequra|aplazame|clearpay|afterpay",
    "Editor de páginas": r"pagefly|gempages|shogun|replo|instapage",
    "Suscripciones": r"recharge|appstle|sealsubscriptions|loop-subscriptions",
}
PIXELES = {"Meta": r"connect\.facebook\.net|fbq\(|facebook_pixel|\"pixel_id\":\"\d{12,}", "TikTok": r"analytics\.tiktok\.com|ttq\.", "Google": r"googletagmanager|gtag\(", "Pinterest": r"pintrk|s\.pinimg\.com/ct"}


def _numero(x) -> float | None:
    if x is None:
        return None
    s = re.sub(r"[^\d.,]", "", str(x))
    if re.search(r"[.,]\d{1,2}$", s):
        entero, dec = re.split(r"[.,](?=\d{1,2}$)", s)
        s = re.sub(r"[.,]", "", entero) + "." + dec
    else:
        s = re.sub(r"[.,]", "", s)
    return float(s) if s else None


def _ld_json(texto: str) -> list[dict]:
    salida = []
    for bloque in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", texto, re.S | re.I):
        try:
            j = json.loads(html.unescape(bloque.strip()) if "&quot;" in bloque else bloque.strip())
        except ValueError:
            continue
        for o in j if isinstance(j, list) else j.get("@graph", [j]) if isinstance(j, dict) else []:
            if isinstance(o, dict):
                salida.append(o)
    return salida


def leer_ficha(texto: str, url: str) -> dict:
    """Datos de una página de producto."""
    p: dict = {"url": url, "nombre": None, "precio": None, "moneda": None, "antes": None, "nota": None, "resenas": None, "disponible": None}
    for o in _ld_json(texto):
        if str(o.get("@type")) not in ("Product", "ProductGroup"):
            continue
        p["nombre"] = o.get("name")
        ofertas = o.get("offers") or [v.get("offers") for v in o.get("hasVariant", []) if isinstance(v, dict)]
        ofertas = [x for x in (ofertas if isinstance(ofertas, list) else [ofertas]) if isinstance(x, dict)]
        precios = [_numero(x.get("price") or x.get("lowPrice")) for x in ofertas]
        precios = [x for x in precios if x]
        if precios:
            p["precio"], p["moneda"] = min(precios), ofertas[0].get("priceCurrency")
            p["disponible"] = any("InStock" in str(x.get("availability")) for x in ofertas)
        r = o.get("aggregateRating") or {}
        if r:
            p["nota"], p["resenas"] = _numero(r.get("ratingValue")), int(_numero(r.get("reviewCount") or r.get("ratingCount")) or 0)
        break
    def meta(clave):
        m = re.search(rf'<meta[^>]+(?:property|name)="{clave}"[^>]+content="([^"]*)"', texto) or re.search(rf'<meta[^>]+content="([^"]*)"[^>]+(?:property|name)="{clave}"', texto)
        return html.unescape(m[1]) if m else None
    p["nombre"] = html.unescape(p["nombre"] or meta("og:title") or "").strip()[:90]
    p["precio"] = p["precio"] or _numero(meta("og:price:amount") or meta("product:price:amount"))
    p["moneda"] = p["moneda"] or meta("og:price:currency") or meta("product:price:currency")
    antes = [int(x) / 100 for x in re.findall(r'"compare_at_price":(\d{3,})', texto)]
    if antes and p["precio"] and max(antes) > p["precio"]:
        p["antes"] = max(antes)
    return p


def leer(url: str, maximo: int = 8, espera: float = 1.2) -> dict:
    """Resumen de una tienda. `maximo` = fichas de producto que se abren (las más recientes)."""
    if "://" not in url:
        url = "https://" + url
    u = urlparse(url)
    base = f"{u.scheme}://{u.netloc}"
    if not red.permitido(url):
        raise ErrorDropship(f"{u.netloc} pide en su robots.txt que no se lea esa página. Consúltala a mano.")
    portada = red.bajar(url, espera)
    es_shopify = "cdn.shopify.com" in portada or "Shopify.shop" in portada
    productos = []
    try:
        indice = red.bajar(base + "/sitemap.xml", espera)
        mapas = [html.unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)", indice)]
        mapas = [x for x in mapas if "product" in x][:2] or ([base + "/sitemap.xml"] if "<url>" in indice else [])
        for m in mapas:
            for bloque in re.findall(r"<url>(.*?)</url>", red.bajar(m, espera), re.S):
                loc = re.search(r"<loc>\s*([^<\s]+)", bloque)
                if loc and re.search(r"/(products?|producto|p)/", loc[1]):
                    fecha, titulo = re.search(r"<lastmod>([^<]+)", bloque), re.search(r"<image:title>([^<]+)", bloque)
                    productos.append({"url": html.unescape(loc[1]), "modificado": fecha[1][:10] if fecha else None, "nombre": html.unescape(titulo[1])[:80] if titulo else None})
    except ErrorDropship:
        pass
    productos.sort(key=lambda p: p["modificado"] or "", reverse=True)
    elegidos = [p["url"] for p in productos[:maximo]]
    if re.search(r"/products?/", u.path):
        elegidos = [url.split("?")[0]] + [x for x in elegidos if x != url.split("?")[0]][: maximo - 1]
    if not elegidos:
        elegidos = list(dict.fromkeys(urljoin(base, h).split("?")[0] for h in re.findall(r'href="([^"]*/products/[^"#]+)', portada)))[:maximo]
    fichas, paginas = [], [portada]
    for x in elegidos:
        if not red.permitido(x):
            continue
        try:
            t = portada if x == url.split("?")[0] else red.bajar(x, espera)
        except ErrorDropship:
            continue
        paginas.append(t)
        fichas.append(leer_ficha(t, x))
    todo = "\n".join(paginas).lower()
    def dato(patron):
        m = re.search(patron, portada)
        return m[1] if m else None
    precios = [f["precio"] for f in fichas if f["precio"]]
    return {"tienda": u.netloc.removeprefix("www."), "url": base, "consultado": comun.hoy().isoformat(), "shopify": es_shopify,
            "pais": dato(r'Shopify\.country\s*=\s*"(\w+)"'), "idioma": dato(r'<html[^>]+lang="([\w-]+)"'), "productos_en_catalogo": len(productos) or None,
            "novedades": productos[:8], "fichas": fichas, "precio_central": median(precios) if precios else None,
            "con_descuento": sum(1 for f in fichas if f["antes"]), "herramientas": [k for k, r in HERRAMIENTAS.items() if re.search(r, todo)],
            "pixeles": [k for k, r in PIXELES.items() if re.search(r, todo, re.I)]}


def texto(t: dict) -> str:
    lineas = [f"## {t['tienda']}", f"País configurado: {t['pais'] or 'no se ve'} · Shopify: {'sí' if t['shopify'] else 'no parece'} · Productos en el catálogo: {t['productos_en_catalogo'] or 'no se ve'}",
              f"Píxeles de anuncios: {', '.join(t['pixeles']) or 'ninguno visible'} · Herramientas: {', '.join(t['herramientas']) or 'ninguna reconocida'}", "",
              comun.tabla(["Producto", "Precio", "Antes", "Reseñas en la ficha", "Enlace"],
                          [[f["nombre"], comun.dinero(f["precio"], f["moneda"] or "EUR"), comun.dinero(f["antes"], f["moneda"] or "EUR") if f["antes"] else "",
                            f"{comun.numero(f['nota'], 1)} ({f['resenas']})" if f["resenas"] else "", f["url"]] for f in t["fichas"]])]
    if t["con_descuento"]:
        lineas += ["", f"{t['con_descuento']} de {len(t['fichas'])} fichas muestran un precio tachado. Que lo muestren no prueba que se vendiera a ese precio."]
    lineas += ["", "No se muestran ventas ni facturación: no son datos públicos."]
    return "\n".join(lineas)
