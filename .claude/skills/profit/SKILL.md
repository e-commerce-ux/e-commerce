---
name: profit
description: Calcula la rentabilidad de un producto en el país que se quiera. Coste puesto en casa del cliente, IVA, aduana, pasarela, devoluciones, beneficio bruto y neto por pedido, margen, CPA máximo, ROAS de equilibrio y objetivo para márgenes del 5 al 30 %, y beneficio con 100, 500 y 1.000 ventas, con un Excel editable. Úsala siempre que hablen de márgenes, costes, precio de venta, CPA, ROAS, beneficio, packs o descuentos, o pregunten "¿cuánto ganamos?" o "¿a cuánto lo ponemos?".
argument-hint: "<producto> [país] [campo=valor …]"
---

# Calcular la rentabilidad

Petición: $ARGUMENTS

Las cuentas las hace siempre el programa, no tú: usa las mismas fórmulas para todos los productos y las mismas que el Excel. Tu trabajo es darle buenos datos y explicar el resultado.

## 1. Datos

`python -m dropship rentabilidad <producto> --mercado ES`

Coge solo de la ficha el proveedor, el IVA, la aduana, la pasarela y el coste previsto de la publicidad. Si falta algo, lo dice. Lo mínimo es precio de venta, precio de compra y envío.

- El precio de compra y el envío salen de `/suppliers`. Si el envío no se ve, usa una hipótesis y dilo.
- Para el precio de venta parte de lo que cobran otros. No pongas el que haría falta para que salgan las cuentas: pon el que alguien ya paga.
- El coste por venta (CPA) previsto es una referencia del sector para una tienda nueva. En cuanto haya un test, manda el vuestro.

Si todavía no hay ficha ni precio de venta, con el coste basta para saber **a cuánto habría que venderlo**, con aduana y sin ella:

`python -m dropship rentabilidad --mercado ES --poner coste_producto=8 transporte=0`

## 2. Cambiar supuestos

```
python -m dropship rentabilidad <producto> --poner precio_venta=39,90 unidades=2 --simular
```

`--simular` prueba sin guardar. Quítalo cuando sea una decisión. Se aceptan 29,95 y 12%. Los campos disponibles salen con `python -m dropship senales`.

Prueba siempre estas tres cosas, porque son las que cambian el resultado de verdad:

1. **Pack de dos o tres.** La publicidad se paga una vez por pedido, no por unidad.
2. **Un precio más alto** que ya cobre algún competidor.
3. **El peor caso razonable**: publicidad un 30 % más cara y el doble de devoluciones.

Un producto que solo gana dinero cuando todo sale bien no es rentable.

## 3. Excel

`python -m dropship exportar <producto>` crea `finanzas.xlsx`, con las celdas editables marcadas y las fórmulas vivas. Los socios pueden cambiar cualquier número sin pedírtelo.

## 4. Explicar

Empieza por la respuesta: se gana, se pierde o depende de qué. Después:

- **Cuánto queda por pedido antes de publicidad.** Es también lo máximo que se puede pagar por conseguir una venta (CPA de equilibrio).
- **Cuánto costará previsiblemente esa venta**, y si cabe.
- **ROAS mínimo.** Meta lo calcula con el IVA incluido, y el programa ya lo tiene en cuenta.
- **Al mes, con 100, 500 y 1.000 ventas**: di siempre beneficio, y si mencionas facturación, di que no lo es.
- **Los dos supuestos que más mueven el resultado** y cómo comprobarlos.

Enseña las tablas que da el programa sin rehacer los números a mano. Señala qué es dato y qué es estimación.

El resultado no incluye el Impuesto de Sociedades ni el IRPF, y las dudas de IVA, recargo de equivalencia, OSS e IOSS son para un gestor.
