---
name: suppliers
description: Busca y compara proveedores reales para un producto (AliExpress, Alibaba, CJdropshipping, Zendrop, AutoDS, DSers, fabricantes y mayoristas europeos) con enlace directo, precio, envío, plazo, pedido mínimo, almacén, existencias, marca propia y responsable legal en la UE. Úsala siempre que pregunten dónde comprar algo, quién lo fabrica, cuánto cuesta, si hay stock en España o Europa, o si un proveedor es de fiar.
argument-hint: "<producto> [país de entrega]"
---

# Buscar proveedores

Petición: $ARGUMENTS

El proveedor decide el margen, el plazo y la mitad de las reclamaciones. Un precio bonito sin envío, sin existencias o sin responsable en la UE no es una opción.

## Antes de empezar

- Lee `metodo/fuentes.md` y `metodo/evidencia.md` si no los has leído en esta conversación.
- El producto necesita ficha. `python -m dropship ver <producto>` dice qué hay ya.

## 1. Dónde mirar, por este orden

1. **AliExpress con almacén en España o la UE** (`shipFromCountry=ES`). Llega en días y no paga arancel. Suele haber pocas unidades: comprueba `stock`. El filtro deja pasar productos que salen de fuera: manda lo que diga la ficha.
2. **AliExpress desde China**, ordenado por pedidos. Más barato en apariencia: súmale arancel, gestión y dos semanas de espera.
3. **Mayoristas europeos**, con WebSearch: «dropshipping <producto> mayorista España», «Großhandel», «grossiste». BigBuy enseña precios al registrarse, y el registro lo hacen los socios.
4. **Alibaba y fabricantes**, solo si envían pedidos sueltos al cliente. Los socios no compran stock: un proveedor con pedido mínimo se anota como descartado, con ese motivo. Suele pedir verificación; la resuelve un socio.
5. **CJdropshipping, Zendrop, AutoDS, DSers**: agentes y herramientas con cuenta propia. Di qué ofrecen y qué cuestan según su página oficial con la fecha, y no des un precio de producto que no hayas visto.

Busca con los nombres reales del producto, en español y en inglés.

## 2. Comprobar cada uno

Abre la ficha con `aliexpress-ficha.js` y lee sus `avisos`. Comprueba:

- Que es **el mismo producto**: medidas, material y piezas, no solo la foto.
- **Precio con envío para una unidad.** Si la página solo dice «gratis desde 10 €», el envío de un pedido suelto no se conoce: `envio` queda en `null` y se explica. Para calcular, usa una hipótesis en `finanzas`.
- **Plazo** y desde dónde sale. Por encima de 25 días, casi nadie espera sin reclamar.
- **Existencias** de la opción que se vendería, no del total. Con menos de 20 unidades no hay ni para un test, y el sistema no lo cuenta como proveedor disponible.
- **Fabricante y responsable en la UE.** Si salen, el requisito legal se puede anotar como `resuelto` con sus nombres. Si no, queda `pendiente` y bloqueante.
- **Opiniones y ventas**: AliExpress mezcla las de artículos parecidos de otros vendedores. Con `solo_este_vendedor: true` las cifras son suyas, y `total_con_similares` es la suma de todos: en `pedidos` va la propia. Lee las opiniones malas: dicen lo que os reclamarán a vosotros.

## 3. Guardar

Anota tres proveedores o más. Si solo hay dos buenos, anota dos y dilo. Los que falles por un motivo claro se guardan con `"descartado": true` y el motivo en `riesgos`, para no volver a mirarlos.

`almacen` es desde dónde sale el paquete, y decide la aduana; `origen`, dónde se fabrica. En `envia_a` van solo los países para los que se ha visto el envío. Dos artículos del mismo vendedor cuentan como un proveedor.

Que la ficha no diga nada sobre marca o packaging es `desconocido`, no `no`.

Después, `python -m dropship ver <producto>` muestra el orden con el coste ya entregado, que es la cifra que importa.

## 4. Responder

- La mejor opción para **probar** (rapidez y sin mínimo) y la mejor para **crecer** (precio, marca y existencias). Rara vez es la misma.
- Tabla con enlace, coste entregado, plazo, almacén, existencias, valoración y responsable en la UE.
- Riesgos de cada uno, sin suavizar.
- El siguiente paso, que casi siempre es pedir una muestra. La pide un socio: no se compra nada desde aquí.

Si falta información, ofrece el mensaje al proveedor del punto 6 de `metodo/cumplimiento.md`, adaptado. Lo envían ellos.
