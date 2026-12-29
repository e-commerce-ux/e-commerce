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

Hay dos cosas distintas:

- **Opiniones del proveedor.** Nota, total y reparto por estrellas, con su origen y fecha. No son de clientes nuestros, y la página lo dice.
- **Opiniones de clientes de Fresh Clean.** Aún no hay. Cuando una app de reseñas publique las primeras, las estrellas de arriba pasarán a mostrar las nuestras.

### Dónde está cada cosa (copia "Fresh Clean (Brio)")

| Archivo del tema | Para qué sirve |
|---|---|
| `snippets/fc-datos-opiniones.liquid` | Único sitio donde se cambian los números del proveedor |
| `blocks/fc-valoracion.liquid` | Estrellas bajo el título y resumen junto al botón |
| `sections/fc-opiniones.liquid` | Sección de opiniones: pestañas, filtro por estrellas y tarjetas con foto |

Hay copia de los tres en `brio/fragmentos/`.

### Cómo se ve la sección

- Dos pestañas: "Clientes de Fresh Clean" y "Tienda del proveedor". Mientras no haya opiniones propias, se abre primero la del proveedor, que indica su origen y que no son clientes nuestros.
- En la de clientes, al pulsar la nota media se abre el reparto por estrellas, y cada fila sirve de filtro.
- Dos ajustes en el editor del tema: el enlace del botón "Escribir una opinión" (si está vacío, el botón no sale) y el nombre de la plataforma del proveedor. Este nombre se escribe solo en Shopify, no aquí, porque el repositorio es público.

**Pendiente:** el diseño del 29-12-2026 con pestañas está en `brio/fragmentos/fc-opiniones.liquid`, pero falta copiarlo en `sections/fc-opiniones.liquid` de la copia de Shopify.

### Añadir a mano una opinión de un cliente

1. Editor del tema > Página de producto > Opiniones Fresh Clean > Añadir bloque.
2. Copia la opinión tal como la escribió, con sus estrellas y su fecha.
3. Marca "He comprobado el pedido" solo si lo has buscado en Shopify.
4. Si le regalasteis la escoba, marca "Recibió el producto gratis".
5. Sube la foto solo con permiso. Sin la casilla de permiso, no se muestra.

Las repetidas, las que no tienen texto y las que no tienen estrellas no salen. La media se calcula sola. Las añadidas a mano cuentan en la sección, pero no en las estrellas de arriba: esas necesitan la app.
