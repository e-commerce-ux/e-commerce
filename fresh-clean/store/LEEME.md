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

Es una sección propia, sin app de pago ni marca de agua. Admite fotos y vídeos. Hay tres cosas distintas:

- **Números del proveedor.** Nota, total y reparto por estrellas, con su origen y fecha. No son de clientes nuestros, y la página lo dice.
- **Reseñas importadas**, por ejemplo de AliExpress. Salen con la marca "Importada" y no cuentan en nuestra nota media.
- **Reseñas de clientes de Fresh Clean.** Aún no hay. Se añaden a mano o con una app de reseñas.

### Dónde está cada cosa (copia "Fresh Clean (Brio)")

| Archivo del tema | Para qué sirve |
|---|---|
| `snippets/fc-datos-opiniones.liquid` | Pasa los números del proveedor a las estrellas y a la sección. No hace falta tocarlo |
| `config/settings_schema.json` | Lleva añadido nuestro grupo de ajustes (`ajustes-opiniones.json`) |
| `blocks/fc-valoracion.liquid` | Estrellas bajo el título y resumen junto al botón |
| `sections/fc-opiniones.liquid` | Sección de opiniones: resumen, filtros, tarjetas y visor de fotos y vídeos |
| `snippets/fc-resena.liquid` | La tarjeta de cada reseña |

Hay copia de todo en `brio/fragmentos/`.

### Cómo se ve la sección

- Título "Opiniones" y todo debajo, sin pestañas ni apartados.
- Mientras no haya opiniones de clientes, salen la nota, el reparto por estrellas y las dos tarjetas de resumen.
- El asterisco de "532 valoraciones*" lleva a la nota pequeña del final, que dice de dónde salen. No la quitéis mientras se muestren esos números: sin ella parecerían opiniones de clientes nuestros.
- Las reseñas de clientes salen arriba. Las importadas salen debajo del resumen mientras no haya de clientes; después, en la misma lista.
- Encima de las tarjetas hay filtros: todas, con foto, con vídeo y por estrellas. Al pulsar una foto o un vídeo se abre en grande.
- Cuando una app publique opiniones, los números externos se quitan solos.
- La palabra "proveedor" no aparece en la página de producto. Solo la vemos nosotros, en los nombres de los ajustes.
- En las reseñas de clientes, al pulsar la nota media se abre el reparto por estrellas.

### Cambiar textos, estrellas y colores sin tocar código

Todo se cambia en Shopify: Tienda online > Temas > Fresh Clean (Brio) > Personalizar.

| Qué quieres cambiar | Dónde |
|---|---|
| Títulos, botón, nota de origen, tarjetas y textos | Página de producto > Opiniones Fresh Clean |
| Tamaños, columnas, esquinas, colores y estilo del botón | Página de producto > Opiniones Fresh Clean |
| Estrellas, texto, fotos y vídeo de una reseña | El bloque "Reseña", dentro de la sección |
| Marca "Importada", nota, filtros y cuántas se ven | Página de producto > Opiniones Fresh Clean |
| Texto y tamaño de las estrellas bajo el título | Página de producto > bloque Valoración Fresh Clean |
| Forma y color de las estrellas | Ajustes del tema > Opiniones Fresh Clean |
| Números del proveedor y fecha de consulta | Ajustes del tema > Opiniones Fresh Clean |

- El total y la nota media se calculan solos: los del proveedor, con los números que escribas; los de clientes, con sus opiniones.
- La nota de origen vuelve al texto original si se deja vacía.
- En la nota de origen, `[fecha]`, `[plataforma]`, `[similares]`, `[total]` y `[nota]` se rellenan solos.
- El nombre de la plataforma se escribe solo en Shopify, no aquí, porque el repositorio es público.

**Puesto en la copia de Shopify el 29-12-2026.** Sustituye los textos que alguien había cambiado allí ("Opiniones", "Nuestras valoraciones" y "Reparto de las valoraciones"). La versión anterior sigue en el historial de cada archivo, en el editor de código.

Probado dentro de Shopify: el diseño y las reseñas importadas con foto. Falta probar allí los filtros, el visor, los vídeos y la vista de móvil; solo se han probado en una copia local.

### Importar reseñas desde un CSV

El importador es [`herramientas/importar-resenas.html`](../herramientas/importar-resenas.html). Se abre con doble clic, en el navegador. El CSV no se sube a ningún sitio.

1. Consigue el CSV. AliExpress no lo da: hace falta una extensión de navegador que exporte reseñas. También vale el de Loox, Judge.me u otra app.
2. Abre el importador y elige el CSV. Reconoce solo las columnas; si alguna falla, se cambia en "Columnas del archivo".
3. Revisa la lista y desmarca las que sean de otro producto o lleven datos personales.
4. Pulsa "Descargar fotos y vídeos", abre el ZIP y sube lo que hay dentro a Shopify > Contenido > Archivos, sin cambiar los nombres.
5. Si hay vídeos, copia en Shopify el enlace de cada uno y pégalo en su reseña, en el importador.
6. Pulsa "Copiar el texto".
7. Editor del tema > Página de producto > Opiniones Fresh Clean > Añadir bloque > Reseñas importadas, y pega el texto.
8. Marca "Tenemos permiso para usar sus fotos y vídeos" solo si es así. Sin marcar, salen los textos sin fotos.

- El importador quita las repetidas, las vacías y las que no tienen estrellas, y acorta los apellidos.
- Las de pocas estrellas también se importan.
- La sección enseña 100 importadas como máximo. Se puede subir a 250 en sus ajustes.
- No guardes los CSV ni los ZIP en este repositorio: es público y llevan nombres y fotos de personas.

### Añadir a mano una reseña de un cliente

1. Editor del tema > Página de producto > Opiniones Fresh Clean > Añadir bloque > Reseña.
2. Copia la opinión tal como la escribió, con sus estrellas y su fecha.
3. Marca "He comprobado el pedido" solo si lo has buscado en Shopify.
4. Si le regalasteis la escoba, marca "Recibió el producto gratis".
5. Añade hasta cuatro fotos y un vídeo, solo con permiso. Sin la casilla de permiso, no se muestran.

Las repetidas, las que no tienen texto y las que no tienen estrellas no salen. La media se calcula sola. Las añadidas a mano cuentan en la sección, pero no en las estrellas de arriba: esas necesitan la app.
