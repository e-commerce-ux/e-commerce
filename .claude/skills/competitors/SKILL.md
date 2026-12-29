---
name: competitors
description: Encuentra las tiendas que ya venden un producto y analiza su precio, propuesta, ofertas, venta adicional y anuncios de Meta, con los días que llevan activos y las personas que han alcanzado de verdad. Úsala siempre que pregunten quién vende algo, cómo lo anuncian otros, a qué precio, qué ángulos o creatividades usan, o cómo diferenciarse, y también cuando peguen el enlace de una tienda o de un anuncio.
argument-hint: "<producto, tienda o enlace> [país]"
---

# Analizar competidores

Petición: $ARGUMENTS

Sirve para dos cosas: saber a qué precio y con qué argumentos se está vendiendo, y encontrar lo que nadie está haciendo bien. No sirve para saber cuánto ganan: eso no es público y no se inventa.

## Antes de empezar

- Lee `metodo/fuentes.md` y `metodo/evidencia.md` si no los has leído en esta conversación.
- El producto necesita ficha. `python -m dropship ver <producto>` dice qué hay ya.

## 1. Encontrarlos

1. **Google Shopping** en el país: tiendas, precios y marcas. Es donde se ve la competencia que no se anuncia en Meta. `anunciantes` da las tiendas que pagan por salir, con el enlace directo a su producto: anota cuántas son en `anunciantes_google`.
2. **Biblioteca de Meta** con dos o tres nombres del producto y `filtro`, para no contar anuncios de otra cosa. Lee los textos antes de aceptar uno.
3. **WebSearch** para tiendas especializadas que no salgan en los otros dos.

Busca cinco o más, y mezcla tipos: una marca conocida, un gran comercio y tiendas pequeñas que vivan de anuncios. Estas últimas son las que hacen lo mismo que queréis hacer vosotros.

## 2. Leer cada tienda

`python -m dropship tienda <url del producto>` da precio, precio tachado, packs, herramientas y píxeles. Pon la dirección del producto, no la portada. Las tiendas que no lo permiten en su `robots.txt` se miran a mano en el navegador.

Abre la página y confirma que es el mismo producto: una escoba de cerdas con recogedor no es competencia directa de una de silicona, aunque el anuncio diga «escoba mágica». Las alternativas que resuelven lo mismo se guardan también, con `"otro_producto": true`: salen en el informe, pero no cuentan en precios ni en demanda. Tampoco las sumes en `anunciantes_activos`.

Mira además lo que un programa no ve: qué prometen en la primera línea, qué objeción responden, cómo empujan a comprar más de uno, qué garantía dan, y qué les falta.

## 3. Medir los anuncios

Para los tres anuncios más antiguos y con más versiones, abre su detalle con `meta-detalle.js`: personas alcanzadas en la UE, edad y sexo. Es lo que más información da: un anuncio de 13 días con 70.000 personas dice más que uno de 100 días con 119. La edad y el sexo reales sirven además para el público del test.

- **Muchos días y mucho alcance**: alguien lleva tiempo pagando por enseñarlo. Es la mejor pista pública que hay.
- **Muchos días y casi nadie alcanzado**: no significa nada. No lo cuentes en `anuncios_30_dias`.

Anota `anunciantes_activos` y `anuncios_30_dias` del país con los números ya filtrados, y en la nota cuántos anuncios leíste en total.

Comprueba también si el dominio se anuncia en Google (`metodo/fuentes.md`).

## 4. Guardar

Un registro por tienda en `competidores`, con su URL. Resume los ángulos y las creatividades con tus palabras: qué enseñan en los tres primeros segundos, qué prometen, qué problema tocan. No copies sus textos ni descargues sus fotos o vídeos: son suyos, y usarlos puede costar la cuenta publicitaria.

Con lo aprendido, valora `hueco_de_marca` (0 si marcas conocidas o Amazon lo venden mucho más barato, 1 si no hay ninguna de referencia) y explica por qué.

## 5. Responder

- Rango de precios y dónde encajaríais.
- Los dos o tres argumentos que más se repiten, y cuál no usa nadie.
- Qué ofertas y ventas adicionales funcionan como norma en este producto.
- Tabla con tienda, país, precio, anuncios, días y alcance, con enlaces.
- Lo que no se ha podido comprobar.

Para estudiar a fondo el recorrido de compra de un competidor, míralo hasta el carrito y para ahí: no dejes datos ni hagas pedidos.
