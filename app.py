"""
app.py
Servidor Flask: muestra el dashboard web y expone endpoints JSON
para que la página consulte la última lectura y el historial.
"""

from flask import Flask, render_template, jsonify
import database
import serial_reader

app = Flask(__name__)


@app.route("/")
def index():
    """Página principal del dashboard."""
    return render_template("index.html")


@app.route("/api/ultima")
def api_ultima():
    """Devuelve la lectura más reciente en formato JSON."""
    lectura = database.obtener_ultima_lectura()
    if lectura is None:
        return jsonify({"mensaje": "Aún no hay lecturas registradas."})
    return jsonify(lectura)


@app.route("/api/historial")
def api_historial():
    """Devuelve las últimas 50 lecturas en formato JSON."""
    historial = database.obtener_historial(limite=50)
    return jsonify(historial)


@app.route("/api/resumen")
def api_resumen():
    """Devuelve un resumen general: total de eventos de alarma registrados."""
    total_alarmas = database.contar_eventos_alarma()
    return jsonify({"total_eventos_alarma": total_alarmas})


if __name__ == "__main__":
    # 1. Preparar la base de datos
    database.inicializar_db()

    # 2. Iniciar la lectura del ESP32 en segundo plano
    serial_reader.iniciar_en_segundo_plano()

    # 3. Levantar el servidor web
    # debug=False porque el modo debug recarga el proceso y duplicaría el hilo Serial
    app.run(host="0.0.0.0", port=5000, debug=False)
