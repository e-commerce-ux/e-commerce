---
name: weekly-report
description: Prepara el informe semanal de la investigación de productos, con las mejores oportunidades, qué ha cambiado, tests en marcha, datos caducados y qué hacer la semana siguiente. Úsala cuando pidan un resumen de la semana, el estado de los productos, en qué punto están o qué toca hacer ahora.
argument-hint: "[sin actualizar]"
---

# Informe semanal

Petición: $ARGUMENTS

Sirve para que los dos socios decidan en cinco minutos a qué dedicar la semana.

## 1. Poner al día

`python -m dropship lista`

Salvo que pidan el informe «sin actualizar», renueva solo lo que puede cambiar una decisión, y en este orden:

1. Productos **en test**: pide los resultados si no están y regístralos con `python -m dropship resultado-test`.
2. Los **tres mejores** que no estén descartados: precio y existencias del proveedor elegido, y anuncios activos en su país. Es lo que antes caduca.
3. Datos con más de 30 días de esos mismos tres.

No vuelvas a investigar todo. Repetir lo que no ha cambiado gasta el límite de uso sin aportar nada.

Lee `metodo/fuentes.md` y `metodo/evidencia.md` antes de tocar datos, si no los has leído en esta conversación.

## 2. Generar

```
python -m dropship semanal
python -m dropship exportar
```

El primero guarda el informe en `investigacion/semanales/`. El segundo actualiza el Excel con todos los productos.

## 3. Interpretar

El programa ordena y compara; tú explicas:

- **Qué ha cambiado de verdad** y qué es ruido. Dos puntos arriba o abajo no son noticia.
- **Una sola prioridad** para la semana y por qué esa.
- **Qué se deja de hacer.** Si un producto lleva semanas en INVESTIGAR MÁS sin avanzar, propón cerrarlo.

Si no hay ningún producto que merezca un test, dilo así de claro. No subas el tono de un candidato flojo para que el informe parezca bueno.

## 4. Responder

La prioridad primero. Después la tabla de oportunidades, los cambios, y dos o tres tareas repartibles entre los socios. Enlaza el informe y el Excel.

Si no hay productos en el registro, propón `/discover`.

Si quieren recibirlo solo cada semana, se puede programar desde la app de Claude. No lo programes sin que lo pidan.
