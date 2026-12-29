# La tienda en Shopify

La tienda parte del tema **Brio**. Trabajamos en una copia sin publicar llamada **Fresh Clean (Brio)**. El Brio original no se ha tocado.

- `brio/`: los archivos de la copia que llevan nuestros colores, textos e imágenes (portada, producto, preguntas, cabecera, pie y ajustes).
- `pages/`: los textos de las páginas. En Shopify están creadas y ocultas. "Contacto" ya existía y sigue visible, con la dirección `/pages/contact`.
- `theme/`: un tema anterior hecho desde cero. **Ya no se usa**; queda como referencia.

En la copia también se cambió "Agregar" por "Añadir" en los textos en español. Ese archivo es de Brio y no se guarda aquí porque el repositorio es público.

Si alguien cambia algo desde el editor de Shopify, estos archivos no se actualizan solos.

## Packs con precio

La página de producto muestra cada pack con foto, precio y ahorro. Lee los datos del producto, así que si cambiáis un precio en Shopify la tarjeta se actualiza sola. El ahorro se calcula contra comprar las mismas escobas por separado.

Está hecho dentro del archivo `blocks/product-variants.liquid` de la copia. En `brio/fragmentos/packs.liquid` guardamos la parte que añadimos: si se actualiza Brio, hay que volver a ponerla.

## Valoraciones y reseñas

Hay dos cosas distintas y nunca se mezclan:

- **Opiniones del proveedor.** Nota, total y reparto por estrellas, con su origen y fecha. No son de clientes nuestros, y la página lo dice.
- **Opiniones de clientes de Fresh Clean.** Aún no hay. Cuando una app de reseñas publique las primeras, las estrellas de arriba pasarán a mostrar las nuestras.

### Dónde está cada cosa (copia "Fresh Clean (Brio)")

| Archivo del tema | Para qué sirve |
|---|---|
| `snippets/fc-datos-opiniones.liquid` | Único sitio donde se cambian los números del proveedor |
| `blocks/fc-valoracion.liquid` | Estrellas bajo el título y resumen junto al botón |
| `sections/fc-opiniones.liquid` | Sección de opiniones, con filtros por estrellas |

Hay copia de los tres en `brio/fragmentos/`.

### Añadir a mano una opinión de un cliente

1. Editor del tema > Página de producto > Opiniones Fresh Clean > Añadir bloque.
2. Copia la opinión tal como la escribió, con sus estrellas y su fecha.
3. Marca "He comprobado el pedido" solo si lo has buscado en Shopify.
4. Si le regalasteis la escoba, marca "Recibió el producto gratis".
5. Sube la foto solo con permiso. Sin la casilla de permiso, no se muestra.

Las repetidas, las que no tienen texto y las que no tienen estrellas no salen. La media se calcula sola. Las añadidas a mano cuentan en la sección, pero no en las estrellas de arriba: esas necesitan la app.

### Normas

- La ley obliga a explicar si se comprueban las opiniones y cómo se gestionan (art. 20.4 de la Ley de Consumidores, BOE, consultado el 29-12-2026). Está en "Cómo gestionamos las opiniones". **Hay que cumplir lo que dice ahí.**
- La misma norma pide que la opinión sea de una compra o un uso de los 30 días anteriores. Conviene pedirla pronto.
- No se copian textos, fotos ni vídeos de otras tiendas sin permiso.
