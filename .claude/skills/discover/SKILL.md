---
name: discover
description: Descubre productos con potencial para vender online usando datos reales de AliExpress, anuncios de Meta, Google Trends, Google Shopping y tiendas de la competencia, y los deja puntuados en el registro sin repetir ninguno. Úsala siempre que los socios pidan ideas, nichos o productos ganadores, emergentes, virales o en tendencia ("qué podemos vender", "búscame productos", "qué funciona en Alemania y aquí todavía no"), aunque no escriban el comando.
argument-hint: "[cuántos] [país o nicho]"
---

# Descubrir productos

Petición: $ARGUMENTS

Si no dan número, busca 10. Si no dan país, España. Si dan un nicho, no te salgas de él.

El objetivo no es una lista larga, sino encontrar los pocos con los que se puede ganar dinero. Casi todas las ideas mueren por margen o porque una marca conocida ya lo vende barato, y eso se ve en dos minutos. Por eso el filtro barato va antes que la investigación.

## Antes de empezar

1. Lee `metodo/fuentes.md` y `metodo/evidencia.md` si no los has leído en esta conversación.
2. `python -m dropship lista`: qué hay ya en el registro.
3. Si piden más de 10, trabaja en tandas de 5 y guarda cada tanda. Así no se pierde nada si se corta la sesión.

## 1. Reunir candidatos

Junta entre dos y tres veces los que pidan, por al menos tres vías distintas. Cada vía ve solo una parte del mercado.

- **Anuncios que aguantan.** En la biblioteca de Meta busca palabras de venta, no de producto: «envío gratis 50%», «pago contra reembolso» en España; «50% off free shipping» en Reino Unido y EE. UU.; «versandkostenfrei 50%» en Alemania; «livraison gratuite -50%» en Francia. Usa la dirección «PARA DESCUBRIR» de la cabecera de `meta-anuncios.js`, que enseña primero los que llevan tiempo y ve más gente. Quédate con los que llevan 30 días o más, tienen varias versiones y no están marcados con pocas impresiones.
- **Lo que funciona fuera y aquí no.** Coge esos anunciantes de EE. UU., Reino Unido o Alemania y busca el mismo producto en España. Cero anunciantes en Meta no basta para hablar de hueco: mira también en Google Shopping cuántas tiendas pagan anuncios (`anunciantes`) y a cuánto lo vende Amazon (`mas_baratas`).
- **Más vendidos de AliExpress.** Recorre categorías por número de pedidos. Interesan los que cuestan 8 € o más: los muy baratos no dejan margen para pagar publicidad.
- **Búsquedas que suben.** Google Trends con palabras de categoría («organizador», «mascotas», «jardín»), mirando `en_alza`.
- **Novedades de la competencia.** `python -m dropship tienda <dominio>` con las tiendas que salgan en los anuncios.
- **Lo que pueden aportar los socios.** TikTok Creative Center con su sesión, o la lista de más vendidos de Amazon pegada. Ofrécelo; no esperes por ello.

No busques solo lo viral. Interesan también productos con demanda estable, los que resuelven una molestia concreta, los que dan para una marca con accesorios o recompra, y los que se entienden en un vídeo de cinco segundos.

## 2. Filtro rápido

Descarta un candidato en cuanto falle uno:

1. **Ya está en el registro**: `python -m dropship buscar "<nombre>"`.
2. **Categoría complicada** o copia de una marca: punto 1 de `metodo/cumplimiento.md`.
3. **No salen las cuentas.** Con el coste de AliExpress, el programa dice a cuánto habría que venderlo, con aduana y sin ella:
   `python -m dropship rentabilidad --mercado ES --poner coste_producto=… transporte=…`
   Compáralo con lo que cobran en Google Shopping (con `filtro`, para no mezclar productos):
   - Ni las tiendas más caras llegan a «No perder dinero, con publicidad barata»: fuera.
   - Solo llegan las caras: pasa únicamente si hay un motivo para cobrar eso, como un pack, la personalización o una versión claramente mejor.
   - El precio central ya llega: es de los buenos.
4. **Nadie lo envía suelto al cliente.** Los socios no compran stock: si solo hay proveedores con pedido mínimo, o el envío de una unidad se come el margen, fuera. Si el envío suelto no se ve, queda como dato pendiente, no como válido.
5. **Marcas conocidas o Amazon lo venden mucho más barato** y sin hueco claro.
6. **Moda que ya cayó**: pico en Trends y bajada.

Antes de dar por bueno el precio de un anunciante, compruébalo en su página con `python -m dropship tienda <url del producto>`.

Los que caen aquí también se guardan, para no volver a encontrarlos la próxima vez. Crea la ficha y anota `{"estado": "descartado", "motivo_descarte": "Margen: a 29,95 € quedan 3 € para pagar cada venta."}`. El motivo es obligatorio, sale en la lista, el Excel y el informe semanal, y conviene que diga qué tendría que cambiar para volver a mirarlo. Con `"estado": "idea"` el producto vuelve a la lista. Los que ni siquiera llegaste a mirar no se guardan.

## 3. Ficha de los que pasan

Para cada uno, `python -m dropship nuevo "<nombre>" --alias "<otro nombre>" --categoria "<categoría>"` y anota lo que ya tienes: descripción, términos, precio de mercado, un competidor con precio, un proveedor con precio y envío, la serie de Trends, los anunciantes del país (`anunciantes_activos` en Meta y `anunciantes_google`), las valoraciones de 0 a 1 con su motivo, y los requisitos legales que veas.

Después, `python -m dropship puntuar <producto> --breve`.

Esto es una primera criba, no una investigación. La confianza saldrá baja, y es correcto que el veredicto sea INVESTIGAR MÁS.

## 4. Entregar

Ordena por puntos y enseña una tabla: producto, qué resuelve, puntos y confianza, cuánto se puede pagar por venta, país, y qué falta por saber. Enlaza la fuente principal de cada uno.

Di también cuántos has mirado, cuántos has descartado y por qué motivos. Si pasan menos de los pedidos, entrega esos y dilo: rellenar con productos flojos les cuesta dinero de verdad.

Termina recomendando de uno a tres para `/analyze`, y actualiza el Excel con `python -m dropship exportar`.
