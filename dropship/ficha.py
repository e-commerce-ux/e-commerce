"""Ficha de producto y registro: alta, duplicados, validación y fusión de datos.

Cada producto vive en investigacion/productos/<producto>/ficha.json. El registro no es un
archivo aparte: se calcula leyendo las fichas, así que nunca puede quedarse desfasado.
"""
from __future__ import annotations

import re
from datetime import date
from difflib import SequenceMatcher
from urllib.parse import urlparse

from . import comun
from .comun import ErrorDropship, MERCADOS, TIPOS

ESTADOS = ("idea", "investigado", "candidato", "en_test", "validado", "descartado")
AMBITOS = MERCADOS + ["GLOBAL"]
GRAVEDADES = ("bloqueante", "alta", "media")
RESOLUCIONES = ("pendiente", "resuelto", "no_aplica", "confirmado")
SI_NO = ("si", "no", "desconocido")
VACIAS = {"de", "del", "para", "el", "la", "los", "las", "con", "y", "un", "una", "por", "en", "the", "for", "and", "with", "of", "a"}
NARRATIVA = ("problema", "oportunidad", "publico", "propuesta_valor", "diferenciacion", "angulos", "creatividades",
             "plataforma", "riesgos", "estrategia", "upsells", "motivo_mercado", "razonamiento")
# Cifras de otras empresas que casi nunca se pueden comprobar: solo entran con fuente.
CIFRAS_AJENAS = ("facturacion", "ventas", "beneficio", "ingresos")


# ---------------------------------------------------------------- registro y duplicados

def ruta(slug: str):
    return comun.dir_productos() / slug / "ficha.json"


def todas() -> list[dict]:
    base = comun.dir_productos()
    if not base.exists():
        return []
    return [comun.leer_json(f) for f in sorted(base.glob("*/ficha.json"))]


def cargar(referencia: str) -> dict:
    """Acepta el identificador, el nombre, un alias o algo casi igual si no hay duda de cuál es."""
    directo = ruta(comun.slug(referencia))
    if directo.exists():
        return comun.leer_json(directo)
    buscado = comun.slug(referencia)
    for f in todas():
        if buscado in {comun.slug(n) for n in [f["nombre"], *f.get("alias", [])]}:
            return f
    parecidas = similares(referencia)
    casi_iguales = [f for f, nota in parecidas if nota >= 0.9]
    if len(casi_iguales) == 1:
        return casi_iguales[0]
    cerca = [f"{p['slug']} ({p['nombre']})" for p, _ in parecidas][:3]
    pista = f" ¿Quizá {', '.join(cerca)}?" if cerca else ""
    raise ErrorDropship(f"No hay ninguna ficha de «{referencia}».{pista} Para crearla: python -m dropship nuevo \"{referencia}\"")


def _palabras(texto: str) -> list[str]:
    crudas = re.findall(r"[a-z0-9]+", comun.sin_acentos(texto).lower())
    return [re.sub(r"(?<=[a-z]{3})(es|s)$", "", p) for p in crudas if p not in VACIAS]


def parecido(a: str, b: str) -> float:
    """1 = el mismo producto. Mira palabras compartidas, erratas y palabras partidas."""
    pa, pb = _palabras(a), _palabras(b)
    if not pa or not pb:
        return 0.0
    comunes = len(set(pa) & set(pb)) / min(len(set(pa)), len(set(pb)))
    letras = SequenceMatcher(None, " ".join(sorted(pa)), " ".join(sorted(pb))).ratio()
    pegado = SequenceMatcher(None, "".join(pa), "".join(pb)).ratio()  # «quita pelusas» y «quitapelusas»
    return max(comunes if comunes >= 0.6 else 0.0, letras if letras >= 0.8 else 0.0, pegado if pegado >= 0.88 else 0.0)


def similares(nombre: str, alias=()) -> list[tuple[dict, float]]:
    salida = []
    for f in todas():
        nombres = [f["nombre"], *f.get("alias", [])]
        nota = max(parecido(x, y) for x in [nombre, *alias] for y in nombres)
        if nota >= 0.6:
            salida.append((f, nota))
    return sorted(salida, key=lambda t: -t[1])


