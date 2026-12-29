---
name: analyze
description: Investigación completa de un producto para dropshipping. Reúne demanda, países, competidores, anuncios, proveedores, rentabilidad y requisitos legales, le pone nota de 0 a 100 con nivel de confianza y termina en TESTEAR, INVESTIGAR MÁS o DESCARTAR con un informe y un Excel. Úsala siempre que los socios pregunten si un producto merece la pena, si vendería, o pidan analizarlo, validarlo o estudiarlo, aunque solo peguen un enlace de AliExpress o de un anuncio.
argument-hint: "<producto o enlace>"
---

# Analizar un producto

Petición: $ARGUMENTS

El resultado es una decisión con motivos, no un resumen de internet. Descartar a tiempo un mal producto es tan útil como encontrar uno bueno.

## Antes de empezar

1. Lee `metodo/fuentes.md`, `metodo/evidencia.md` y `metodo/cumplimiento.md` si no los has leído en esta conversación.
2. `python -m dropship buscar "<producto>"`. Si ya existe, continúa esa ficha: `python -m dropship ver <producto>` dice qué falta, y solo se busca eso.
3. Si no existe: `python -m dropship nuevo "<nombre>" --alias "<otro nombre>" --categoria "<categoría>"`.

Si dan un enlace, ábrelo primero para saber exactamente qué producto es. Dos productos parecidos pueden tener precios y competencia muy distintos.

## 1. Cribado: diez minutos antes de gastar una hora

1. **Google Shopping** en el país objetivo. Apunta el precio central de productos comparables, las marcas conocidas que aparecen, a cuánto lo vende Amazon, cuántas tiendas pagan anuncios (`anunciantes_google`) y **cómo lo llaman**. Usa esos nombres en todo lo demás.
2. **AliExpress**, listado y ficha del mejor candidato: coste, envío, plazo, almacén, existencias.
3. **Cuenta rápida**: `python -m dropship rentabilidad --mercado ES --poner coste_producto=… transporte=…` dice a cuánto habría que venderlo.

Si ni las tiendas más caras llegan a «No perder dinero, con publicidad barata», prueba lo que lo cambiaría: un pack, una versión mejor o un proveedor en la UE. Si aun así no sale, **para aquí**: guarda lo encontrado, puntúa, haz el informe y explica qué tendría que ser verdad para que funcionara. No sigas gastando en un producto que no puede dar dinero, salvo que los socios pidan el estudio entero.

## 2. Investigación completa

Sigue las instrucciones de cada comando y guarda al terminar cada uno. Así el siguiente parte de lo anterior, y si se corta la sesión no se pierde nada.

1. `/markets`: los diez países.
2. `/competitors`: tiendas, precios, anuncios y su alcance real.
3. `/suppliers`: tres opciones o más, con almacén en Europa si existe.
4. `/profit`: costes comprobados y escenarios.

Hazlo en orden y en esta misma conversación. Repartirlo entre varios agentes en paralelo es más rápido, pero gasta mucho más del límite de uso: solo si los socios piden velocidad. En ese caso, cada agente usa su propia pestaña y guarda con `python -m dropship anotar`.

## 3. Lo que ningún extractor da

- **Requisitos legales**: recorre la lista de `metodo/cumplimiento.md` y anota cada punto con su estado.
- **Valoraciones de 0 a 1** (`demostrable_en_video`, `hueco_de_marca`, `potencial_marca`, `problema_sin_resolver`): con el motivo escrito. En la duda, la nota baja. Para las quejas de compradores usa la skill `customer-research`.
- **Narrativa**: problema, oportunidad, público, diferenciación, ángulos, creatividades, estrategia, riesgos y razonamiento. Es lo que leerán los socios: frases claras, sin inglés innecesario, y que no afirmen nada que la ficha no sostenga. Busca activamente el motivo por el que **no** funcionaría y ponlo en riesgos.

## 4. Decisión

```
python -m dropship puntuar <producto>
python -m dropship informe <producto>
python -m dropship exportar
```

La nota la pone el sistema con lo que hay en la ficha. No la ajustes a mano ni cambies valoraciones para que salga lo que apetece. Si el resultado te parece injusto, dilo y explica qué dato lo cambiaría.

Si la decisión es TESTEAR, completa el plan con `/test-plan`.

## 5. Responder

Empieza por el veredicto en una frase. Después, en pocas líneas:

- Los tres datos que más pesan, con su enlace.
- Cuánto se puede pagar por venta y cuánto costará previsiblemente.
- El mayor riesgo.
- Qué hacer ahora, en un solo paso.
- Qué no se ha podido comprobar y por qué.

Enlaza `informe.md` y `finanzas.xlsx`. Deja claro que un producto que merece un test no es un producto que ya ha demostrado venderse: eso solo lo dirán vuestras ventas.
