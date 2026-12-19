import requests
import re
from datetime import date
from bs4 import BeautifulSoup


def limpiar_texto(html):
    soup = BeautifulSoup(html, "html.parser")
    texto = soup.get_text("\n", strip=True)

    texto = texto.replace("\xa0", " ")
    texto = re.sub(r"\n+", "\n", texto)

    return texto


def convertir_fecha_mysql(fecha_texto):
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

    partes = fecha_texto.lower().split()

    # Ejemplo:
    # lunes 14 de diciembre de 2026

    dia = int(partes[1])
    mes = meses[partes[3]]
    anio = int(partes[5])

    return date(anio, mes, dia).strftime("%Y-%m-%d")


def extraer_loteria(url, nombre_loteria):

    r = requests.get(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64)"
            )
        },
        timeout=30
    )

    r.raise_for_status()

    texto = limpiar_texto(r.text)

    fecha = None

    fecha_match = re.search(
        r"Resultados del día\s+([^\n]+)",
        texto,
        re.IGNORECASE
    )

    if fecha_match:
        fecha = convertir_fecha_mysql(
            fecha_match.group(1).strip()
        )

    resultados = []

    pos = 0

    while True:

        inicio = texto.find(nombre_loteria, pos)

        if inicio == -1:
            break

        siguiente = texto.find(
            "Quiniela",
            inicio + len(nombre_loteria)
        )

        if siguiente == -1:
            bloque = texto[inicio:]
        else:
            bloque = texto[inicio:siguiente]

        lineas = [
            l.strip()
            for l in bloque.splitlines()
            if l.strip()
        ]

        turno = None

        for linea in lineas:

            mayus = linea.upper()

            if "PREVIA" in mayus:
                turno = "PREVIA"

            elif "MAÑANA" in mayus:
                turno = "PRIMERA"

            elif "MATUTINA" in mayus:
                turno = "MATUTINA"

            elif "VESPERTINA" in mayus:
                turno = "VESPERTINA"

            elif "NOCTURNA" in mayus:
                turno = "NOCTURNA"

        numeros = []

        i = 0

        while i < len(lineas) - 1:

            if re.fullmatch(r"\d{1,2}", lineas[i]):

                posicion = int(lineas[i])

                numero = lineas[i + 1]

                if re.fullmatch(r"\d{3,5}", numero):

                    numeros.append({
                        "posicion": posicion,
                        "numero": numero
                    })

                    i += 2
                    continue

            i += 1

        if turno and numeros:

            numeros.sort(
                key=lambda x: x["posicion"]
            )

            resultados.append({
                "loteria": nombre_loteria,
                "fecha": fecha,
                "turno": turno,
                "numeros": numeros
            })

        pos = inicio + len(nombre_loteria)

    return resultados