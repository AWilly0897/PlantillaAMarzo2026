import requests
from bs4 import BeautifulSoup
import re
import json
import unicodedata

from datetime import datetime
from pathlib import Path


# =====================================================
# CONFIGURACION
# =====================================================

CARPETA = Path(__file__).resolve().parent

TURNOS = [
    "PREVIA",
    "PRIMERA",
    "MATUTINA",
    "VESPERTINA",
    "TARDE",
    "NOCTURNA"
]

LOTERIAS = {
    "ciudad": (
        "https://www.loteriasmundiales.com.ar/Quinielas/ciudad",
        "Quiniela de la Ciudad"
    ),

    "buenosaires": (
        "https://www.loteriasmundiales.com.ar/Quinielas/buenos-aires",
        "Quiniela Buenos Aires"
    ),

    "cordoba": (
        "https://www.loteriasmundiales.com.ar/Quinielas/cordoba",
        "Quiniela de Córdoba"
    ),

    "santafe": (
        "https://www.loteriasmundiales.com.ar/Quinielas/santa-fe",
        "Quiniela de Santa Fe"
    ),

    "entrerios": (
        "https://www.loteriasmundiales.com.ar/Quinielas/entre-rios",
        "Tombola de Entre Ríos"
    ),

    "mendoza": (
        "https://www.loteriasmundiales.com.ar/Quinielas/mendoza",
        "Quiniela de Mendoza"
    ),

    "uruguaya": (
        "https://www.loteriasmundiales.com.ar/Quinielas/uruguaya",
        "Quiniela Uruguaya"
    )
}


# =====================================================
# NORMALIZAR TEXTOS
# =====================================================

def normalizar(texto):

    texto = str(texto).lower()

    texto = unicodedata.normalize(
        "NFKD",
        texto
    )

    texto = "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# =====================================================
# CONVERTIR FECHA
# =====================================================

def convertir_fecha(fecha_texto):

    meses = {
        "enero": 1,
        "febrero": 2,
        "marzo": 3,
        "abril": 4,
        "mayo": 5,
        "junio": 6,
        "julio": 7,
        "agosto": 8,
        "septiembre": 9,
        "octubre": 10,
        "noviembre": 11,
        "diciembre": 12
    }

    texto = normalizar(fecha_texto)

    encontrado = re.search(
        r"(\d{1,2})\s+de\s+([a-z]+)\s+de\s+(\d{4})",
        texto
    )

    if not encontrado:
        return None

    dia = int(encontrado.group(1))
    mes_nombre = encontrado.group(2)
    anio = int(encontrado.group(3))

    mes = meses.get(mes_nombre)

    if not mes:
        return None

    try:

        fecha = datetime(anio, mes, dia)

        return fecha.strftime("%Y-%m-%d")

    except ValueError:
        return None


# =====================================================
# IDENTIFICAR LOTERIA
# =====================================================

def identificar_loteria(texto):

    texto = normalizar(texto)

    if (
        "tombola de entre rios" in texto
        or "quiniela de entre rios" in texto
    ):
        return "entrerios"

    if "quiniela de la ciudad" in texto:
        return "ciudad"

    if (
        "quiniela buenos aires" in texto
        or "quiniela de buenos aires" in texto
        or "provincia de buenos aires" in texto
    ):
        return "buenosaires"

    if "quiniela de cordoba" in texto:
        return "cordoba"

    if "quiniela de santa fe" in texto:
        return "santafe"

    if "quiniela de mendoza" in texto:
        return "mendoza"

    if "quiniela uruguaya" in texto:
        return "uruguaya"

    return None


# =====================================================
# IDENTIFICAR TURNO
# =====================================================

