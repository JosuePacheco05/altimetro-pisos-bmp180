# main.py  -  Raspberry Pi Pico + BMP180
# Lee presion y temperatura y las manda por USB, una linea JSON por envio:
#   {"p":101325.4,"t":23.41}
# El visor (visor.html) recibe esas lineas y mueve el punto en el edificio.
#
# Conexiones:
#   BMP180 VCC -> pin 36 3V3(OUT)
#   BMP180 GND -> pin 38 GND
#   BMP180 SCL -> pin 2  GP1 (I2C0 SCL)
#   BMP180 SDA -> pin 1  GP0 (I2C0 SDA)

from machine import Pin, I2C
import time

SDA_PIN = 0     # GP0 (pin fisico 1)
SCL_PIN = 1     # GP1 (pin fisico 2)
OSS = 3         # sobremuestreo del BMP180: 0..3 (3 = mas preciso, ~26 ms por lectura)
MUESTRAS = 8    # lecturas que se promedian en cada envio (~4 envios por segundo)

ADDR = 0x77     # direccion I2C fija del BMP180


def _div(a, b):
    """Division entera que trunca hacia cero, como en C (la usa la hoja de datos)."""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


class BMP180:
    def __init__(self, i2c, oss=3):
        self.i2c = i2c
        self.oss = oss
        cid = i2c.readfrom_mem(ADDR, 0xD0, 1)[0]
        if cid != 0x55:
            raise OSError("chip id %s, se esperaba 0x55" % hex(cid))
        c = i2c.readfrom_mem(ADDR, 0xAA, 22)   # constantes de calibracion de fabrica

        def s16(i):
            v = (c[i] << 8) | c[i + 1]
            return v - 65536 if v > 32767 else v

        def u16(i):
            return (c[i] << 8) | c[i + 1]

        self.AC1, self.AC2, self.AC3 = s16(0), s16(2), s16(4)
        self.AC4, self.AC5, self.AC6 = u16(6), u16(8), u16(10)
        self.B1, self.B2 = s16(12), s16(14)
        self.MB, self.MC, self.MD = s16(16), s16(18), s16(20)

    def _temp_cruda(self):
        self.i2c.writeto_mem(ADDR, 0xF4, b"\x2e")
        time.sleep_ms(5)
        d = self.i2c.readfrom_mem(ADDR, 0xF6, 2)
        return (d[0] << 8) | d[1]

    def _presion_cruda(self):
        self.i2c.writeto_mem(ADDR, 0xF4, bytes([0x34 + (self.oss << 6)]))
        time.sleep_ms((5, 8, 14, 26)[self.oss])
        d = self.i2c.readfrom_mem(ADDR, 0xF6, 3)
        return ((d[0] << 16) | (d[1] << 8) | d[2]) >> (8 - self.oss)

    def leer(self):
        """Devuelve (temperatura en grados C, presion en Pa). Formulas de la hoja de datos de Bosch."""
        UT = self._temp_cruda()
        UP = self._presion_cruda()

        X1 = ((UT - self.AC6) * self.AC5) >> 15
        X2 = _div(self.MC << 11, X1 + self.MD)
        B5 = X1 + X2
        T = (B5 + 8) >> 4                      # en decimas de grado

        B6 = B5 - 4000
        X1 = (self.B2 * ((B6 * B6) >> 12)) >> 11
        X2 = (self.AC2 * B6) >> 11
        X3 = X1 + X2
        B3 = (((self.AC1 * 4 + X3) << self.oss) + 2) // 4
        X1 = (self.AC3 * B6) >> 13
        X2 = (self.B1 * ((B6 * B6) >> 12)) >> 16
        X3 = (X1 + X2 + 2) >> 2
        B4 = (self.AC4 * (X3 + 32768)) >> 15
        B7 = (UP - B3) * (50000 >> self.oss)
        p = _div(B7 * 2, B4)
        X1 = (p >> 8) * (p >> 8)
        X1 = (X1 * 3038) >> 16
        X2 = (-7357 * p) >> 16
        p = p + ((X1 + X2 + 3791) >> 4)
        return T / 10, p


def main():
    try:
        led = Pin("LED", Pin.OUT)          # funciona en Pico y Pico W
    except Exception:
        led = Pin(25, Pin.OUT)

    i2c = I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=100000)
    sensor = None

    while True:
        if sensor is None:
            try:
                sensor = BMP180(i2c, OSS)
            except OSError as e:
                encontrados = [hex(a) for a in i2c.scan()]
                print('{"err":"No encuentro el BMP180 (%s). Revisa SDA=GP%d, SCL=GP%d, 3V3 y GND. En el bus I2C hay: %s"}'
                      % (e, SDA_PIN, SCL_PIN, encontrados))
                led.toggle()
                time.sleep(1)
                continue

        try:
            suma_t = 0
            suma_p = 0
            for _ in range(MUESTRAS):
                t, p = sensor.leer()
                suma_t += t
                suma_p += p
            print('{"p":%.1f,"t":%.2f}' % (suma_p / MUESTRAS, suma_t / MUESTRAS))
            led.toggle()                    # el LED parpadea mientras envia datos
        except OSError as e:
            print('{"err":"Se perdio el sensor: %s"}' % e)
            sensor = None
            time.sleep(1)


main()
