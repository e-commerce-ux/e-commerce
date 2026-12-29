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
| `snippets/fc-datos-opiniones.liquid` | Pasa los números del proveedor a las estrellas y a la sección. No hace falta tocarlo |
| `config/settings_schema.json` | Lleva añadido nuestro grupo de ajustes (`ajustes-opiniones.json`) |
| `blocks/fc-valoracion.liquid` | Estrellas bajo el título y resumen junto al botón |
| `sections/fc-opiniones.liquid` | Sección de opiniones: resumen, filtro por estrellas y tarjetas con foto |

Hay copia de todo en `brio/fragmentos/`.

### Cómo se ve la sección

- Título "Opiniones" y todo debajo, sin pestañas ni apartados.
- Mientras no haya opiniones de clientes, salen la nota, el reparto por estrellas y las dos tarjetas de resumen.
- El asterisco de "532 valoraciones*" lleva a la nota pequeña del final, que dice de dónde salen. No la quitéis mientras se muestren esos números: sin ella parecerían opiniones de clientes nuestros.
- Las opiniones que añadáis salen arriba, como tarjetas con foto. Cuando una app publique opiniones, los números externos se quitan solos.
- La palabra "proveedor" no aparece en la página de producto. Solo la vemos nosotros, en los nombres de los ajustes.
- En las opiniones de clientes, al pulsar la nota media se abre el reparto por estrellas, y cada fila sirve de filtro.

### Cambiar textos, estrellas y colores sin tocar código

Todo se cambia en Shopify: Tienda online > Temas > Fresh Clean (Brio) > Personalizar.

| Qué quieres cambiar | Dónde |
|---|---|
| Títulos, botón, nota de origen, tarjetas y textos | Página de producto > Opiniones Fresh Clean |
| Tamaños, columnas, esquinas, colores y estilo del botón | Página de producto > Opiniones Fresh Clean |
| Estrellas y texto de cada opinión | El bloque de esa opinión, dentro de la sección |
| Texto y tamaño de las estrellas bajo el título | Página de producto > bloque Valoración Fresh Clean |
| Forma y color de las estrellas | Ajustes del tema > Opiniones Fresh Clean |
| Números del proveedor y fecha de consulta | Ajustes del tema > Opiniones Fresh Clean |

- El total y la nota media se calculan solos: los del proveedor, con los números que escribas; los de clientes, con sus opiniones.
- La nota de origen vuelve al texto original si se deja vacía.
- En la nota de origen, `[fecha]`, `[plataforma]`, `[similares]`, `[total]` y `[nota]` se rellenan solos.
- El nombre de la plataforma se escribe solo en Shopify, no aquí, porque el repositorio es público.

**Puesto en la copia de Shopify el 29-12-2026.** Sustituye los textos que alguien había cambiado allí ("Opiniones", "Nuestras valoraciones" y "Reparto de las valoraciones"). La versión anterior sigue en el historial de cada archivo, en el editor de código.

Falta comprobar en un móvil la vista previa de Shopify; solo se ha probado en una copia local.

### Añadir a mano una opinión de un cliente

1. Editor del tema > Página de producto > Opiniones Fresh Clean > Añadir bloque.
2. Copia la opinión tal como la escribió, con sus estrellas y su fecha.
3. Marca "He comprobado el pedido" solo si lo has buscado en Shopify.
4. Si le regalasteis la escoba, marca "Recibió el producto gratis".
5. Sube la foto solo con permiso. Sin la casilla de permiso, no se muestra.

Las repetidas, las que no tienen texto y las que no tienen estrellas no salen. La media se calcula sola. Las añadidas a mano cuentan en la sección, pero no en las estrellas de arriba: esas necesitan la app.
