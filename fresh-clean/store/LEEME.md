# La tienda en Shopify

La tienda parte del tema **Brio**. Trabajamos en un tema llamado **Fresh Clean (Brio)**. El Brio original no se ha tocado.

**Ojo: el 29-12-2026 este tema pasó de copia sin publicar a tema publicado.** La tienda sigue cerrada con contraseña, así que no lo ven los clientes. Antes de más cambios de diseño, duplicadlo en Tienda online > Temas y trabajad en la copia.

- `brio/`: los archivos de la copia que llevan nuestros colores, textos e imágenes (portada, producto, preguntas, cabecera, pie y ajustes).
- `pages/`: los textos de las páginas. En Shopify están creadas y ocultas. "Contacto" ya existía y sigue visible, con la dirección `/pages/contact`.
- `theme/`: un tema anterior hecho desde cero. **Ya no se usa**; queda como referencia.

En la copia también se cambió "Agregar" por "Añadir" en los textos en español. Ese archivo es de Brio y no se guarda aquí porque el repositorio es público.

Si alguien cambia algo desde el editor de Shopify, estos archivos no se actualizan solos.

## Packs con precio

La página de producto muestra cada pack con foto, precio y ahorro. Lee los datos del producto, así que si cambiáis un precio en Shopify la tarjeta se actualiza sola. El ahorro se calcula contra comprar las mismas escobas por separado.

Está hecho dentro del archivo `blocks/product-variants.liquid` de la copia. En `brio/fragmentos/packs.liquid` guardamos la parte que añadimos: si se actualiza Brio, hay que volver a ponerla.

## Valoraciones y reseñas

Son secciones propias, sin app de pago ni marca de agua. Admiten fotos y vídeos. Hay tres cosas distintas:

- **Números del proveedor.** Nota, total y reparto por estrellas, con su origen y fecha. No son de clientes nuestros, y la página lo dice.
- **Reseñas importadas**, por ejemplo de AliExpress. Salen con la marca "Importada" y no cuentan en nuestra nota media.
- **Reseñas de clientes de Fresh Clean.** Las escriben ellos con el botón "Escribir una opinión" o las añadimos nosotros en el panel.

### Panel de reseñas

Está en Shopify > Contenido > Metaobjetos > **Reseñas**. Cada reseña es una ficha:

| Campo | Para qué sirve |
|---|---|
| Nombre | Vacío: sale "Cliente" |
| Estrellas y Texto | Tal como los escribió el cliente |
| Fecha | El día real en que la escribió |
| Compra verificada | Pone la insignia. Solo si habéis buscado su pedido en Shopify |
| Insignia | Texto libre junto al nombre, por ejemplo "Cliente habitual" |
| Respuesta | Vuestra contestación. Sale debajo de la reseña |
| Destacada | Sale antes que las demás en todas las secciones |
| Importada | La escribió un comprador de otra web. Lleva su marca y no cuenta en la nota media |
| Producto gratis | Sale "Recibió el producto gratis" |
| Código web | Enlaza la ficha con una reseña que llegó por la web |
| Vídeo y Fotos | Solo con permiso de quien las hizo |

- En "Estado", **Activo** la enseña y **Borrador** la oculta.
- Hay sitio para 250 fichas activas.

**Poner fecha, insignia, respuesta o fotos a una reseña llegada por la web:**

1. Abre el editor del tema en la página de producto. Debajo de cada reseña de la web pone "Código de la web: …". Solo se ve ahí, no en la tienda.
2. Crea una ficha en el panel y copia ese número en "Código web".
3. Rellena solo lo que quieras añadir. El texto y las estrellas del cliente no cambian aunque los rellenes.

**Fechas e insignias tienen que ser ciertas.** Loox funciona igual: la insignia sale sola con los pedidos, o la pone la tienda si ha comprobado la compra, y las importadas llevan su aviso. Fuente: help.loox.io/article/523-review-transparency, 29-12-2026.

### Secciones y bloques

| Nombre en el editor | Qué hace | Dónde está puesta |
|---|---|---|
| Opiniones Fresh Clean | Todas las reseñas, con filtros y botón para escribir | Producto |
| Carrusel de reseñas FC | Cinco diseños: tarjetas, textos, galería de fotos y vídeos, vídeos verticales e historias en círculos | Portada, con tarjetas |
| Reseñas flotantes FC | Pestaña lateral que abre todas las reseñas, y aviso emergente en la esquina | Pie, con el aviso apagado |
| Reseñas junto al botón (bloque) | Frases que se deslizan, caras y nota, o sello con la nota | Producto, bajo el botón de compra |
| Valoración Fresh Clean (bloque) | Estrellas bajo el título | Producto |

