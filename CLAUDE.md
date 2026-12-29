# Proyecto e-commerce

Tienda online en Shopify con modelo de dropshipping, llevada por dos socios.
Este repositorio es el lugar común de trabajo: lo que no está aquí, el otro socio no lo ve.

## Contexto del negocio

- Modelo: dropshipping sin stock propio. El proveedor envía cada pedido suelto al cliente. No propongas comprar por adelantado ni almacenar.
- Producto o nicho: pendiente de decidir
- Mercado: pendiente de confirmar
- Cliente ideal: pendiente
- Nombre y tono de marca: pendiente

Actualiza esta sección cuando los socios decidan algo. No rellenes los pendientes con suposiciones.

## Forma de trabajar

- Responde en español, de forma práctica y con pasos concretos. Los socios no son programadores.
- Guarda en este repositorio todo el trabajo del proyecto, no en carpetas temporales.
- Antes de empezar, comprueba que no hay cambios sin guardar y trae los últimos con `git pull --ff-only`.
- Al terminar una tarea, haz un commit con un mensaje claro en español y súbelo a GitHub.
- Los cambios pequeños van directos a `main`. Para cambios grandes, o si los dos tocan lo mismo, usa una rama.
- Si hay un conflicto con el trabajo del otro socio, explícalo y pregunta. No uses `git push --force`.

## Qué no se guarda aquí

- Contraseñas, claves API, tokens ni datos bancarios.
- Datos personales de clientes, incluidas las exportaciones de clientes o pedidos.
- Mientras el repositorio sea público: proveedores, costes, márgenes ni estrategia.

## Investigación de productos

El repositorio incluye DROPSHIP INTELLIGENCE. Para buscar, analizar, comparar o descartar productos usa siempre sus comandos, aunque los socios lo pidan con otras palabras: `/discover`, `/analyze`, `/markets`, `/competitors`, `/suppliers`, `/profit`, `/test-plan` y `/weekly-report`. El manual para los socios es `MANUAL.md`.

- Antes de investigar un producto, mira si ya está: `python -m dropship buscar "<nombre>"`.
- Todo lo que averigües va a su ficha con su fuente, como dato, estimación o hipótesis. El formato está en `metodo/evidencia.md`.
- Las cuentas y la nota las hace el programa. No las calcules a mano ni cambies valoraciones para que salga otro resultado.
- Un anuncio activo no demuestra que sea rentable, y facturar no es ganar.
- No rodees los bloqueos de las webs. Amazon y Reddit no permiten que Claude los lea. Las alternativas están en `metodo/fuentes.md`.
- Si cambias `dropship/`, `config/` o un extractor, pasa las pruebas: `python -m unittest discover -s tests -t .`
- La carpeta `investigacion/` no se sube mientras el repositorio sea público.

## Tienda de Shopify

- Pide confirmación antes de publicar productos o temas, cambiar precios, contratar planes o apps, o activar anuncios.
- Crea los productos nuevos como borrador.
- Haz los cambios de diseño en una copia del tema, nunca en el publicado.
- No inventes reseñas, descuentos, plazos de envío ni características de producto.
- Indica la fuente y la fecha de los datos de mercado, y marca las estimaciones como tales.
