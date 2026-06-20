"""
serial_reader.py
Se conecta al puerto Serial donde está enchufado el ESP32, lee las líneas
en formato CSV (valor_mq2,valor_mq5,alarma) y guarda cada lectura en la
base de datos. Corre en un hilo separado para no bloquear el servidor Flask.
"""

import serial
import time
import threading
import database

# ---------- Configuración ----------
# IMPORTANTE: cambiar el puerto según tu sistema operativo.
# Windows:   "COM3", "COM4", etc. (revisar en el Administrador de Dispositivos)
# Linux/Mac: "/dev/ttyUSB0" o "/dev/ttyACM0"
PUERTO_SERIAL = "COM3"
BAUDIOS = 115200


def parsear_linea(linea):
    """
    Convierte una línea de texto tipo '420,510,0' en sus tres valores.
    Devuelve None si la línea no tiene el formato esperado
    (por ejemplo, mensajes de texto como 'Sensores listos...').
    """
    partes = linea.strip().split(",")
    if len(partes) != 3:
        return None
    try:
        valor_mq2 = int(partes[0])
        valor_mq5 = int(partes[1])
        alarma = int(partes[2])
        return valor_mq2, valor_mq5, alarma
    except ValueError:
        return None


def iniciar_lectura_serial():
    """
    Bucle principal: abre el puerto, lee línea por línea de forma indefinida
    y guarda cada lectura válida en la base de datos.
    Si el ESP32 se desconecta, reintenta la conexión cada 5 segundos.
    """
    while True:
        try:
            print(f"Intentando conectar al puerto {PUERTO_SERIAL}...")
            conexion = serial.Serial(PUERTO_SERIAL, BAUDIOS, timeout=2)
            print("Conectado al ESP32. Escuchando datos...")

            while True:
                linea_bytes = conexion.readline()
                if not linea_bytes:
                    continue  # timeout sin datos, seguir esperando

                linea = linea_bytes.decode("utf-8", errors="ignore")
                datos = parsear_linea(linea)

                if datos is not None:
                    valor_mq2, valor_mq5, alarma = datos
                    database.guardar_lectura(valor_mq2, valor_mq5, alarma)
                    print(f"Guardado -> MQ2: {valor_mq2}  MQ5: {valor_mq5}  Alarma: {alarma}")
                else:
                    # Línea informativa del ESP32 (ej. mensajes de calentamiento)
                    if linea.strip():
                        print(f"[ESP32] {linea.strip()}")

        except serial.SerialException as error:
            print(f"Error de conexión Serial: {error}")
            print("Reintentando en 5 segundos...")
            time.sleep(5)


def iniciar_en_segundo_plano():
    """
    Lanza la lectura Serial en un hilo separado (thread),
    para que no bloquee al servidor Flask.
    """
    hilo = threading.Thread(target=iniciar_lectura_serial, daemon=True)
    hilo.start()
    print("Hilo de lectura Serial iniciado en segundo plano.")
