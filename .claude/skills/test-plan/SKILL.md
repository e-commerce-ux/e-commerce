---
name: test-plan
description: Diseña el test publicitario de un producto. País, plataforma, presupuesto máximo, creatividades, ángulos, público, precio, CPA y ROAS objetivo, y reglas exactas para parar, seguir o escalar; y después lee los resultados del test y dice qué hacer. Úsala siempre que hablen de lanzar, probar o testear un producto, de cuánto gastar en anuncios, de cuándo parar o escalar, o cuando peguen resultados de Meta o TikTok Ads.
argument-hint: "<producto> [país] o los resultados del test"
---

# Plan de test

Petición: $ARGUMENTS

Un test compra información con un límite de pérdida. Las reglas se deciden antes de gastar, porque después de dos días de anuncios nadie decide en frío.

## Si traen resultados de un test

Ve directo a los números:

```
python -m dropship resultado-test <producto> --gasto 120 --ventas 4 --ingresos 159,60 --clics 210 --impresiones 15000 --carritos 14 --plataforma Meta --inicio 2027-01-10
```

El programa suma el recargo de Meta, compara con lo que se puede pagar y responde si parar, seguir o escalar, con la probabilidad de estar equivocándose. Con pocas ventas casi todo es azar: transmite esa duda. Si faltan carritos o clics, pídelos, porque dicen si falla el anuncio, la página o el pago.

Un producto solo pasa a **validado** cuando lo demuestran sus propias ventas. No lo marques a mano.

## Si hay que diseñarlo

### 1. Comprobar que toca

`python -m dropship puntuar <producto>`

- **TESTEAR**: adelante.
- **INVESTIGAR MÁS**: haz el plan, pero deja claro qué hay que resolver antes de gastar.
- **DESCARTAR**: no diseñes un test. Explica por qué y qué tendría que cambiar. Si aun así insisten, es su dinero: dales el plan con la pérdida máxima bien visible.

### 2. Reglas y presupuesto

`python -m dropship plan-test <producto> --mercado ES`

Da país, presupuesto diario y total, CPA objetivo, ROAS mínimo, cuándo parar, cuándo escalar y cuándo probar otro país. Salen del margen real del producto. No los sustituyas por reglas generales de internet, como «apaga a los 20 €».

### 3. Lo que pones tú

- **Público**: quién tiene el problema y en qué momento. En Meta suele ir mejor un público amplio con creatividades claras que muchos intereses.
- **Tres ángulos distintos de verdad**: cambian el motivo para comprar, no las palabras. Parte de las quejas de compradores y de lo que no usa la competencia.
- **Seis creatividades**: dos por ángulo. Para cada una, qué se ve en los tres primeros segundos, el guion corto, el texto en pantalla y el cierre. Usa la skill `ad-creative` para desarrollarlas.
- **Página de producto**: qué tiene que verse antes de lanzar. Una página incompleta arruina el test y hace pensar que falla el producto.

Guárdalo en `narrativa` (`publico`, `angulos`, `creatividades`, `plataforma`, `estrategia`) para que salga en el informe.

Las grabaciones se hacen con la muestra. Nada de vídeos de otras tiendas, reseñas inventadas ni descuentos falsos: además de ilegal, es la forma más rápida de perder la cuenta publicitaria.

Para montar la cuenta y las campañas de Meta paso a paso, usa la skill `d2c-meta-golden-structure`.

### 4. Antes de encender

Lista corta de comprobación: muestra probada, precio y envío reales en la web, píxel y compra de prueba funcionando, textos legales publicados, existencias suficientes para el test, y quién contesta a los clientes.

## Responder

Una tabla con las cifras clave, las reglas de parar y escalar en frases que se puedan pegar en la pared, y las seis creatividades. Di la pérdida máxima del test en euros en la primera frase.

No crees campañas ni actives anuncios. Eso lo hacen los socios.
