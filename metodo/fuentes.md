# Fuentes: qué da cada una y cómo se usa

Probadas el 29/12/2026 desde el navegador de la app de Claude, sin iniciar sesión en ninguna.

## Qué se puede leer

| Fuente | Para qué sirve | Extractor | Qué no demuestra |
|---|---|---|---|
| Google Shopping | Precio real en cada país, marcas que ya lo venden, **tiendas que pagan anuncios en Google** con su enlace, y **nombres que usa la gente** | `google-shopping.js` | Que se venda mucho |
| Google Trends | Si se busca, si crece, temporada, interés por país | `google-trends.js` | Volumen de búsquedas ni compras |
| Biblioteca de anuncios de Meta | Quién lo anuncia en cada país, desde cuándo, textos y ofertas | `meta-anuncios.js` | Que el anuncio gane dinero |
| Detalle de un anuncio de Meta | Personas alcanzadas en la UE, edad y sexo | `meta-detalle.js` | Ventas. Fuera de la UE y Reino Unido no se ve |
| AliExpress, listado | Qué se vende, precios, almacén en la UE | `aliexpress-lista.js` | Ventas de un solo vendedor |
| AliExpress, ficha | Coste, plazo, existencias, fabricante y responsable en la UE | `aliexpress-ficha.js` | Calidad: para eso está la muestra |
| Tiendas de la competencia | Precio, precio tachado, packs, herramientas, novedades | `python -m dropship tienda <url del producto>` | Ventas ni facturación |
| Transparencia de Google Ads | Si un dominio se anuncia en Google | abrir `https://adstransparency.google.com/?region=ES&domain=DOMINIO` | Rentabilidad |
| TMview, registro de marcas | Si el nombre que queréis usar ya es de otro | abrir `https://www.tmdn.org/tmview/#/tmview/results?page=1&pageSize=30&criteria=C&offices=ES,EM,WO&basicSearch=NOMBRE&niceClass=21` y esperar 15 s | Que podáis usarlo: eso lo dice un profesional |
| Pinterest Trends | Interés visual por temas | abrir `https://trends.pinterest.com/` (sin cuenta solo se ve un resumen) | Compras |
| Banco Central Europeo | Cambio de moneda | `python -m dropship divisas` | |
| Banco Mundial y Eurostat | Poder adquisitivo de cada país | `python -m dropship mercados <producto> --actualizar` | |

## Qué no se puede leer, y qué hacer

No lo intentes por otra vía ni resuelvas verificaciones: es una decisión de esas webs. Di a los socios qué falta y ofréceles la alternativa.

| Fuente | Qué pasa | Alternativa |
|---|---|---|
| Amazon | No permite que Claude lo lea | Los precios de Amazon salen en Google Shopping. Para los más vendidos, que los socios peguen la lista, o contratar SerpApi (250 búsquedas gratis al mes, con cuenta) |
| Reddit | No permite que Claude lo lea | Que peguen el hilo, o buscar foros y opiniones con WebSearch |
| TikTok Creative Center | Pide iniciar sesión; sin cuenta enseña tres resultados | Que un socio inicie sesión en el navegador de la app y se usa desde ahí |
| Biblioteca de TikTok | Verificación contra robots | La resuelve un socio en el navegador de la app |
| AliExpress | Se lee sin cuenta, pero tras varias páginas seguidas pide comprobar que no eres un robot | La resuelve un socio en el navegador de la app. Mientras tanto, sigue con otra fuente. Para que no salte: abre solo las fichas que vayas a usar, con pausa entre ellas |
| Alibaba | Verificación contra robots tras una o dos páginas | Igual. O pedir precio a fábrica con el mensaje de `/suppliers` |
| Temu | Pide iniciar sesión | Sus precios salen en Google Shopping |
| CJdropshipping | Verificación contra robots en la web | Cuenta gratuita y su conector oficial (ver `MANUAL.md`) |
| BigBuy | No permite rastrear; enseña precios al registrarse | Que un socio se registre gratis y mire el precio |

## Cómo usar un extractor

Los extractores están en `metodo/extractores/`. Devuelven solo los datos, y así se gasta mucho menos que leyendo la página entera.

