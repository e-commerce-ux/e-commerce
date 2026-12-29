---
name: markets
description: Compara diez países (España, Francia, Alemania, Italia, Reino Unido, Estados Unidos, Canadá, Australia, Países Bajos y Portugal) para un producto concreto. Mide dónde hay demanda, dónde crece, dónde se anuncia, dónde hay menos competencia y dónde salen mejor las cuentas con el IVA y la aduana de cada uno. Úsala siempre que pregunten en qué país vender, dónde funciona mejor algo, si merece la pena salir de España o por qué mercado empezar.
argument-hint: "<producto>"
---

# Comparar países

Petición: $ARGUMENTS

La pregunta que hay que responder es por dónde empezar, no cuál es el país más grande. El mejor primer mercado suele ser aquel donde hay señales de demanda, las cuentas salen y los socios pueden atender al cliente en su idioma.

## Antes de empezar

- Lee `metodo/fuentes.md` y `metodo/evidencia.md` si no los has leído en esta conversación.
- El producto necesita ficha: `python -m dropship buscar "<producto>"`, y si no existe, `nuevo`.
- `python -m dropship ver <producto>`: no repitas lo que ya está y tiene menos de 30 días.

## 1. Palabras de cada país

Escribe cómo se llama el producto en cada idioma. Una traducción literal suele fallar: compruébalo con los títulos de Google Shopping o con las sugerencias de Trends. Guárdalas en `terminos`.

## 2. Demanda (Google Trends)

1. Una consulta mundial (`geo: ""`) con **un solo término** para comparar países entre sí. Con varios, Google reparte el 100 % entre ellos dentro de cada país y el dato no sirve. Usa un tema (`buscar_tema`) si existe uno exacto; si no, la palabra inglesa, que favorece a los países que hablan inglés: dilo en la nota. Anota `interes_pais` por país.
2. Una consulta por país con su palabra, en una sola ejecución con pausa entre ellas. Anota cada una en `series`.

Lee también `en_alza` y `mas_buscadas`: dicen qué busca la gente en realidad. Un pico de «rubber broom» puede venir de cepillos para máquinas de jardín, no de vuestra escoba. Si la palabra abarca más que el producto, pon `"amplio": true` en la serie. Y desconfía de un tema cuya serie es cero durante años y de golpe sube: es un cambio de Google, no del mercado.

## 3. Competencia (Meta)

Abre la biblioteca en cada país con su palabra y el extractor en modo `breve` con `filtro`. Encadena varios países con `browser_batch`. Lee los textos: cuenta solo los que venden ese producto. Anota `anunciantes_activos` en todos los países, también cuando es 0, porque un cero comprobado vale más que un hueco.

## 4. Precio (Google Shopping)

En el país objetivo y en los tres que mejor pinta tengan. Anota `precio_mercado` en su moneda y `anunciantes_google` con las tiendas que pagan anuncios.

## 5. Comparar

`python -m dropship mercados <producto>`

Añade solo el IVA, la aduana, el poder adquisitivo, la logística y el coste de anunciarse en cada país, y responde a las ocho preguntas: demanda, anuncios, competidores, crecimiento, menor competencia, poder adquisitivo, facilidad para captar clientes y logística.

Si los datos oficiales tienen más de un año, renuévalos con `--actualizar`.

## 6. Responder

- País recomendado para empezar y el motivo en una frase. Guárdalo en `narrativa.motivo_mercado` y, si cambia, en `mercado_objetivo`.
- Tabla con los países, y qué es dato y qué es estimación.
- Segundo país que probaríais y qué tendría que pasar antes.
- Qué países quedan descartados y por qué.

Que en un país no se anuncie nadie en Meta no significa que haya hueco: puede que otros lo probaran y no saliera, o que se venda por Google y Amazon. Compruébalo en Google Shopping y, aun así, preséntalo como hipótesis.