def nueva(nombre: str, alias=(), categoria: str = "", mercado: str = "ES", forzar: bool = False) -> dict:
    if mercado not in MERCADOS:
        raise ErrorDropship(f"Mercado «{mercado}» no reconocido. Usa uno de: {', '.join(MERCADOS)}.")
    identificador = comun.slug(nombre)
    if ruta(identificador).exists():
        raise ErrorDropship(f"«{nombre}» ya está en el registro como {identificador}. Continúa con esa ficha.")
    repetidos = similares(nombre, alias)
    if repetidos and not forzar:
        lista = "; ".join(f"{f['slug']} («{f['nombre']}», parecido {n * 100:.0f} %, estado {f['estado']})" for f, n in repetidos[:4])
        raise ErrorDropship(f"Posible duplicado de: {lista}. Usa esa ficha, o repite con --forzar si es otro producto.")
    dia = comun.hoy().isoformat()
    ficha = {"version": 1, "slug": identificador, "nombre": nombre.strip(), "alias": list(alias), "categoria": categoria,
             "descripcion": "", "estado": "idea", "mercado_objetivo": mercado, "creado": dia, "actualizado": dia, "terminos": {},
             "narrativa": {}, "evidencias": [], "series": [], "competidores": [], "proveedores": [], "finanzas": {},
             "cumplimiento": [], "tests": [], "historial": []}
    comun.escribir_json(ruta(identificador), ficha)
    return ficha


def guardar(ficha: dict) -> None:
    ficha["actualizado"] = comun.hoy().isoformat()
    comun.escribir_json(ruta(ficha["slug"]), ficha)


# ---------------------------------------------------------------- validación

def _es_url(x) -> bool:
    if not isinstance(x, str):
        return False
    u = urlparse(x)
    return u.scheme in ("http", "https") and "." in u.netloc


def _origen_valido(x) -> bool:
    """Una URL, o datos vuestros («propio: panel de Meta del 3 de enero»)."""
    return _es_url(x) or (isinstance(x, str) and x.lower().startswith("propio:") and len(x) > 12)