1. Abre una pestaña propia y no toques las de los socios. Guarda su número y úsalo siempre.
2. Lee la cabecera del extractor: dice qué dirección abrir y cuánto esperar.
3. Haz una captura muy pequeña (`scale` 0.1). El panel suele estar oculto y sin eso la página no se dibuja.
4. Copia el código **entero** en `javascript_tool` y cambia solo la última línea.
5. Para repetir en la misma pestaña basta la llamada corta de la cabecera, **menos en Facebook**, que la bloquea: allí se pega el código entero cada vez. Encadena abrir, esperar, captura y llamada con `browser_batch`: varios países en un solo paso.

Si sale un aviso de cookies, recházalas. Si un extractor devuelve `bloqueado`, `vacio` o `aviso`, haz una captura antes de concluir nada: puede haber una verificación, la página puede no haber cargado o la web puede haber cambiado de diseño. Nunca anotes un 0 que no hayas visto.

Cuatro detalles que evitan errores:

- **Usa siempre `filtro`** en Google Shopping y en Meta. Sin él, el precio central y los recuentos mezclan productos que no tienen nada que ver.
- **No pulses resultados patrocinados** de Google: cada clic le cuesta dinero a esa tienda. El extractor lee el enlace sin pulsar.
- **El filtro «Envío desde España» de AliExpress** deja pasar productos que salen de fuera. Manda lo que diga la ficha de cada uno.
- **La clase de TMview** depende del producto: 21 es menaje y limpieza, 14 joyería, 18 bolsos y carteras, 20 muebles, 25 ropa y calzado, 28 juguetes y deporte. Sin `niceClass` busca en todas.

Si Google cierra la versión clásica de Trends, el plan B es `google-trends-nuevo.js`.

## Orden que ahorra trabajo

1. **Google Shopping primero.** Sus títulos enseñan cómo se llama el producto de verdad. Buscar en Trends o en Meta un nombre que nadie usa da ceros y parece que no hay demanda.
2. **AliExpress después.** Con el precio de mercado y el coste ya se sabe si puede haber negocio.
3. **Trends y Meta solo si las cuentas salen.**

## Idiomas y países

| País | Google Shopping | Trends y Meta | Moneda |
|---|---|---|---|
| España | `gl=es&hl=es` | `ES` | EUR |
| Francia | `gl=fr&hl=fr` | `FR` | EUR |
| Alemania | `gl=de&hl=de` | `DE` | EUR |
| Italia | `gl=it&hl=it` | `IT` | EUR |
| Reino Unido | `gl=uk&hl=en` | `GB` | GBP |
| Estados Unidos | `gl=us&hl=en` | `US` | USD |
| Canadá | `gl=ca&hl=en` | `CA` | CAD |
| Australia | `gl=au&hl=en` | `AU` | AUD |
| Países Bajos | `gl=nl&hl=nl` | `NL` | EUR |
| Portugal | `gl=pt&hl=pt-PT` | `PT` | EUR |

Busca siempre en el idioma del país. En Trends, los términos de una misma consulta comparten escala; los de consultas distintas no se pueden comparar entre sí. Para comparar países usa una consulta mundial (`geo: ""`) con un solo término, o con un tema si existe.

## Cómo leer las señales

- **Trends a cero**: se busca poco con esas palabras. En productos de impulso, que se venden por vídeo, es normal, y no basta para descartar.
- **Término más amplio que el producto** («lámpara» para una lámpara de lectura con pinza): la serie lleva `"amplio": true` y cuenta como estimación.
- **Una subida de golpe seguida de caída**: moda pasajera. El sistema la detecta y penaliza.
- **Muchos anunciantes en otro país y ninguno aquí**: puede ser un hueco, que ya se probó y no funcionó, o que aquí se venda por otra vía. Antes de llamarlo hueco, mira en Google Shopping cuántas tiendas pagan anuncios (`anunciantes`) y a cuánto lo vende Amazon (`mas_baratas`). Ya nos pasó: cero anunciantes en Meta en España y más de veinte tiendas pagando en Google.
- **Anuncios con más de 30 días y mucho alcance**: es la mejor señal pública de que a alguien le compensa. Aun así, no lo demuestra.
- **Anuncio con «número de impresiones bajo»**: no cuenta, lleve los días que lleve.

## Ritmo

Una página cada vez, con pausa. El error 429 es que vas demasiado rápido: espera unos minutos y sigue con otra fuente. No uses ventanas anónimas, proxys ni cuentas para saltarte un límite.