Si no hay reseñas que encajen, las piezas nuevas no salen en la tienda. En el editor sale un aviso. El carrusel se puede repetir en cualquier página con "Añadir sección".

Brio ya trae otras secciones parecidas a las de Shrine Pro: antes y después, comparativa, cifras, frases de prensa, logos, cinta de texto, línea de tiempo, puntos sobre la foto y botón de compra fijo. No se han duplicado.

### Archivos del tema

| Archivo del tema | Para qué sirve |
|---|---|
| `config/settings_schema.json` | Lleva añadido nuestro grupo de ajustes (`ajustes-opiniones.json`) |
| `sections/fc-opiniones.liquid` | Sección de opiniones |
| `sections/fc-carrusel.liquid` | Carrusel |
| `sections/fc-flotante.liquid` | Pestaña lateral y aviso emergente |
| `blocks/fc-valoracion.liquid` | Estrellas bajo el título y resumen junto al botón |
| `blocks/fc-prueba.liquid` | Reseñas junto al botón de compra |
| `snippets/fc-filas-web.liquid` | Junta las fichas del panel y las reseñas de la web |
| `snippets/fc-resena.liquid` | La tarjeta de cada reseña |
| `snippets/fc-tira.liquid` | La tira que se desliza |
| `snippets/fc-visor.liquid` y `fc-video.liquid` | Fotos y vídeos en grande |
| `snippets/fc-nota.liquid` | Calcula la nota media |
| `snippets/fc-estilos.liquid` | Estilos compartidos |
| `snippets/fc-escribir.liquid` | Botón y formulario para escribir una reseña |
| `snippets/fc-datos-opiniones.liquid` | Pasa los números del proveedor a las estrellas y a la sección |

Hay copia de todo en `brio/fragmentos/`. El panel es de Shopify, no del tema: su tipo es `resenas` y no hay que cambiarlo.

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
| Estrellas, texto, fecha, insignias, fotos y vídeo de una reseña | Contenido > Metaobjetos > Reseñas |
| Nota de las importadas, filtros y cuántas se ven | Página de producto > Opiniones Fresh Clean |
| Textos, color y estilo de las insignias, y formato de la fecha | Ajustes del tema > Opiniones Fresh Clean |
| Blogs de las reseñas y datos de Cloudinary | Ajustes del tema > Opiniones Fresh Clean |
| Pestaña "Opiniones" del lateral: lado, altura, texto y colores | Pie de página > Reseñas flotantes FC |
| Texto y tamaño de las estrellas bajo el título | Página de producto > bloque Valoración Fresh Clean |
| Botón de escribir reseñas, textos del formulario y desde cuántas estrellas se publican solas | Página de producto > Opiniones Fresh Clean |
| Forma y color de las estrellas | Ajustes del tema > Opiniones Fresh Clean |
| Números del proveedor y fecha de consulta | Ajustes del tema > Opiniones Fresh Clean |

- El total y la nota media se calculan solos: los del proveedor, con los números que escribas; los de clientes, con sus opiniones.
- La nota de origen vuelve al texto original si se deja vacía.
- En la nota de origen, `[fecha]`, `[plataforma]`, `[similares]`, `[total]` y `[nota]` se rellenan solos.
- El nombre de la plataforma se escribe solo en Shopify, no aquí, porque el repositorio es público.

**Puesto en Shopify el 29-12-2026.** La versión anterior de cada archivo sigue en su historial, en el editor de código.

Probado en la tienda, en ordenador: la sección, el bloque bajo el botón, el visor de fotos y una ficha del panel con fecha, insignias, respuesta y foto. En móvil: la portada, la pestaña lateral y la página de producto. Con una sola reseña no salen los filtros ni las flechas: eso, los vídeos y los otros cuatro diseños del carrusel solo se han probado en una copia local.

Pendiente: en el móvil, la pestaña "Opiniones" toca el borde del botón "Ver la escoba" de la portada. Se arregla poniendo "Altura" en 60 en vez de 45 (medido en pantallas de 375 × 667 y 375 × 812).

### Botón para que los clientes escriban reseñas

El cliente pone estrellas, texto, nombre y, si quiere, hasta 4 fotos y 1 vídeo de 40 MB. No se le pide el email.

Shopify no guarda comentarios sin email, así que el formulario pone siempre `sin-email@example.com`, que no es de nadie. Lo veréis en Gestionar comentarios. No se puede contestar a quien escribe: si alguien cuenta un problema, no sabréis cómo localizarlo.

- **4 y 5 estrellas:** salen solas en la página, las primeras de la lista.
- **1 a 3 estrellas:** quedan pendientes hasta que las aprobéis. Aprobadlas también si son reales: la página dice que publicamos las buenas y las malas, y la nota media solo es cierta con todas.