def _es_numero(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


def _revisa_origen(cosa: dict, donde: str, errores: list, clave_fuente: str = "fuente") -> None:
    tipo = cosa.get("tipo")
    if tipo not in TIPOS:
        errores.append(f"{donde}: «tipo» tiene que ser dato, estimacion o hipotesis (pone {tipo!r}).")
        return
    if tipo == "dato" and not _origen_valido(cosa.get(clave_fuente)):
        errores.append(f"{donde}: un «dato» necesita en «{clave_fuente}» la URL donde se ve. Si no la tienes, es estimacion o hipotesis.")
    if tipo != "dato" and not (cosa.get(clave_fuente) or cosa.get("nota")):
        errores.append(f"{donde}: explica en «nota» en qué se basa esta {comun.ETIQUETA_TIPO[tipo].lower()}.")
    try:
        if date.fromisoformat(str(cosa.get("fecha"))[:10]) > comun.hoy():
            errores.append(f"{donde}: la fecha {cosa['fecha']} es futura.")
    except ValueError:
        errores.append(f"{donde}: la fecha tiene que ser AAAA-MM-DD (pone {cosa.get('fecha')!r}).")


def _revisa_pais(cosa: dict, campo: str, donde: str, errores: list) -> None:
    from .mercados import codigo_pais
    if cosa.get(campo) and not codigo_pais(cosa[campo]):
        errores.append(f"{donde}: no reconozco el país {cosa[campo]!r} en «{campo}». Escribe uno solo, por su nombre o su código (China o CN, España o ES, Unión Europea o UE).")


def senales() -> dict:
    """Todas las señales que admite el sistema, puntúen o no."""
    conf = comun.config("puntuacion")
    return {n: s for d in conf["criterios"].values() for n, s in d["senales"].items()} | conf["auxiliares"]


def revisar(trozo: dict) -> list[str]:
    """Errores que impiden guardar. Vacío = correcto."""
    e: list[str] = []
    catalogo = senales()
    conocidas = {"evidencias", "series", "competidores", "proveedores", "cumplimiento", "tests", "narrativa", "terminos", "finanzas",
                 "nombre", "alias", "categoria", "descripcion", "estado", "motivo_descarte", "mercado_objetivo"}
    for k in trozo:
        if k not in conocidas:
            e.append(f"Apartado desconocido «{k}». Los válidos son: {', '.join(sorted(conocidas))}.")

    for i, ev in enumerate(trozo.get("evidencias", []), 1):
        d = f"evidencias[{i}] {ev.get('senal', '')}"
        if ev.get("mercado") not in AMBITOS:
            e.append(f"{d}: mercado {ev.get('mercado')!r} no válido (usa {', '.join(AMBITOS)}).")
        _revisa_origen(ev, d, e)
        if ev.get("senal") == "nota":
            if not ev.get("texto"):
                e.append(f"{d}: una nota necesita «texto».")
            continue
        s = catalogo.get(ev.get("senal"))
        if not s:
            validas = [n for n, x in catalogo.items() if x["origen"] == "evidencia"]
            e.append(f"{d}: señal desconocida. Las que se anotan a mano son: {', '.join(validas)}; o «nota» para texto libre.")
            continue
        if s["origen"] == "calculado":
            e.append(f"{d}: esta señal la calcula el sistema a partir de {s['desde']}. No se anota a mano.")
        if not _es_numero(ev.get("valor")):
            e.append(f"{d}: «valor» tiene que ser un número (pone {ev.get('valor')!r}).")
        elif "rubrica" in s:
            if not 0 <= ev["valor"] <= 1:
                e.append(f"{d}: es una valoración de 0 a 1 (pone {ev['valor']}).")
            if ev.get("tipo") == "dato":
                e.append(f"{d}: es una valoración de criterio; tiene que ser estimacion o hipotesis, no dato.")
            if len(str(ev.get("nota") or "")) < 15:
                e.append(f"{d}: explica en «nota» por qué le das esa valoración.")
        elif ev["valor"] < 0:
            e.append(f"{d}: el valor no puede ser negativo.")
        elif ev["valor"] == 0 and ev["senal"].startswith("anunci") and len(str(ev.get("nota") or "")) < 15:
            e.append(f"{d}: un 0 también sale cuando la página está bloqueada o sin cargar. Explica en «nota» cómo lo comprobaste (por ejemplo, cuántos anuncios leíste).")

    for i, s in enumerate(trozo.get("series", []), 1):
        d = f"series[{i}]"
        v = s.get("valores")
        if s.get("mercado") not in AMBITOS:
            e.append(f"{d}: mercado {s.get('mercado')!r} no válido.")
        if not isinstance(v, list) or len(v) < 24 or not all(_es_numero(x) and x >= 0 for x in v):
            e.append(f"{d}: «valores» tiene que ser una lista de al menos 24 números.")
        if not _es_numero(s.get("paso_dias")):
            e.append(f"{d}: falta «paso_dias» (7 = semanal, 30 = mensual).")
        if not _es_url(s.get("fuente")):
            e.append(f"{d}: falta la URL de la consulta en «fuente».")
        if s.get("amplio") not in (None, True, False):
            e.append(f"{d}: «amplio» es true si el término abarca más que el producto; si no, quítalo.")
        for campo in ("inicio", "fecha"):
            try:
                date.fromisoformat(str(s.get(campo))[:10])
            except ValueError:
                e.append(f"{d}: «{campo}» tiene que ser AAAA-MM-DD.")

    for i, c in enumerate(trozo.get("competidores", []), 1):
        d = f"competidores[{i}] {c.get('nombre', '')}"
        if not c.get("nombre"):
            e.append(f"{d}: falta el nombre.")
        if not _es_url(c.get("url")):
            e.append(f"{d}: falta la URL de la tienda o del producto.")
        _revisa_origen({**c, "fuente": c.get("fuente") or c.get("url")}, d, e)
        if c.get("precio") is not None and not (_es_numero(c["precio"]) and c["precio"] > 0):
            e.append(f"{d}: el precio tiene que ser un número mayor que 0, o null si no se ve.")
        if not isinstance(c.get("otro_producto", False), bool):
            e.append(f"{d}: «otro_producto» es true (vende otra cosa que resuelve lo mismo) o false.")
        _revisa_pais(c, "pais", d, e)
        for k in CIFRAS_AJENAS:
            if c.get(k) is not None and not _es_url(c.get(f"fuente_{k}")):
                e.append(f"{d}: «{k}» de otra empresa solo se guarda con «fuente_{k}» (una URL). Si no hay dato público, no la pongas.")
        a = c.get("anuncios") or {}
        for k in ("activos", "dias_max", "alcance_ue"):
            if a.get(k) is not None and not (_es_numero(a[k]) and a[k] >= 0):
                e.append(f"{d}: anuncios.{k} tiene que ser un número o null.")

    for i, p in enumerate(trozo.get("proveedores", []), 1):
        d = f"proveedores[{i}] {p.get('nombre', '')}"
        for k in ("nombre", "plataforma"):
            if not p.get(k):
                e.append(f"{d}: falta «{k}».")
        if not _es_url(p.get("url")):
            e.append(f"{d}: falta el enlace directo al producto o al fabricante.")
        _revisa_origen({**p, "fuente": p.get("fuente") or p.get("url")}, d, e)
        for k in ("precio_unitario", "envio", "moq", "plazo_min", "plazo_max", "valoracion", "valoraciones", "pedidos", "stock"):
            if p.get(k) is not None and not (_es_numero(p[k]) and p[k] >= 0):
                e.append(f"{d}: «{k}» tiene que ser un número o null.")
        if _es_numero(p.get("valoracion")) and p["valoracion"] > 5:
            e.append(f"{d}: «valoracion» va de 0 a 5.")
        for k in ("fabricante", "responsable_ue"):
            if p.get(k) is not None and not isinstance(p[k], str):
                e.append(f"{d}: «{k}» es el nombre de la empresa, en texto, o null si no aparece.")
        for k in ("origen", "almacen"):
            _revisa_pais(p, k, d, e)
        if p.get("envia_a") is not None and not (isinstance(p["envia_a"], list) and all(x in AMBITOS for x in p["envia_a"])):
            e.append(f"{d}: «envia_a» es una lista de mercados, por ejemplo [\"ES\", \"PT\"] (usa {', '.join(AMBITOS)}).")
        for k in ("branding", "packaging"):
            if p.get(k, "desconocido") not in SI_NO:
                e.append(f"{d}: «{k}» tiene que ser si, no o desconocido.")

    for i, c in enumerate(trozo.get("cumplimiento", []), 1):
        d = f"cumplimiento[{i}]"
        if not c.get("requisito"):
            e.append(f"{d}: falta «requisito».")
        if c.get("gravedad") not in GRAVEDADES:
            e.append(f"{d}: gravedad tiene que ser {', '.join(GRAVEDADES)}.")
        if c.get("estado") not in RESOLUCIONES:
            e.append(f"{d}: estado tiene que ser {', '.join(RESOLUCIONES)}.")

    from .finanzas import CAMPOS
    for mercado, f in (trozo.get("finanzas") or {}).items():
        if mercado not in MERCADOS:
            e.append(f"finanzas: mercado {mercado!r} no válido.")
            continue
        for k, s in (f.get("supuestos") or {}).items():
            d = f"finanzas.{mercado}.{k}"
            if k not in CAMPOS:
                e.append(f"{d}: supuesto desconocido. Los válidos son: {', '.join(CAMPOS)}.")
            elif not isinstance(s, dict) or not (_es_numero(s.get("valor")) or isinstance(s.get("valor"), bool)):
                e.append(f"{d}: escríbelo como {{\"valor\": 9.9, \"tipo\": \"dato\", \"fuente\": \"https://…\"}}.")
            elif CAMPOS[k][1] == "pct" and not 0 <= s["valor"] <= 1:
                e.append(f"{d}: los porcentajes van en fracción; escribe 0.21 para un 21 % (pone {s['valor']}).")
            else:
                _revisa_origen(s, d, e)

    for k in (trozo.get("narrativa") or {}):
        if k not in NARRATIVA:
            e.append(f"narrativa.{k}: apartado desconocido. Los válidos son: {', '.join(NARRATIVA)}.")
    if trozo.get("estado") is not None and trozo["estado"] not in ESTADOS:
        e.append(f"estado {trozo['estado']!r} no válido: {', '.join(ESTADOS)}.")
    if trozo.get("estado") == "validado":
        e.append("«validado» no se pone a mano: lo asigna «resultado-test» cuando vuestras ventas reales lo demuestran.")
    if (trozo.get("estado") == "descartado") != (len(str(trozo.get("motivo_descarte") or "").strip()) >= 15):
        e.append("Para descartar un producto a mano van juntos «estado»: «descartado» y «motivo_descarte», con el porqué. Así nadie lo vuelve a mirar sin saberlo.")
    if trozo.get("mercado_objetivo") is not None and trozo["mercado_objetivo"] not in MERCADOS:
        e.append(f"mercado_objetivo {trozo['mercado_objetivo']!r} no válido.")
    return e


# ---------------------------------------------------------------- fusión

def _clave_url(x: dict) -> str:
    u = urlparse(str(x.get("url", "")))
    return u.netloc.lower().removeprefix("www.") + u.path.rstrip("/").lower()


CLAVES = {
    "evidencias": lambda x: (x.get("senal"), x.get("mercado"), x.get("fuente"), str(x.get("fecha"))[:10], x.get("texto")),
    "series": lambda x: (x.get("mercado"), str(x.get("termino", "")).lower(), x.get("origen", "google_trends")),
    "competidores": _clave_url,
    "proveedores": _clave_url,
    "cumplimiento": lambda x: comun.slug(str(x.get("requisito", "x"))),
    "tests": lambda x: (x.get("inicio"), x.get("mercado"), x.get("plataforma")),
}


def completar(trozo: dict) -> dict:
    """Pone la fecha de hoy donde falta (es el día en que se consultó) y el código de cada país."""
    from .mercados import codigo_pais
    dia = comun.hoy().isoformat()
    for apartado, campos in (("proveedores", ("origen", "almacen")), ("competidores", ("pais",))):
        for x in trozo.get(apartado, []) or []:
            for k in campos:
                if codigo_pais(x.get(k)):  # se guarda siempre el código; si no se reconoce, lo dirá la revisión
                    x[k] = codigo_pais(x[k])
    for apartado in ("evidencias", "series", "competidores", "proveedores", "cumplimiento"):
        for x in trozo.get(apartado, []) or []:
            x.setdefault("fecha", dia)
    for f in (trozo.get("finanzas") or {}).values():
        for s in (f.get("supuestos") or {}).values():
            if isinstance(s, dict):
                s.setdefault("fecha", dia)
    return trozo


def fusionar(ficha: dict, trozo: dict) -> dict:
    """Añade datos sin borrar los que había. Lo repetido se actualiza en su sitio."""
    for apartado, clave in CLAVES.items():
        actuales = ficha.setdefault(apartado, [])
        indice = {clave(x): x for x in actuales}
        for x in trozo.get(apartado, []) or []:
            previo = indice.get(clave(x))
            if previo is None:
                actuales.append(x)
                indice[clave(x)] = x
            else:
                previo.update({k: v for k, v in x.items() if v is not None})
    for apartado in ("narrativa", "terminos"):
        ficha.setdefault(apartado, {}).update({k: v for k, v in (trozo.get(apartado) or {}).items() if v not in (None, "", [])})
    for mercado, f in (trozo.get("finanzas") or {}).items():
        ficha.setdefault("finanzas", {}).setdefault(mercado, {}).setdefault("supuestos", {}).update(f.get("supuestos") or {})
    for k in ("nombre", "categoria", "descripcion", "estado", "mercado_objetivo"):
        if trozo.get(k):
            ficha[k] = trozo[k]
    if trozo.get("motivo_descarte"):
        ficha["descarte"] = {"motivo": trozo["motivo_descarte"].strip(), "fecha": comun.hoy().isoformat()}
    elif trozo.get("estado"):  # cualquier otro estado lo devuelve a la lista
        ficha.pop("descarte", None)
    ficha["alias"] = list(dict.fromkeys([*ficha.get("alias", []), *(trozo.get("alias") or [])]))
    return ficha


def anotar(referencia: str, trozo: dict) -> dict:
    """Valida y guarda un trozo de investigación. O entra todo o no entra nada."""
    identificador = cargar(referencia)["slug"]
    completar(trozo)
    errores = revisar(trozo)
    if errores:
        raise ErrorDropship("No se ha guardado nada. Corrige esto y repite:\n- " + "\n- ".join(errores))
    with comun.cerrojo(ruta(identificador)):
        ficha = fusionar(comun.leer_json(ruta(identificador)), trozo)
        if ficha["estado"] == "idea" and ficha["competidores"] and ficha["proveedores"]:
            ficha["estado"] = "investigado"
        guardar(ficha)
    return ficha


# ---------------------------------------------------------------- consultas

def comparables(ficha: dict) -> list[dict]:
    """Competidores que venden este producto. Los de «otro_producto» informan, pero no cuentan en precios ni en demanda."""
    return [c for c in ficha.get("competidores", []) if not c.get("otro_producto")]


def proveedor_verificado(p: dict) -> bool:
    """Precio y envío vistos en la página del proveedor. Sin las dos cosas no hay coste real."""
    return p.get("tipo") == "dato" and _es_numero(p.get("precio_unitario")) and p["precio_unitario"] > 0 and _es_numero(p.get("envio"))


def con_existencias(p: dict) -> bool:
    """False si enseña menos unidades de las que hacen falta para un test. Si no las enseña, no se le penaliza."""
    return p.get("stock") is None or p["stock"] >= comun.config("puntuacion")["veredicto"]["existencias_minimas"]


def evidencia(ficha: dict, senal: str, mercado: str) -> tuple[dict | None, bool]:
    """La mejor evidencia de una señal y si es del mercado pedido (True) o de otro (False)."""
    fuerza = {t: i for i, t in enumerate(TIPOS)}
    lista = [x for x in ficha.get("evidencias", []) if x.get("senal") == senal]
    for propio, grupo in ((True, [x for x in lista if x["mercado"] in (mercado, "GLOBAL")]), (False, lista)):
        if grupo:
            return min(grupo, key=lambda x: (x["mercado"] != mercado, -date.fromisoformat(x["fecha"][:10]).toordinal(), fuerza[x["tipo"]])), propio
    return None, True
