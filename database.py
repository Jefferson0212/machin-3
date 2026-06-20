"""
database.py
Maneja la base de datos SQLite donde se guardan todas las lecturas
y eventos de alarma del sistema de detección de gas.
"""

import sqlite3
from datetime import datetime

NOMBRE_DB = "eventos_gas.db"


def conectar():
    """Abre una conexión a la base de datos SQLite."""
    return sqlite3.connect(NOMBRE_DB)


def inicializar_db():
    """
    Crea la tabla 'eventos' si no existe.
    Cada fila representa una lectura tomada del ESP32.
    """
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_hora TEXT NOT NULL,
            valor_mq2 INTEGER NOT NULL,
            valor_mq5 INTEGER NOT NULL,
            alarma INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("Base de datos lista (tabla 'eventos' verificada).")


def guardar_lectura(valor_mq2, valor_mq5, alarma):
    """
    Inserta una nueva lectura en la base de datos.
    alarma: 1 si se disparó la alerta, 0 si no.
    """
    conn = conectar()
    cursor = conn.cursor()
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO eventos (fecha_hora, valor_mq2, valor_mq5, alarma) VALUES (?, ?, ?, ?)",
        (fecha_hora, valor_mq2, valor_mq5, alarma)
    )
    conn.commit()
    conn.close()


def obtener_ultima_lectura():
    """Devuelve la lectura más reciente, o None si no hay datos."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM eventos ORDER BY id DESC LIMIT 1")
    fila = cursor.fetchone()
    conn.close()
    if fila is None:
        return None
    return {
        "id": fila[0],
        "fecha_hora": fila[1],
        "valor_mq2": fila[2],
        "valor_mq5": fila[3],
        "alarma": fila[4]
    }


def obtener_historial(limite=50):
    """Devuelve las últimas N lecturas, ordenadas de más reciente a más antigua."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM eventos ORDER BY id DESC LIMIT ?", (limite,))
    filas = cursor.fetchall()
    conn.close()
    return [
        {
            "id": f[0],
            "fecha_hora": f[1],
            "valor_mq2": f[2],
            "valor_mq5": f[3],
            "alarma": f[4]
        }
        for f in filas
    ]


def contar_eventos_alarma():
    """Cuenta cuántas lecturas con alarma activa se han registrado en total."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM eventos WHERE alarma = 1")
    total = cursor.fetchone()[0]
    conn.close()
    return total
