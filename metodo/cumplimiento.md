# Qué hay que cumplir para vender un producto

Revisado el 29/12/2026. Orienta, pero no sustituye a un gestor ni a un abogado: antes de abrir, que uno confirme lo marcado con **(gestor)**.

Inspirado en [dropshipping-kit](https://github.com/ekane95/dropshipping-kit) (MIT, versión `b7153d3`), pensado para Alemania y reescrito aquí para España.

## 1. Categorías que conviene evitar al empezar

No están prohibidas, pero exigen registros, ensayos o permisos antes de la primera venta:

- **Eléctricos y con pilas o batería**: marcado CE, registro de aparatos ([RD 110/2015](https://www.boe.es/buscar/act.php?id=BOE-A-2015-1762)) y de baterías ([Reg. 2023/1542](https://eur-lex.europa.eu/eli/reg/2023/1542/oj)).
- **Cosméticos**: notificación en el portal europeo y persona responsable ([Reg. 1223/2009](https://eur-lex.europa.eu/eli/reg/2009/1223/oj)).
- **Juguetes y artículos infantiles**: marcado CE y ensayos.
- **En contacto con alimentos** (botellas, cubiertos, tápers): declaración de conformidad ([Reg. 1935/2004](https://eur-lex.europa.eu/eli/reg/2004/1935/oj)).
- **Complementos alimenticios y productos con promesas de salud.**
- **Copias de marcas o de diseños conocidos.** Se descartan siempre.

## 2. Lista para cualquier producto

Se anota en `cumplimiento` con esta gravedad. Si al revisar resulta que no afecta, ponlo como `no_aplica`.

| Requisito | Gravedad | Qué comprobar |
|---|---|---|
| Fabricante y responsable en la UE | bloqueante | Sin una empresa responsable en la UE no se puede vender ([Reg. 2023/988](https://eur-lex.europa.eu/eli/reg/2023/988/oj)). Nombre y contacto van en la web y con el producto. En AliExpress lo lee el extractor de la ficha. **Si vendéis con vuestra marca, a efectos legales el fabricante sois vosotros** (art. 13): os tocan el análisis de riesgos y la documentación **(gestor)** |
| Marcado CE, si el producto lo exige | bloqueante | [Qué productos lo llevan](https://europa.eu/youreurope/business/product-requirements/labels-markings/ce-marking/index_en.htm) |
| Marca y diseño libres | bloqueante | Nombre en [TMview](https://www.tmdn.org/tmview/), con marcas de España, la UE e internacionales, y también con palabras parecidas. Hacedlo **antes** de pagar logo, web o dominio. La dirección está en `metodo/fuentes.md`. Y que no sea copia de un producto protegido |
| Muestra pedida y probada | alta | Material, medidas, olor, acabado, plazo real. Con ella se hacen las fotos y los vídeos |
| Política de anuncios de Meta y TikTok | alta | Sin promesas médicas, sin antes y después del cuerpo, sin señalar a la persona por un problema suyo |
| Registro de envases | alta | Quien pone el envase en el mercado se registra ([RD 1055/2022](https://www.boe.es/buscar/act.php?id=BOE-A-2022-22690)). Alemania y Francia tienen el suyo (LUCID, ADEME) |
| IVA e importación | alta | Punto 4 **(gestor)** |
| Instrucciones y advertencias en español | media | Y en el idioma de cada país donde se venda |

Dos casos especiales:

- **Pulseras, collares, relojes y hebillas**: el níquel que sueltan en contacto con la piel no puede pasar de 0,5 µg/cm² por semana ([ECHA](https://echa.europa.eu/documents/10162/13641/nickel_restriction_prolonged_contact_skin_en.pdf/b6f35357-da40-4a04-8085-fe42f6f543ab)). Pedid el ensayo al proveedor.
- **Productos personalizados** (nombre, foto, huella): el cliente no puede desistir en 14 días ([art. 103.c](https://www.boe.es/buscar/act.php?id=BOE-A-2007-20555)), y hay que decírselo antes de pagar. Si llega mal hecho o roto, sí respondéis.

## 3. Lo que tiene que tener la tienda en España

- **14 días para desistir**, devolviendo también el envío estándar ([Ley de Consumidores, arts. 102 a 108](https://www.boe.es/buscar/act.php?id=BOE-A-2007-20555)). Desde el 25/01/2027, además, un botón de desistimiento en la web ([Dir. 2023/2673](https://eur-lex.europa.eu/eli/dir/2023/2673/oj)).
- **3 años de garantía** en España, 2 en la UE. Responde la tienda, no el proveedor.
- **Precio tachado**: tiene que ser el más bajo de los últimos 30 días ([Ley de Comercio Minorista, art. 20](https://www.boe.es/buscar/act.php?id=BOE-A-1996-1072)).
- **Reseñas**: solo de compradores reales, explicando cómo se comprueban ([Ley de Competencia Desleal, art. 27](https://www.boe.es/buscar/act.php?id=BOE-A-1991-628)). No se copian las del proveedor como si fueran propias. En AliExpress, además, suelen mezclar artículos parecidos de varios vendedores.
- **Plazo de envío real**, y quién paga aduanas y devoluciones, antes de pagar.
- Datos de la empresa, privacidad, condiciones y aviso de cookies que no cargue los píxeles hasta aceptar.

## 4. IVA y aduana

- **Desde China a la UE, hasta 150 €**: hay que contar unos 5 € por tipo de artículo. Son 3 € de arancel entre el 01/07/2026 y el 01/07/2028 ([Reg. 2026/382](https://eur-lex.europa.eu/eli/reg/2026/382/oj)) y 2 € de gestión desde el 01/11/2026 ([Reg. delegado 2026/2152](https://eur-lex.europa.eu/eli/reg_del/2026/2152/oj)). No se recuperan en las devoluciones. La calculadora ya los suma.
- **Desde un almacén en España o en la UE**: no hay arancel.
- **IVA**: se cobra desde el primer euro. Hasta 10.000 € al año de ventas a otros países de la UE con mercancía que sale de España se aplica el IVA español; por encima, el del país del cliente con el régimen OSS **(gestor)**.
- **Paquetes que salen de China**: hay que decidir quién declara el IVA y si os dais de alta en IOSS **(gestor)**.
- El IVA de lo comprado en AliExpress normalmente **no se puede deducir**, y la calculadora lo trata así. Un autónomo minorista suele estar en recargo de equivalencia; una SL, no **(gestor)**.

## 5. Cómo afecta al veredicto

- Un requisito **bloqueante pendiente** impide el veredicto TESTEAR.
- Un requisito **bloqueante confirmado** (el problema existe y no tiene arreglo) descarta el producto.
- Los demás salen en «Antes de vender hay que resolver».

## 6. Mensaje para pedir los datos al proveedor

> Hello. Before I list this product in the EU I need: 1) manufacturer name, postal address and e-mail; 2) EU responsible person (name, address, e-mail) under Regulation (EU) 2023/988; 3) material, exact size and weight, and safety warnings; 4) if it is electrical, the EU declaration of conformity and test reports. Please also confirm the shipping cost for ONE unit to Spain with all import charges included, processing time, delivery time and tracking, and whether you can ship with no invoice or prices inside. Thank you.