def identificar_turno(texto):

    texto = normalizar(texto)

    # PREVIA
    if re.search(r"\bprevia\b", texto):
        return "PREVIA"

    # PRIMERA
    # Reconoce:
    # PRIMERA
    # La 1ª de la Mañana
    # El 1º de la Mañana
    # El 1° de la Mañana
    # La 1.ª de la Mañana

    if (
        re.search(r"\bprimera\b", texto)
        or re.search(
            r"\b1\s*\.?\s*[aoªº°]?\s*de la manana\b",
            texto
        )
    ):
        return "PRIMERA"

    # MATUTINA
    if re.search(r"\bmatutina\b", texto):
        return "MATUTINA"

    # VESPERTINA
    if re.search(r"\bvespertina\b", texto):
        return "VESPERTINA"

    # TARDE
    if re.search(r"\btarde\b", texto):
        return "TARDE"

    # NOCTURNA
    if re.search(r"\bnocturna\b", texto):
        return "NOCTURNA"

    return None
# =====================================================
# EXTRAER LOS 20 PREMIOS DE UNA TABLA
# =====================================================

def extraer_premios(tabla):

    premios = {}

    for fila in tabla.find_all("tr"):

        columnas = fila.find_all(
            ["td", "th"]
        )

        valores = [
            columna.get_text(" ", strip=True)
            for columna in columnas
        ]

        # Cada fila contiene dos pares:
        # posicion, numero, posicion, numero

        if len(valores) < 4:
            continue

        pares = [
            (valores[0], valores[1]),
            (valores[2], valores[3])
        ]

        for posicion_texto, numero in pares:

            posicion_texto = posicion_texto.strip()
            numero = numero.strip()

            if not posicion_texto.isdigit():
                continue

            posicion = int(posicion_texto)

            if not 1 <= posicion <= 20:
                continue

            # Admitir resultados de 3 o 4 cifras.
            # Conservar siempre los ceros iniciales.

            if not re.fullmatch(r"\d{3,4}", numero):
                continue

            numero = numero.zfill(4)

            # No aceptar posiciones contradictorias.

            if (
                posicion in premios
                and premios[posicion] != numero
            ):
                return []

            premios[posicion] = numero

    # Solo aceptar sorteos con 20 posiciones.

    if set(premios.keys()) != set(range(1, 21)):
        return []

    return [
        premios[posicion]
        for posicion in range(1, 21)
    ]


# =====================================================
# EXTRAER UNA LOTERIA
# =====================================================

def extraer_loteria(url, nombre_loteria):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    respuesta = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    respuesta.raise_for_status()

    soup = BeautifulSoup(
        respuesta.text,
        "html.parser"
    )

    texto = soup.get_text(
        "\n",
        strip=True
    )

    resultado = {
        "loteria": nombre_loteria,
        "fecha": None
    }

    for turno in TURNOS:
        resultado[turno] = []

    # -------------------------------------------------
    # IDENTIFICAR FECHA
    # -------------------------------------------------

    fecha_match = re.search(
        r"Resultados del d[ií]a\s+"
        r"([^\n]*?\d{1,2}\s+de\s+"
        r"[a-záéíóú]+\s+de\s+\d{4})",
        texto,
        re.IGNORECASE
    )

    if fecha_match:

        resultado["fecha"] = convertir_fecha(
            fecha_match.group(1)
        )

    if not resultado["fecha"]:

        print(
            f"ADVERTENCIA: fecha no encontrada "
            f"para {nombre_loteria}"
        )

        return resultado

    # -------------------------------------------------
    # IDENTIFICAR LOTERIA SOLICITADA
    # -------------------------------------------------

    nombre_clave = identificar_loteria(
        nombre_loteria
    )

    if not nombre_clave:

        print(
            f"ADVERTENCIA: loteria desconocida: "
            f"{nombre_loteria}"
        )

        return resultado

    # -------------------------------------------------
    # RECORRER LAS TABLAS DE RESULTADOS
    # -------------------------------------------------

    turnos_conflictivos = set()

    for tabla in soup.find_all("table"):

        # Buscar encabezado anterior a la tabla.

        encabezado = tabla.find_previous(
            ["h3", "h4"]
        )

        if encabezado is None:
            continue

        nombre_en_pagina = encabezado.get_text(
            " ",
            strip=True
        )

        loteria_en_pagina = identificar_loteria(
            nombre_en_pagina
        )

        # Evitar mezclar diferentes loterias.

        if loteria_en_pagina != nombre_clave:
            continue

        # -------------------------------------------------
        # BUSCAR TURNO ENTRE ENCABEZADO Y TABLA
        # -------------------------------------------------

        textos_turno = []

        for elemento in encabezado.next_elements:

            if elemento is tabla:
                break

            if getattr(elemento, "name", None) in (
                "h2", "h3", "h4", "table"
            ):
                break

            if isinstance(elemento, str):

                texto_elemento = elemento.strip()

                if texto_elemento:
                    textos_turno.append(
                        texto_elemento
                    )

        # Incluir encabezado y textos encontrados.

        texto_turno = " ".join(
            [nombre_en_pagina] + textos_turno
        )

        turno = identificar_turno(texto_turno)

        if not turno:
            continue

        # -------------------------------------------------
        # EXTRAER PREMIOS
        # -------------------------------------------------

        numeros = extraer_premios(tabla)

        if len(numeros) != 20:
            continue

        # -------------------------------------------------
        # EVITAR RESULTADOS CONTRADICTORIOS
        # -------------------------------------------------

        if turno in turnos_conflictivos:
            continue

        if resultado[turno]:

            if resultado[turno] != numeros:

                print(
                    f"ADVERTENCIA: resultados "
                    f"contradictorios en "
                    f"{nombre_loteria} - {turno}"
                )

                resultado[turno] = []

                turnos_conflictivos.add(turno)

            continue

        resultado[turno] = numeros

    return resultado


