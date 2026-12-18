# Altímetro de pisos con BMP180 y Raspberry Pi Pico

Un sensor de presión **BMP180** en una **Raspberry Pi Pico** indica en qué piso de un edificio estás, y una página web lo muestra en vivo sobre la foto del edificio.

Práctica de Tópicos de Sensores, Ingeniería Mecatrónica, IPN UPIIH. Hecha con Aldo Andrés Herrera de la Cruz.

## Cómo funciona

<p align="center">
  <img src="imagenes/visor.jpg" width="60%" alt="Visor web: piso 2, 7.73 m sobre la planta baja, 755.26 hPa"/>
</p>

La presión del aire baja al subir, y el BMP180 alcanza a notar la diferencia entre un piso y otro. La Pico lee presión y temperatura con un driver propio en MicroPython (usando los coeficientes de calibración de fábrica del sensor) y las manda por USB como JSON. Una página web las recibe con **Web Serial** y mueve un punto sobre la foto del edificio, con el piso, la altura, la presión, la temperatura y una gráfica del último minuto. Como la diferencia entre pisos es de apenas ~0.4 hPa, se promedian las lecturas y se calibra cada piso.

<p align="center">
  <img src="imagenes/planta_baja.jpg" width="48%" alt="Planta baja"/>
  <img src="imagenes/piso_3.jpg" width="48%" alt="Piso 3, 11.8 m"/>
</p>

Para probarlo: graba `main.py` en la Pico y abre `visor.html` en Chrome o Edge.

## Archivos

| Archivo | Qué es |
|---|---|
| [`main.py`](main.py) | MicroPython de la Pico: driver del BMP180 y envío de presión y temperatura por USB |
| [`visor.html`](visor.html) | Visor web con Web Serial, foto del edificio, piso, altura y gráfica |
| [`edificio.jpg`](edificio.jpg) | Foto del edificio que usa el visor |

## Documentación

El [reporte técnico](Reporte_Altimetro_BMP180.pdf) explica el principio del sensor, las conexiones, el código y las pruebas.

Más prácticas de sensores en mi perfil: [JosuePacheco05](https://github.com/JosuePacheco05).