**Estado a 30-12-2026:** los dos blogs están creados, Cloudinary está conectado y el formulario ya enseña el campo de fotos y vídeos. Una reseña de 5 estrellas sin fotos, enviada desde un navegador normal, se publicó sola. Falta enviar una con foto y vídeo, y otra de 1 a 3 estrellas.

**1. Los blogs, donde se guardan las reseñas** (Shopify > Contenido > Artículos de blog > Gestionar blogs)

| Blog | Dirección (lo que va tras `/blogs/`) | Comentarios |
|---|---|---|
| Reseñas | `resenas` | Permitidos, se publican solos |
| Reseñas pendientes | `resenas-pendientes` | Permitidos, pendientes de moderación |

Si creáis otro, revisad la dirección antes de guardar: Shopify convierte "Reseñas" en `rese-as`, y la sección busca `resenas`.

Cada blog tiene una entrada visible, "Opiniones de la escoba". No los pongáis en el menú de la tienda. Shopify enseña 50 comentarios por entrada: cuando una llegue a 50, cread otra en el mismo blog y seguirá sola. Si las dos están llenas, el botón desaparece.

**2. Cloudinary, donde se guardan las fotos y los vídeos.** Una sección de Shopify no puede guardar archivos de los visitantes. Plan gratuito: 25 créditos al mes, sin tarjeta (1 crédito = 1 GB guardado, 1 GB visto o 1000 transformaciones). Fuente: cloudinary.com/pricing, 29-12-2026.

**Ya está hecho (30-12-2026).** El permiso de subida ("upload preset") es de tipo Unsigned, solo admite `jpg,png,webp,heic,mp4,mov,webm` y guarda todo en la carpeta `resenas`. Su nombre y el "cloud name" están en Shopify, en Ajustes del tema > Opiniones Fresh Clean. No los copiamos aquí porque el repositorio es público y con ellos cualquiera podría subir archivos a la cuenta. La "API secret" no se pone en ningún sitio.

- Para ver o borrar archivos: Cloudinary > Media Library > carpeta `resenas`.
- Si alguien abusa de las subidas, borra ese permiso en Cloudinary (Settings > Upload), crea otro igual con otro nombre y cámbialo en Ajustes del tema.
- Límites del plan gratuito: 10 MB por foto y 100 MB por vídeo. El formulario reduce las fotos antes de subirlas.
- En la carpeta hay una foto y un vídeo de prueba de la escoba (30-12-2026). Se pueden borrar.

**Aprobar o borrar reseñas:** Contenido > Artículos de blog > Gestionar comentarios. Empiezan por la nota, por ejemplo `2/5`. Lo que va detrás de `##` son las fotos y el vídeo: no lo cambiéis.

- Puede escribir cualquiera, no solo quien haya comprado, y por eso no llevan "Compra verificada" hasta que la pongáis en el panel.
- Shopify filtra el spam solo. Alguna buena puede quedar retenida: miradlo de vez en cuando.
- **El antispam de Shopify (hCaptcha) está apagado en contacto y comentarios desde el 30-12-2026**, para poder hacer pruebas con la tienda cerrada. **Hay que volver a activarlo antes de quitar la contraseña:** Tienda online > Preferencias > Protección contra el correo no deseado > "Activar en formularios de contacto y comentarios". Sin él, los robots podrían publicar reseñas de 4 y 5 estrellas directamente en la página. No hay que cambiar nada más.
- Con el antispam activado, si desconfía de alguien le enseña la pantalla "Soy humano" y después envía la reseña. En el navegador integrado de Claude esa pantalla no deja pasar; en uno normal, sí.
- Al borrar una reseña, su foto o vídeo sigue en Cloudinary y se borra allí.
- Nombre, fotos y vídeos son datos personales. Antes de abrir la tienda, contadlo en la política de privacidad, Cloudinary incluido.

Probado el 30-12-2026 desde la tienda: el formulario sube una foto y un vídeo a Cloudinary. Con esos archivos, las tarjetas y el visor se ven bien en una copia local. Falta verlo en la tienda con una reseña publicada.

**Antes de abrir la tienda:** borrad la reseña de prueba "mme a encantado" en Gestionar comentarios, y la ficha "Anthony (prueba del panel)", que está en borrador, en el panel.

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

1. Contenido > Metaobjetos > Reseñas > Agregar entrada.
2. Copia la opinión tal como la escribió, con sus estrellas y su fecha.
3. Marca "Compra verificada" solo si has buscado el pedido en Shopify.
4. Si le regalasteis la escoba, marca "Producto gratis".
5. Añade fotos y vídeo solo con permiso.

Las repetidas y las que no tienen estrellas no salen. La media se calcula sola. Las añadidas a mano cuentan en las secciones de reseñas, pero no en las estrellas de arriba: esas necesitan una app.