# =====================================================
# GUARDAR JSON HORIZONTAL
# =====================================================

def guardar_json(nombre_archivo, datos):

    ruta = CARPETA / f"{nombre_archivo}.json"

    # Evitar guardar extracciones sin fecha.

    if not datos.get("fecha"):

        print(
            f"No se guarda {ruta.name}: "
            "fecha invalida"
        )

        return False

    # Comprobar sorteos completos.

    turnos_completos = [
        turno
        for turno in TURNOS
        if len(datos.get(turno, [])) == 20
    ]

    if not turnos_completos:

        print(
            f"No se guarda {ruta.name}: "
            "ningun sorteo completo"
        )

        return False

    # Preparar JSON horizontal.

    elementos = list(datos.items())

    lineas = ["{"]

    for indice, (clave, valor) in enumerate(elementos):

        clave_json = json.dumps(
            clave,
            ensure_ascii=False
        )

        valor_json = json.dumps(
            valor,
            ensure_ascii=False
        )

        coma = "," if indice < len(elementos) - 1 else ""

        lineas.append(
            f"  {clave_json}: {valor_json}{coma}"
        )

    lineas.append("}")

    contenido = "\n".join(lineas) + "\n"

    # Escribir primero un archivo temporal.

    temporal = ruta.with_suffix(".json.tmp")

    temporal.write_text(
        contenido,
        encoding="utf-8"
    )

    temporal.replace(ruta)

    print(f"Guardado: {ruta.name}")

    return True


# =====================================================
# EJECUTAR LAS SIETE LOTERIAS
# =====================================================

def ejecutar_extraccion():

    print("\nINICIANDO EXTRACCION")
    print("=" * 50)

    for nombre_archivo, datos_loteria in LOTERIAS.items():

        url, nombre_loteria = datos_loteria

        print(f"\nProcesando: {nombre_loteria}")

        try:

            datos = extraer_loteria(
                url,
                nombre_loteria
            )

            print(
                f"Fecha: {datos['fecha']}"
            )

            for turno in TURNOS:

                cantidad = len(
                    datos.get(turno, [])
                )

                print(
                    f"{turno}: {cantidad} numeros"
                )

            guardar_json(
                nombre_archivo,
                datos
            )

        except requests.RequestException as error:

            print(
                f"ERROR de conexion en "
                f"{nombre_loteria}: {error}"
            )

        except Exception as error:

            print(
                f"ERROR en {nombre_loteria}: "
                f"{error}"
            )

    print("\nEXTRACCION FINALIZADA")
    print("=" * 50)


# =====================================================
# INICIO
# =====================================================

if __name__ == "__main__":

    ejecutar_extraccion()