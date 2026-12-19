import pandas as pd

ARCHIVO_EXCEL = "quiniela.xlsx"

# ==========================================
# Leer Excel SIN encabezados
# ==========================================

df = pd.read_excel(
    ARCHIVO_EXCEL,
    dtype=str,
    header=None
)

# Asignar nombres de columnas

df.columns = [
    "anio",
    "mes",
    "dia",
    "dia_semana",
    "previa",
    "primera",
    "matutina",
    "vespertina",
    "nocturna"
]

# Limpiar espacios

for col in df.columns:
    df[col] = df[col].astype(str).str.strip()

# ==========================================
# Crear fecha y ordenar descendente
# ==========================================

df["fecha"] = pd.to_datetime(
    df["anio"] + "-" +
    df["mes"] + "-" +
    df["dia"]
)

df = (
    df.sort_values(
        by="fecha",
        ascending=False
    )
    .drop(columns=["fecha"])
    .reset_index(drop=True)
)

# ==========================================
# Generar HTML
# ==========================================

tabla_html = df.to_html(
    index=False,
    classes="tabla",
    border=0
)

html = f"""
<!DOCTYPE html>
<html lang="es">
<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon"  href="../favicon.ico">
<title>Resultados Quiniela de la Ciudad</title>

<style>

* {{
    margin:0;
    padding:0;
    box-sizing:border-box;
}}

body {{
    font-family: Arial, sans-serif;
    background:#f3f6f9;
    padding:10px;
}}

h1 {{
    text-align:center;
    color:#0078D7;
    margin-bottom:15px;
}}

.tabla-contenedor {{
    width:100%;
    overflow-x:auto;
}}

table {{
    width:100%;
    border-collapse:collapse;
    background:white;
    box-shadow:0 2px 10px rgba(0,0,0,.10);
}}

th {{
    background:#0078D7;
    color:white;
    padding:8px;
    text-align:center;
}}

td {{
    border:1px solid #ddd;
    padding:6px;
    text-align:center;
}}

tr:nth-child(even) {{
    background:#f8f8f8;
}}

tr:hover {{
    background:#eaf4ff;
}}

@media (max-width:768px) {{

    body {{
        padding:3px;
    }}

    h1 {{
        font-size:20px;
    }}

    table {{
        font-size:11px;
    }}

    th {{
        padding:4px;
    }}

    td {{
        padding:3px;
    }}

}}

@media (max-width:480px) {{

    table {{
        font-size:10px;
    }}

    th {{
        padding:2px;
    }}

    td {{
        padding:2px;
    }}

}}

</style>

</head>

<body>

<h1>Resultados Quiniela de la Ciudad</h1>

<div class="tabla-contenedor">

{tabla_html}

</div>

{{% include 'nav_pie.html' %}}

</body>
</html>
"""


# ==========================================
# Guardar HTML
# ==========================================

import os

ruta_salida = os.path.join(
    "templates",
    "quiniela.html"
)

with open(
    ruta_salida,
    "w",
    encoding="utf-8"
) as archivo:
    archivo.write(html)

print(f"Archivo generado: {ruta_salida}")