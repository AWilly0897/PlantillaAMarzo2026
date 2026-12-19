from flask import Flask, render_template, request
from de29pares1 import analizar

import mysql.connector
from config import HOST, PORT, USER, PASSWORD, DATABASE


app = Flask(__name__)


# =====================================================
# CONEXION A MYSQL
# =====================================================

def obtener_conexion():

    return mysql.connector.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        database=DATABASE
    )


# =====================================================
# CONSULTAR RESULTADOS DE LAS LOTERIAS
# =====================================================

def consultar_loteria(tabla, fecha="", turno="Previa"):

    tablas_permitidas = [
        "ciudad",
        "buenosaires",
        "cordoba",
        "santafe",
        "entrerios",
        "mendoza",
        "uruguaya"
    ]

    if tabla not in tablas_permitidas:
        raise ValueError("Tabla no permitida")

    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:

        # Obtener todas las fechas disponibles

        cursor.execute(
            f"""
            SELECT DISTINCT fecha
            FROM {tabla}
            ORDER BY fecha DESC
            """
        )

        fechas = [
            fila["fecha"].strftime("%Y-%m-%d")
            for fila in cursor.fetchall()
        ]

        # Si no se selecciona fecha,
        # utilizar la ultima disponible

        if not fecha:
            fecha = fechas[0] if fechas else ""

        # Consultar resultados del sorteo

        cursor.execute(
            f"""
            SELECT posicion, numero
            FROM {tabla}
            WHERE fecha = %s
            AND UPPER(turno) = %s
            ORDER BY posicion ASC
            """,
            (
                fecha,
                turno.upper()
            )
        )

        premios = cursor.fetchall()

        return premios, fechas, fecha

    finally:

        cursor.close()
        conexion.close()


# =====================================================
# PAGINA PRINCIPAL
# =====================================================

@app.route("/", methods=["GET", "POST"])
def inicio():

    resultado = ""

    if request.method == "POST":

        par = request.form["par"].strip()

        resultado = analizar(par)

    return render_template(
        "index.html",
        resultado=resultado
    )


# =====================================================
# ESTADISTICAS
# =====================================================

@app.route("/pares_frecuentes")
def pares_frecuentes():

    return render_template(
        "pares_frecuentes.html"
    )


@app.route("/pares_no_frecuentes")
def pares_no_frecuentes():

    return render_template(
        "pares_no_frecuentes.html"
    )


@app.route("/pares_por_anio")
def pares_por_anio():

    return render_template(
        "pares_por_anio.html"
    )


@app.route("/multi_ranking")
def multi_ranking():

    return render_template(
        "multi_ranking.html"
    )


@app.route("/multi_objetivos")
def multi_objetivos():

    return render_template(
        "multi_objetivos.html"
    )


# =====================================================
# PAGINA GENERAL DE QUINIELA
# =====================================================

@app.route("/quiniela")
def quiniela():

    return render_template(
        "quiniela.html"
    )

# =====================================================
# CIUDAD DE BUENOS AIRES - RESULTADOS DE SORTEOS
# =====================================================

@app.route("/ciudad")
def ciudad():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "ciudad",
        fecha,
        turno
    )

    return render_template(
        "ciudad.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )
# =====================================================
# PROVINCIA DE BUENOS AIRES
# =====================================================

@app.route("/buenosaires")
def buenosaires():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "buenosaires",
        fecha,
        turno
    )

    return render_template(
        "buenosaires.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# CORDOBA
# =====================================================

@app.route("/cordoba")
def cordoba():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "cordoba",
        fecha,
        turno
    )

    return render_template(
        "cordoba.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# SANTA FE
# =====================================================

@app.route("/santafe")
def santafe():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "santafe",
        fecha,
        turno
    )

    return render_template(
        "santafe.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# ENTRE RIOS
# =====================================================

@app.route("/entrerios")
def entrerios():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "entrerios",
        fecha,
        turno
    )

    return render_template(
        "entrerios.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# MENDOZA
# =====================================================

@app.route("/mendoza")
def mendoza():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Previa")

    premios, fechas, fecha = consultar_loteria(
        "mendoza",
        fecha,
        turno
    )

    return render_template(
        "mendoza.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# URUGUAY
# =====================================================

@app.route("/uruguaya")
def uruguaya():

    fecha = request.args.get("fecha", "")
    turno = request.args.get("turno", "Matutina")

    premios, fechas, fecha = consultar_loteria(
        "uruguaya",
        fecha,
        turno
    )

    return render_template(
        "uruguaya.html",
        premios=premios,
        fecha=fecha,
        turno=turno,
        fechas=fechas
    )


# =====================================================
# INICIAR APLICACION
# =====================================================

if __name__ == "__main__":

    print("ESTE ES MI APP.PY")
    print(app.url_map)

    app.run(debug=False)