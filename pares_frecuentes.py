from collections import Counter
from descarga_salida import data
import pandas as pd

# ==========================
# Crear DataFrame
# ==========================

df = pd.DataFrame(
    data,
    columns=[
        "anio",
        "mes",
        "dia",
        "dia_semana",
        "valor1",
        "valor2",
        "valor3",
        "valor4",
        "valor5"
    ]
)

# ==========================
# Limpiar datos
# ==========================

df["anio"] = (
    df["anio"]
    .astype(str)
    .str.strip()
    .astype(int)
)

df["mes"] = (
    df["mes"]
    .astype(str)
    .str.strip()
    .astype(int)
)

df["dia"] = (
    df["dia"]
    .astype(str)
    .str.strip()
    .astype(int)
)

df["dia_semana"] = (
    df["dia_semana"]
    .astype(str)
    .str.strip()
)

# ==========================
# Fecha y weekday
# ==========================

df["fecha"] = pd.to_datetime(
df["anio"].astype(str) + "-" +
df["mes"].astype(str) + "-" +
df["dia"].astype(str)
)

df = df.sort_values(
"fecha",
ascending=False
)

df["weekday"] = df["fecha"].dt.weekday

# Excluir domingos

df = df[df["weekday"] != 6]

# ==========================
# Extraer pares
# ==========================

for i in range(1, 6):

    df[f"par{i}"] = (
        df[f"valor{i}"]
        .astype(str)
        .str.strip()
        .str[-2:]
        .astype(int)
    )

# ==========================
# Reunir pares
# ==========================

pares = []

for i in range(1, 6):

    pares.extend(
        df[f"par{i}"].tolist()
    )

# ==========================
# Verificaciones
# ==========================

distintos = sorted(set(pares))

print(
    f"Pares distintos encontrados: {len(distintos)}"
)

fuera_rango = [
    x for x in distintos
    if x < 0 or x > 99
]

if fuera_rango:

    print(
        "Valores fuera de rango:"
    )

    print(fuera_rango)

# ==========================
# Conteo
# ==========================

conteo = Counter(pares)

ordenado = conteo.most_common()

     
# ==========================
# Generar HTML
# ==========================

html = """
<!DOCTYPE html>
<html lang="es">
<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon"  href="../favicon.ico">
<title>Pares Frecuentes</title>

<style>

body{
    font-family:Arial,sans-serif;
    background:#f3f6f9;
    margin:0;
    padding:20px;
}

.contenedor{
    max-width:1000px;
    margin:auto;
}

h1{
    text-align:center;
    color:#0F172A;
}

.tabla{
    width:100%;
    border-collapse:collapse;
    background:white;
    border-radius:12px;
    overflow:hidden;
    box-shadow:0 4px 12px rgba(0,0,0,0.1);
}

.tabla thead{
    background:#0078D7;
    color:white;
}

.tabla th{
    padding:14px;
}

.tabla td{
    padding:12px;
    text-align:center;
    border-bottom:1px solid #e5e7eb;
}

.tabla tbody tr:nth-child(even){
    background:#f8fafc;
}

.tabla tbody tr:hover{
    background:#dbeafe;
}

.top10{
    font-weight:bold;
    color:#dc2626;
}

</style>

</head>

<body>

<div class="contenedor">

<h1>Pares Más Frecuentes</h1>

<table class="tabla">

<thead>
<tr>
<th>Posición</th>
<th>Par</th>
<th>Frecuencia</th>
</tr>
</thead>

<tbody>
"""

for posicion, (par, frecuencia) in enumerate(ordenado, start=1):

    clase = ""

    if posicion <= 10:
        clase = ' class="top10"'

    html += f"""
<tr{clase}>
<td>{posicion}</td>
<td>{par:02d}</td>
<td>{frecuencia}</td>
</tr>
"""

html += """
</tbody>

</table>

</div>

{% include 'nav_pie.html' %}

</body>
</html>
"""

with open(
    "templates/pares_frecuentes.html",
    "w",
    encoding="utf-8"
) as f:
    f.write(html)

print("Archivo generado: templates/pares_frecuentes.html")