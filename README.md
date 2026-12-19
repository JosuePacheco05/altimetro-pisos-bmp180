# Altímetro de pisos con BMP180 y Raspberry Pi Pico

Una Raspberry Pi Pico lee la presión de un BMP180 y la manda por USB; una página web la convierte en altura y marca en qué piso estás sobre la foto del edificio.

Práctica de Tópicos de Sensores Avanzados, Ingeniería Mecatrónica, IPN UPIIH. Hecha con Aldo Andrés Herrera de la Cruz.

<p align="center">
  <img src="imagenes/visor.jpg" width="60%" alt="Visor web: piso 2, 7.73 m sobre la planta baja, 755.26 hPa"/>
</p>

## Requisitos

**Hardware**

- Raspberry Pi Pico (o Pico W) y cable USB de datos
- Módulo BMP180 (I2C, dirección `0x77`)

**Software**

- Firmware de MicroPython en la Pico y [Thonny](https://thonny.org) para grabar el programa
- Chrome o Edge en la computadora (el visor usa Web Serial, que Firefox no tiene)

## Conexiones

| BMP180 | Pico |
|---|---|
| VCC | Pin 36, 3V3(OUT) |
| GND | Pin 38, GND |
| SCL | Pin 2, GP1 (I2C0 SCL) |
| SDA | Pin 1, GP0 (I2C0 SDA) |

## Cómo correrlo

1. Abre `main.py` en Thonny y guárdalo en la Pico como **`main.py`** (*Archivo > Guardar como > Raspberry Pi Pico*). Así arranca solo cada vez que la conectas.
2. Desconecta Thonny de la Pico (botón *Stop* o cerrarlo); si no, el puerto queda ocupado.
3. Abre `visor.html` en Chrome o Edge y presiona **Conectar Pico**. Elige el puerto de la Pico.
4. Párate en la planta baja, selecciónala en *Calibración piso por piso* y presiona **Guardar altura actual**. Repite en cada piso, de abajo hacia arriba.

La calibración se guarda en el navegador (`localStorage`), así que no hay que repetirla cada vez que abres el visor.

**Controles del visor:** clic sobre la foto o flechas ← → para mover el punto a lo largo del edificio (con Shift el paso es más grande). La posición horizontal es manual; el sensor solo da la altura.

## Qué manda la Pico

Unas 4 líneas por segundo, cada una con el promedio de 8 lecturas:

```json
{"p":77526.3,"t":23.41}
```

`p` es la presión en Pa y `t` la temperatura en °C. Si no encuentra el sensor manda `{"err":"..."}` con las direcciones que sí hay en el bus I2C, y el visor lo muestra como aviso.

## Configuración

| Dónde | Qué | Para qué |
|---|---|---|
| `main.py` | `OSS` | Sobremuestreo del BMP180, 0 a 3 (3 = más preciso, ~26 ms por lectura) |
| `main.py` | `MUESTRAS` | Lecturas que se promedian por envío |
| `visor.html` | `PISOS` | Nombres de los pisos |
| `visor.html` | `FILA_Y`, `X_MIN`, `X_MAX` | Pixeles de cada piso en `edificio.jpg`; con otra foto hay que medirlos de nuevo |

## Si algo no funciona

- **El visor no muestra el puerto:** Thonny sigue conectado a la Pico, o el navegador no es Chrome ni Edge.
- **`No encuentro el BMP180`:** revisa SDA en GP0 y SCL en GP1.
- **El piso brinca entre dos valores:** entre pisos hay apenas ~0.4 hPa; recalibra y quédate quieto mientras guardas cada piso.

## Estructura

```
main.py                        MicroPython: driver del BMP180 y envío por USB
visor.html                     visor web (Web Serial): foto, piso, altura y gráfica
edificio.jpg                   foto que usa el visor
imagenes/                      capturas de las pruebas
Reporte_Altimetro_BMP180.pdf
```

## Documentación

El [reporte técnico](Reporte_Altimetro_BMP180.pdf) explica el principio del sensor, la fórmula barométrica, las conexiones y las pruebas en el edificio.
