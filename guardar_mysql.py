import json
import re
import mysql.connector

from pathlib import Path
from datetime import datetime

from config import HOST, PORT, USER, PASSWORD, DATABASE


# =====================================================
# CONFIGURACION
# =====================================================

CARPETA = Path(__file__).resolve().parent

LOTERIAS = {
    "ciudad.json": "ciudad",
    "buenosaires.json": "buenosaires",
    "cordoba.json": "cordoba",
    "santafe.json": "santafe",
    "entrerios.json": "entrerios",
    "mendoza.json": "mendoza",
    "uruguaya.json": "uruguaya"
}

TURNOS = [
    "PREVIA",
    "PRIMERA",
    "MATUTINA",
    "VESPERTINA",
    "TARDE",
    "NOCTURNA"
]


# =====================================================
# CONEXION MYSQL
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
# VALIDAR FECHA
# =====================================================

def validar_fecha(fecha):

    if not isinstance(fecha, str):
        return False

    try:
        datetime.strptime(fecha, "%Y-%m-%d")
        return True

    except ValueError:
        return False


# =====================================================
# VALIDAR NUMEROS
# =====================================================

def validar_numeros(numeros):

    if not isinstance(numeros, list):
        return False

    if len(numeros) != 20:
        return False

    for numero in numeros:

        if not isinstance(numero, str):
            return False

        if not re.fullmatch(r"\d{3,4}", numero):
            return False

    return True


# =====================================================
# CARGAR JSON EN MYSQL
# =====================================================

def cargar_json_en_tabla(archivo_json, tabla):

    if tabla not in LOTERIAS.values():
        raise ValueError(
            f"Tabla no permitida: {tabla}"
        )

    ruta = CARPETA / archivo_json

    if not ruta.is_file():

        print(
            f"Archivo no encontrado: {ruta.name}"
        )

        return

    with ruta.open(
        "r",
        encoding="utf-8"
    ) as archivo:

        datos = json.load(archivo)

    fecha = datos.get("fecha")

    if not validar_fecha(fecha):

        print(
            f"{tabla}: fecha invalida"
        )

        return

    # Identificar solamente sorteos completos.

    sorteos_validos = {}

    for turno in TURNOS:

        numeros = datos.get(turno, [])

        if not numeros:
            continue

        if not validar_numeros(numeros):

            print(
                f"{tabla} - {turno}: "
                "sorteo incompleto o invalido"
            )

            continue

        sorteos_validos[turno] = numeros

    if not sorteos_validos:

        print(
            f"{tabla}: no hay sorteos completos"
        )

        return

    # Conectar a MySQL.

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    registros = 0

    try:

        conexion.start_transaction()

        for turno, numeros in sorteos_validos.items():

            # Eliminar solamente el turno
            # correspondiente a esta fecha.

            cursor.execute(
                f"""
                DELETE FROM `{tabla}`
                WHERE fecha = %s
                AND UPPER(turno) = %s
                """,
                (fecha, turno)
            )

            # Insertar las veinte posiciones.

            for posicion, numero in enumerate(
                numeros,
                start=1
            ):

                numero = numero.zfill(4)

                cursor.execute(
                    f"""
                    INSERT INTO `{tabla}`
                    (fecha, turno, posicion, numero)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        fecha,
                        turno,
                        posicion,
                        numero
                    )
                )

                registros += 1

            print(
                f"{tabla} - {turno}: "
                "20 numeros preparados"
            )

        conexion.commit()

        print(
            f"{tabla}: {registros} registros cargados"
        )

    except Exception:

        conexion.rollback()

        print(
            f"{tabla}: operacion cancelada"
        )

        raise

    finally:

        cursor.close()
        conexion.close()


# =====================================================
# EJECUTAR TODAS LAS LOTERIAS
# =====================================================

def ejecutar_carga():

    print("\nINICIANDO CARGA MYSQL")
    print("=" * 50)

    for archivo, tabla in LOTERIAS.items():

        print(
            f"\nProcesando: {tabla}"
        )

        try:

            cargar_json_en_tabla(
                archivo,
                tabla
            )

        except Exception as error:

            print(
                f"ERROR cargando {tabla}: {error}"
            )

    print("\nCARGA FINALIZADA")
    print("=" * 50)


# =====================================================
# INICIO
# =====================================================

if __name__ == "__main__":

    ejecutar_carga()