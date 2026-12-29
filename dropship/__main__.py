"""Comandos internos de DROPSHIP INTELLIGENCE. Uso: python -m dropship <comando> --help"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import comun, exportar, ficha as fichas, finanzas, informe, mercados, plan, puntuacion, revision, semanal, tienda
from .comun import ErrorDropship, MERCADOS


def _relativa(ruta) -> str:
    try:
        return Path(ruta).resolve().relative_to(comun.RAIZ).as_posix()
    except ValueError:
        return str(ruta)


def _valor(clave: str, texto: str) -> float:
    """Admite 29,95 · 29.95 · 12% · 1.234,50."""
    limpio = texto.strip().replace("€", "").replace(" ", "")
    pct = limpio.endswith("%")
    limpio = limpio.rstrip("%")
    if "," in limpio:
        limpio = limpio.replace(".", "").replace(",", ".")
    try:
        x = float(limpio)
    except ValueError:
        raise ErrorDropship(f"«{clave}={texto}» no es un número.")
    return x / 100 if pct else x


def _cambios(lista) -> dict:
    salida = {}
    for x in lista or []:
        clave, igual, valor = x.partition("=")
        if not igual:
            raise ErrorDropship(f"Escribe los valores como campo=valor (pone «{x}»). Campos: {', '.join(finanzas.CAMPOS)}.")
        if clave.strip() not in finanzas.CAMPOS:
            raise ErrorDropship(f"Campo desconocido «{clave}». Los válidos son: {', '.join(finanzas.CAMPOS)}.")
        salida[clave.strip()] = _valor(clave, valor)
    return salida


def _resumen(f: dict, p: dict) -> str:
    return f"{f['nombre']}: {p['veredicto']['decision']}, {comun.numero(p['puntos'], 0)} de 100 puntos, confianza {p['confianza']} de 100."


# ---------------------------------------------------------------- comandos

def c_doctor(a):
    texto, bien = revision.pasar()
    print(texto)
    return 0 if bien else 1


def c_nuevo(a):
    f = fichas.nueva(a.nombre, a.alias or [], a.categoria or "", a.mercado, a.forzar)
    print(f"Creada la ficha {f['slug']} en {_relativa(fichas.ruta(f['slug']))}")


def c_buscar(a):
    lista = fichas.similares(a.texto)
    if not lista:
        print("No hay ningún producto parecido en el registro.")
        return
    print(comun.tabla(["Identificador", "Producto", "Parecido", "Estado", "Actualizado"], [[f["slug"], f["nombre"], f"{n * 100:.0f} %", f["estado"], f["actualizado"]] for f, n in lista]))


def c_lista(a):
    todas = [f for f in fichas.todas() if not a.estado or f["estado"] == a.estado]
    if not todas:
        print("El registro está vacío." if not a.estado else f"No hay productos en estado «{a.estado}».")
        return
    con = sorted(((f, puntuacion.puntuar(f)) for f in todas), key=lambda t: -t[1]["puntos"])
    print(comun.tabla(["Identificador", "Producto", "Estado", "Veredicto", "Puntos", "Confianza", "Actualizado"],
                      [[f["slug"], f["nombre"], f["estado"], p["veredicto"]["decision"], comun.numero(p["puntos"], 0), p["confianza"], f["actualizado"]] for f, p in con]))


def c_ver(a):
    f = fichas.cargar(a.producto)
    p = puntuacion.puntuar(f, a.mercado)
    n = f.get("narrativa", {})
    print(f"{_resumen(f, p)}\nIdentificador: {f['slug']} · Estado: {f['estado']} · Mercado objetivo: {f['mercado_objetivo']} · Actualizada: {f['actualizado']}")
    print("Buscado como: " + (", ".join(f"{k} «{v}»" for k, v in f["terminos"].items()) or "sin términos por país"))
    print(f"Evidencias: {len(f['evidencias'])} · Series: {', '.join(s['mercado'] for s in f['series']) or 'ninguna'} · Competidores: {len(f['competidores'])} · "
          f"Proveedores: {len(f['proveedores'])} ({sum(map(fichas.proveedor_verificado, f['proveedores']))} comprobados) · Requisitos legales: {len(f['cumplimiento'])}")
    print("Textos pendientes: " + (", ".join(k for k in fichas.NARRATIVA if not n.get(k)) or "ninguno"))
    if p["faltan"]:
        print("\nSeñales que faltan:\n" + "\n".join(f"- {x['senal']}: {x['nombre']} (hasta {comun.numero(x['puntos'], 1)} puntos, {x['comando']})" for x in p["faltan"]))


def c_senales(a):
    print("Señales que se anotan a mano en «evidencias». El resto las calcula el sistema.\n")
    for n, s in fichas.senales().items():
        if s["origen"] == "evidencia":
            extra = "; ".join(f"{k} = {v}" for k, v in s["rubrica"].items()) if "rubrica" in s else s["unidad"]
            print(f"- {n}: {s['nombre']}. {extra}")
    print(f"- nota: texto libre, en «texto»\n\nApartados de «narrativa»: {', '.join(fichas.NARRATIVA)}\nSupuestos de «finanzas»: {', '.join(finanzas.CAMPOS)}")


def c_anotar(a):
    ruta = Path(a.archivo)
    f = fichas.anotar(a.producto, comun.leer_json(ruta))
    if ruta.resolve().parent == (comun.dir_datos() / ".tmp").resolve():
        ruta.unlink(missing_ok=True)
    print(f"Guardado en {f['slug']}. " + _resumen(f, puntuacion.puntuar(f)))


def _precio_necesario(mercado: str, cambios: dict) -> None:
    """Filtro rápido: con el coste basta para saber a cuánto habría que venderlo."""
    fuera = mercados.importacion(mercado, {})
    dentro = "la UE" if mercado in mercados.UE else mercados.pais(mercado)["nombre"]
    casos = {"La que habéis puesto": {}} if "arancel_fijo" in cambios else {f"No: sale de {dentro}": {"arancel_fijo": 0, "arancel_pct": 0}, "Sí: sale de China": {}}
    tabla = finanzas.tabla_precios({n: finanzas.precios_necesarios(None, mercado, {**fuera, **x, **cambios}) for n, x in casos.items()})
    print(f"## ¿A cuánto hay que venderlo en {mercados.pais(mercado)['nombre']}?\n\n{tabla}\n\n"
          "Comparadlo con lo que cobran en Google Shopping por el mismo producto. Si ni los más caros llegan, no deja dinero salvo con un pack o una versión mejor.\n"
          "El CPA es una referencia del sector, no vuestro.")


def c_rentabilidad(a):
    cambios = _cambios(a.poner)
    if not a.producto:
        mercado = a.mercado or "ES"
        if "precio_venta" not in cambios:
            return _precio_necesario(mercado, cambios)
        analisis = finanzas.analizar(None, mercado, {**mercados.importacion(mercado, {}), **cambios})  # sin saber de dónde sale, se cuenta con la aduana
    else:
        f = fichas.cargar(a.producto)
        mercado = a.mercado or f["mercado_objetivo"]
        if cambios and not a.simular:
            dia = comun.hoy().isoformat()
            f = fichas.anotar(f["slug"], {"finanzas": {mercado: {"supuestos": {k: {"valor": v, "tipo": "hipotesis", "fuente": "", "nota": "Valor puesto por vosotros", "fecha": dia} for k, v in cambios.items()}}}})
            cambios = {}
        analisis = finanzas.analizar(f, mercado, cambios)
    print(f"## Rentabilidad en {mercados.pais(analisis['mercado'])['nombre']}\n\n{finanzas.conclusion(analisis)}\n\n{finanzas.tabla_pedido(analisis)}\n\n### Objetivos\n\n{finanzas.tabla_objetivos(analisis)}\n\n### Al mes\n\n{finanzas.tabla_mensual(analisis)}\n\n### Supuestos\n\n{finanzas.tabla_supuestos(analisis)}")
    if a.producto and not cambios:
        ruta, _ = exportar.libro_finanzas(f, mercado)
        print(f"\nExcel editable: {_relativa(ruta)}")
    elif a.producto:
        print("\nEs una simulación: no se ha guardado nada.")


def c_puntuar(a):
    f = fichas.cargar(a.producto)
    with comun.cerrojo(fichas.ruta(f["slug"])):
        f = comun.leer_json(fichas.ruta(f["slug"]))
        p = puntuacion.puntuar(f, a.mercado)
        puntuacion.registrar(f, p)
        fichas.guardar(f)
    print(f"## {f['nombre']} en {mercados.pais(p['mercado'])['nombre']}\n\n{puntuacion.texto(p, not a.breve)}")


def c_mercados(a):
    if a.actualizar:
        mercados.actualizar()
        print("Indicadores oficiales actualizados.\n")
    if a.producto:
        filas = mercados.comparar(fichas.cargar(a.producto))
        print("\n".join(f"- **{p}:** {r}." for p, r in mercados.respuestas(filas)) + "\n\n" + mercados.tabla(filas))
    elif not a.actualizar:
        raise ErrorDropship("Indica un producto, o usa --actualizar para renovar los indicadores oficiales.")


def c_divisas(a):
    print(comun.tabla(["Moneda", "Unidades por 1 €", "Origen"], [[m, comun.numero(mercados.cambio(m)["valor"], 4), mercados.cambio(m)["nota"]] for m in ("USD", "GBP", "CAD", "AUD", "CNY")]))


def c_plan(a):
    f = fichas.cargar(a.producto)
    v = puntuacion.puntuar(f, a.mercado)["veredicto"]
    p = plan.crear(f, a.mercado)
    print(f"## Plan de test de {f['nombre']}\n")
    if v["decision"] != "TESTEAR":
        print(f"**Atención: el veredicto actual es {v['decision']}.** {' '.join(v['motivos'])} No lancéis el test hasta resolverlo.\n")
    print(plan.texto(p, f))


def c_resultado(a):
    f = fichas.cargar(a.producto)
    datos = {k: getattr(a, k) for k in ("gasto", "ventas", "ingresos", "clics", "impresiones", "carritos", "plataforma", "inicio", "mercado")}
    with comun.cerrojo(fichas.ruta(f["slug"])):
        f = comun.leer_json(fichas.ruta(f["slug"]))
        r = plan.evaluar(f, datos)
        if not a.simular:
            plan.registrar(f, r)
            fichas.guardar(f)
    print(plan.texto_resultado(r) + ("\n\nEs una simulación: no se ha guardado nada." if a.simular else f"\n\nGuardado. Estado del producto: {f['estado'].replace('_', ' ')}."))


def c_informe(a):
    f = fichas.cargar(a.producto)
    with comun.cerrojo(fichas.ruta(f["slug"])):
        f = comun.leer_json(fichas.ruta(f["slug"]))
        p = puntuacion.puntuar(f, a.mercado)
        puntuacion.registrar(f, p)
        fichas.guardar(f)
    carpeta = fichas.ruta(f["slug"]).parent
    ruta = comun.escribir_texto(carpeta / ("informe.md" if p["mercado"] == f["mercado_objetivo"] else f"informe-{p['mercado']}.md"), informe.crear(f, a.mercado))
    print(f"{_resumen(f, p)}\nInforme: {_relativa(ruta)}")
    if p["finanzas"]:
        print(f"Excel: {_relativa(exportar.libro_finanzas(f, p['mercado'])[0])}")


def c_exportar(a):
    if a.producto:
        print(_relativa(exportar.libro_finanzas(fichas.cargar(a.producto), a.mercado)[0]))
    else:
        print("\n".join(map(_relativa, exportar.registro(fichas.todas()))))


def c_tienda(a):
    print("\n\n".join(tienda.texto(tienda.leer(u, a.max)) for u in a.url))


def c_semanal(a):
    semana, texto = semanal.crear(fichas.todas())
    ruta = comun.escribir_texto(comun.dir_datos() / "semanales" / f"{semana}.md", texto)
    print(texto + f"\nGuardado en {_relativa(ruta)}")


def analizador() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m dropship", description="Motor de DROPSHIP INTELLIGENCE.")
    s = p.add_subparsers(dest="comando", required=True, metavar="comando")

    def alta(nombre, funcion, ayuda):
        x = s.add_parser(nombre, help=ayuda, description=ayuda)
        x.set_defaults(funcion=funcion)
        return x
    pais = lambda x: x.add_argument("--mercado", choices=MERCADOS, help="país; por defecto, el mercado objetivo del producto")
    alta("doctor", c_doctor, "comprueba que todo está instalado y bien configurado")
    x = alta("nuevo", c_nuevo, "crea la ficha de un producto, si no está repetido")
    x.add_argument("nombre"); x.add_argument("--alias", action="append", help="otro nombre del producto; se puede repetir"); x.add_argument("--categoria")
    x.add_argument("--mercado", choices=MERCADOS, default="ES"); x.add_argument("--forzar", action="store_true", help="crearla aunque se parezca a otra")
    alta("buscar", c_buscar, "busca productos parecidos en el registro").add_argument("texto")
    alta("lista", c_lista, "lista los productos con su nota").add_argument("--estado", choices=fichas.ESTADOS)
    x = alta("ver", c_ver, "resume una ficha y qué datos le faltan"); x.add_argument("producto"); pais(x)
    alta("senales", c_senales, "lista las señales y campos que se pueden anotar")
    x = alta("anotar", c_anotar, "valida y guarda datos de un archivo JSON en la ficha"); x.add_argument("producto"); x.add_argument("archivo")
    x = alta("rentabilidad", c_rentabilidad, "calcula beneficio, CPA y ROAS"); x.add_argument("producto", nargs="?"); pais(x)
    x.add_argument("--poner", nargs="+", metavar="campo=valor", help="cambia supuestos, por ejemplo precio_venta=39,90"); x.add_argument("--simular", action="store_true", help="no guardar los cambios")
    x = alta("puntuar", c_puntuar, "calcula la nota, la confianza y el veredicto"); x.add_argument("producto"); pais(x); x.add_argument("--breve", action="store_true")
    x = alta("mercados", c_mercados, "compara los diez países para un producto"); x.add_argument("producto", nargs="?"); x.add_argument("--actualizar", action="store_true", help="renueva los indicadores oficiales")
    alta("divisas", c_divisas, "cambio de moneda del Banco Central Europeo")
    x = alta("plan-test", c_plan, "diseña el test publicitario"); x.add_argument("producto"); pais(x)
    x = alta("resultado-test", c_resultado, "lee los resultados de un test y dice si parar, seguir o escalar"); x.add_argument("producto"); pais(x)
    numero = lambda t: _valor("valor", t)
    x.add_argument("--gasto", type=numero, required=True, help="gasto total que muestra el panel de anuncios, en euros"); x.add_argument("--ventas", type=numero, required=True)
    for k, h in (("ingresos", "ventas cobradas con IVA, en la moneda del país"), ("clics", None), ("impresiones", None), ("carritos", "veces que se añadió al carrito")):
        x.add_argument(f"--{k}", type=numero, help=h)
    x.add_argument("--plataforma", default="Meta"); x.add_argument("--inicio", help="fecha de inicio, AAAA-MM-DD"); x.add_argument("--simular", action="store_true", help="no guardar")
    x = alta("informe", c_informe, "escribe el informe completo y el Excel"); x.add_argument("producto"); pais(x)
    x = alta("exportar", c_exportar, "exporta el registro a Excel y CSV"); x.add_argument("producto", nargs="?"); pais(x)
    x = alta("tienda", c_tienda, "lee el catálogo público de una tienda"); x.add_argument("url", nargs="+"); x.add_argument("--max", type=int, default=6, help="fichas que se abren")
    alta("semanal", c_semanal, "genera el informe de la semana")
    return p


def main(argumentos=None) -> int:
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    a = analizador().parse_args(argumentos)
    try:
        return a.funcion(a) or 0
    except ErrorDropship as e:
        print(f"No se ha podido completar: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
