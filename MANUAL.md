# DROPSHIP INTELLIGENCE: manual para los socios

Sirve para encontrar productos, comprobar con datos si pueden dar dinero y decidir si merece la pena probarlos. Se usa escribiendo a Claude en la pestaña Code, con esta carpeta abierta.

No adivina productos ganadores. Evita que gastéis en los que no pueden dar dinero y dice qué falta por saber de los demás. Que un producto se vende con beneficio solo lo demuestran vuestras propias ventas.

## 1. Preparar un ordenador (una sola vez)

1. Abrid la carpeta del proyecto en la app de Claude, pestaña Code, y pedid: «trae los últimos cambios de GitHub».
2. Pedid: «prepara este ordenador siguiendo MANUAL.md». Claude instala lo que falte y pasa la revisión.
3. Abrid una sesión nueva. Los comandos salen al escribir `/`.

Si preferís hacerlo a mano, son tres órdenes: instalar Python, instalar la librería de Excel y revisar que todo está bien.

```powershell
winget install Python.Python.3.12
```

```powershell
python -m pip install --user -r requirements.txt
```

```powershell
python -m dropship doctor
```

## 2. Comandos

| Escribís | Qué hace |
|---|---|
| `/discover 10` | Busca productos con posibilidades y descarta los que no dejan margen. Admite nicho o país: `/discover 5 mascotas`, `/discover 10 Alemania` |
| `/analyze lámpara de lectura con pinza` | Investigación completa con veredicto, informe y Excel. También con un enlace de AliExpress o de un anuncio |
| `/markets <producto>` | Compara los diez países: demanda, anuncios, competencia, aduana y cuentas |
| `/competitors <producto>` | Quién lo vende, a qué precio, con qué anuncios y cuánta gente los ha visto |
| `/suppliers <producto>` | Proveedores con coste entregado, plazo, almacén, existencias y riesgos |
| `/profit <producto>` | Beneficio por pedido, CPA y ROAS máximos, packs y escenarios, con Excel editable |
| `/test-plan <producto>` | Cuánto gastar, dónde, qué anuncios grabar y cuándo parar. Después lee los resultados del test |
| `/weekly-report` | Qué ha cambiado y a qué dedicar la semana |

No hace falta acordarse del comando. «¿A cuánto tendría que vender esto para ganar dinero?» funciona igual.

**Orden normal:** `/discover` → `/analyze` al mejor → pedir una muestra → `/test-plan` → lanzar el test → pegar los resultados → `/weekly-report` cada semana.

**Límite de uso:** `/discover` y `/analyze` leen muchas páginas y son los que más gastan. Mejor de 5 en 5 y un análisis cada vez. `/profit`, `/test-plan` y `/weekly-report` gastan poco.

## 3. Cómo leer el resultado

- **Puntos, de 0 a 100.** Lo buena que parece la oportunidad: 90 o más, excepcional; 80-89, muy interesante; 70-79, merece un test; 50-69, arriesgada; menos de 50, descartar.
- **Confianza, de 0 a 100.** Cuánto está comprobado. Lo que no se sabe suma 0, así que un producto a medio investigar nunca sale alto.
- **Veredicto.**
  - **TESTEAR**: 70 puntos o más, confianza de 60 o más y ningún freno pendiente.
  - **INVESTIGAR MÁS**: falta algo concreto, y dice qué.
  - **DESCARTAR**: no salen las cuentas, hay un impedimento legal o no llegaría ni con todo a favor.

Cada cifra lleva una etiqueta: **dato** (se ve en la página enlazada), **estimación** (cálculo o referencia del sector) o **hipótesis** (suposición por comprobar).

Tres cosas que no son lo mismo:

- Facturar no es ganar.
- Un anuncio activo no es un anuncio rentable.
- Un producto que merece un test no es un producto que ya ha demostrado venderse.

## 4. La cuenta que más dinero ahorra

Antes de enamoraros de un producto, preguntad a cuánto habría que venderlo. Solo hace falta el coste:

```powershell
python -m dropship rentabilidad --mercado ES --poner coste_producto=5 transporte=0
```

Con las referencias del 29/12/2026, un producto de 5 € que llega de China hay que venderlo en España a unos 45 € para no perder dinero, y a unos 56 € para ganar un 15 %. Y eso con publicidad barata. Es una estimación: en cuanto tengáis vuestro propio coste por venta, manda el vuestro.

## 5. Dónde queda todo

| Carpeta | Qué hay |
|---|---|
| `investigacion/productos/<producto>/` | `informe.md` para leer, `finanzas.xlsx` para cambiar números y `ficha.json` con todos los datos y sus enlaces |
| `investigacion/exportaciones/` | Excel con todos los productos, proveedores, competidores y países, y los mismos datos en CSV |
| `investigacion/semanales/` | Un informe por semana |

