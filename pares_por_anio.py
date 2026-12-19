from descarga_salida import data
from collections import defaultdict
import pandas as pd

# ============================
# Crear DataFrame
# ============================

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

# ============================
# Limpiar datos
# ============================

df["anio"] = df["anio"].astype(str).str.strip()
df["mes"] = df["mes"].astype(str).str.strip()
df["dia"] = df["dia"].astype(str).str.strip()

# ============================
# Crear columnas par1..par5
# ============================

for i in range(1, 6):
    df[f"par{i}"] = (
        df[f"valor{i}"]
        .astype(str)
        .str.strip()
        .str[-2:]
        .str.zfill(2)
    )

# ============================
# Acumulador
# ============================

resultado = defaultdict(lambda: {
    "total": 0,
    "2023": [],
    "2024": [],
    "2025": [],
    "2026": []
})

# ============================
# Recorrer registros
# ============================

for _, row in df.iterrows():

    anio = row["anio"]

    fecha_md = f"{int(row['mes'])}-{int(row['dia'])}"

    pares = [
        row["par1"],
        row["par2"],
        row["par3"],
        row["par4"],
        row["par5"]
    ]

    for par in pares:

        resultado[par]["total"] += 1

        if anio in resultado[par]:
            resultado[par][anio].append(fecha_md)

# ============================
# Ordenar por frecuencia
# ============================

ranking = sorted(
    resultado.items(),
    key=lambda x: (-x[1]["total"], x[0])
)

# ============================
# Construir salida
# ============================

filas = []

for posicion, (par, info) in enumerate(ranking, start=1):

    filas.append({
        "posicion": posicion,
        "par": par,
        "2023": ",".join(info["2023"]),
        "2024": ",".join(info["2024"]),
        "2025": ",".join(info["2025"]),
        "2026": ",".join(info["2026"])
    })

df_final = pd.DataFrame(filas)

# ============================
# Mostrar
# ============================

print(df_final.to_string(index=False))

# ============================
# Guardar en archivo
# ============================

df_final.to_csv(
    "pares_por_anio.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nArchivo generado: pares_por_anio.csv")

# ============================
# Guardar en HTML
# ============================

html_contenido = f"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon"  href="../favicon.ico">
<title>Pares por Año</title>
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 20px;
}}

h1 {{
    text-align: center;
}}

table {{
    border-collapse: collapse;
    width: 100%;
}}

th {{
    background-color: #2c3e50;
    color: white;
    padding: 8px;
    border: 1px solid #ddd;
}}

td {{
    padding: 8px;
    border: 1px solid #ddd;
    vertical-align: top;
}}

tr:nth-child(even) {{
    background-color: #f5f5f5;
}}

tr:hover {{
    background-color: #e8f4ff;
}}
</style>
</head>
<body>

<h1>Ranking de Pares por Año</h1>

{df_final.to_html(index=False, escape=False)}

{{% include 'nav_pie.html' %}}

</body>
</html>
"""

with open(
    "templates/pares_por_anio.html",
    "w",
    encoding="utf-8"
) as f:

    f.write(html_contenido)

print("Archivo generado: templates/pares_por_anio.html")