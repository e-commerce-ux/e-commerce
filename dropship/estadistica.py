"""Estadística para decidir con pocas ventas. Solo usa la biblioteca estándar.

Las ventas de un test se tratan como sucesos de Poisson: con muy pocas, el CPA observado engaña.
"""
from __future__ import annotations

import math


def poisson_acumulada(k: int, media: float) -> float:
    """Probabilidad de ver k ventas o menos si se esperan `media`."""
    if k < 0:
        return 0.0
    termino = total = math.exp(-media)
    for i in range(1, k + 1):
        termino *= media / i
        total += termino
    return min(total, 1.0)


def _busca(funcion, bajo: float, alto: float) -> float:
    for _ in range(200):
        medio = (bajo + alto) / 2
        if funcion(medio) > 0:
            bajo = medio
        else:
            alto = medio
    return (bajo + alto) / 2


def intervalo_cpa(gasto: float, ventas: int, confianza: float = 0.8) -> tuple[float, float | None]:
    """Entre qué valores está el CPA verdadero. El extremo alto es None si no hubo ventas."""
    cola = (1 - confianza) / 2
    techo = _busca(lambda m: poisson_acumulada(ventas, m) - cola, 0, ventas * 3 + 30)
    if ventas == 0:
        return gasto / techo, None
    suelo = _busca(lambda m: cola - (1 - poisson_acumulada(ventas - 1, m)), 0, ventas + 1)
    return gasto / techo, gasto / suelo


def gamma_acumulada(a: float, x: float) -> float:
    """Función gamma incompleta regularizada P(a, x)."""
    if x <= 0:
        return 0.0
    base = math.exp(-x + a * math.log(x) - math.lgamma(a))
    if x < a + 1:
        termino = total = 1 / a
        n = a
        while abs(termino) > abs(total) * 1e-14:
            n += 1
            termino *= x / n
            total += termino
        return total * base
    b = x + 1 - a
    c, d = 1e300, 1 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        paso = d * c
        h *= paso
        if abs(paso - 1) < 1e-14:
            break
    return 1 - base * h


def prob_cpa_menor(gasto: float, ventas: int, limite: float) -> float:
    """Probabilidad de que el CPA verdadero sea menor que `limite`, vistas las ventas."""
    if gasto <= 0 or limite <= 0:
        return 0.0
    return 1 - gamma_acumulada(ventas + 0.5, gasto / limite)