**Ahora mismo tu socio no ve esta carpeta.** El repositorio de GitHub es público, y ahí hay costes y proveedores que podría leer cualquiera, así que no se sube. Para compartirla:

1. En GitHub, abrid el repositorio y entrad en **Settings → General → Danger Zone → Change repository visibility → Make private**. Es gratis y tu socio conserva el acceso.
2. Pedid a Claude: «el repositorio ya es privado, comparte la carpeta investigacion».

## 6. Qué no puede leer y cómo ayudarle

| Web | Qué pasa | Qué podéis hacer |
|---|---|---|
| Amazon y Reddit | No permiten que Claude los lea | Pegad en el chat la lista de más vendidos o el hilo |
| TikTok Creative Center y Temu | Piden cuenta | Iniciad sesión vosotros en el navegador de la app |
| AliExpress | Funciona sin cuenta, pero si se abren muchas páginas seguidas pide marcar «No soy un robot» | Marcadlo vosotros en el navegador de la app y decid «ya está» |
| Alibaba, CJdropshipping y biblioteca de TikTok | Comprueban que no sois un robot | Resolved la verificación vosotros en el navegador de la app |
| BigBuy | Solo enseña precios al registrarse | Registraos gratis y mirad el precio |

Claude no se salta esos límites. Si un dato no se puede comprobar, el informe lo dice.

## 7. Ampliaciones opcionales

No hacen falta para empezar y ninguna está conectada. Las cuentas y los pagos los hacéis vosotros. Precios consultados el 29/12/2026.

| Servicio | Qué añade | Precio | Cuándo |
|---|---|---|---|
| [CJdropshipping](https://cjdropshipping.com/ai/claude) | Precios, existencias y envíos de sus almacenes | Gratis con cuenta | El primero |
| [SerpApi](https://serpapi.com/pricing) | Amazon en 9 de los 10 países: más vendidos, precios y reseñas | 250 búsquedas gratis al mes; después, desde 25 $ al mes | El segundo |
| [DataForSEO](https://dataforseo.com/pricing) | Cuánta gente busca cada palabra | Saldo mínimo de 50 $ | Con varios candidatos buenos. Antes, probad el Planificador de palabras clave de Google |
| [Keepa](https://keepa.com/pro) | Historial de precios y ventas en Amazon | 29 € al mes | Solo si vais a competir con Amazon |

**Cómo se conectan** con vuestro plan Team ([guía oficial](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp)):

1. Cread la cuenta en la web del servicio y copiad la dirección de su conector (MCP) y vuestra clave.
2. El propietario del equipo entra en **Organization settings → Connectors → Add → Custom → Web** y pega la dirección. Si pide clave, elige **API key** y la escribe ahí. Nunca en el chat ni en un archivo de esta carpeta.
3. Cada socio pulsa **Connect** en su página de conectores.
4. En la pestaña Code, botón **+** junto al cuadro de texto → **Connectors**.

La clave la usa todo el equipo. El conector de CJdropshipping puede crear pedidos: dejad que pregunte siempre antes de actuar.

## 8. Ajustar el sistema

| Archivo | Qué se cambia |
|---|---|
| `config/puntuacion.json` | Pesos, escalas y mínimos para TESTEAR |
| `config/finanzas.json` | Devoluciones, pasarela, gastos fijos y referencias de publicidad |
| `config/mercados.json` | IVA, aduana y coste de anunciarse en cada país |

Pedidlo con palabras: «cambia las devoluciones al 12 %» o «quiero que la confianza mínima sea 70». Claude hace el cambio y pasa las pruebas.

Cuando tengáis datos propios, como el coste real por venta o las devoluciones, dádselos: sustituyen a las referencias del sector.

## 9. Si algo falla

- `python -m dropship doctor` dice qué pieza está mal y avisa cuando toca revisar impuestos y aduanas.
- Si una web cambia de diseño, su lector devolverá cero resultados. Pedid: «arregla el extractor de Google Shopping». Están en `metodo/extractores/`.
- Si un comando no aparece al escribir `/`, abrid una sesión nueva.

## 10. Skills de otros autores

Se revisaron antes de instalarlas y están adaptadas a este proyecto. Cada carpeta tiene su licencia y un `ORIGEN.md` con la versión exacta y los cambios.

| Skill | Para qué |
|---|---|
| `ad-creative` | Guiones, ganchos y anuncios a partir de los ángulos de un producto |
| `customer-research` | Quejas repetidas y palabras exactas de los compradores |
| `d2c-meta-golden-structure` | Montar y ordenar la cuenta de anuncios de Meta |

## 11. Límites

- La nota ordena oportunidades. No predice ventas.
- El coste por venta de partida es una referencia del sector, no vuestra.
- Lo de impuestos y normativa orienta, pero hay que confirmarlo con un gestor. La lista está en `metodo/cumplimiento.md`.
- Claude no compra, no publica ni activa anuncios por su cuenta.
