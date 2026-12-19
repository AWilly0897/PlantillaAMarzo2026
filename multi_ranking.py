import pandas as pd
from descarga_salida import data

# ============================
# CARGA DATOS
# ============================

df = pd.DataFrame(
    data,
    columns=[
        "anio","mes","dia","dia_semana",
        "valor1","valor2","valor3","valor4","valor5"
    ]
)

df["anio"] = df["anio"].astype(str).str.strip().astype(int)
df["mes"] = df["mes"].astype(str).str.strip().astype(int)
df["dia"] = df["dia"].astype(str).str.strip().astype(int)

df["fecha"] = pd.to_datetime(
    df["anio"].astype(str) + "-"
    + df["mes"].astype(str) + "-"
    + df["dia"].astype(str)
)

df["weekday"] = df["fecha"].dt.weekday

# Excluir domingos
df = df[df["weekday"] != 6]

# ============================
# EXTRAER PARES
# ============================

for i in range(1, 6):
    df[f"par{i}"] = (
        df[f"valor{i}"]
        .astype(str)
        .str[-2:]
        .str.zfill(2)
    )

# ============================
# HTML INICIAL
# ============================

html = """
<!DOCTYPE html>
<html lang="es">

<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon"  href="../favicon.ico">
<title>Ranking 00-99</title>

<style>

body{
    font-family:Arial,sans-serif;
    background:#f1f5f9;
    margin:0;
    padding:20px;
}

h1{
    text-align:center;
    color:#0f172a;
}

.menu{
    display:flex;
    flex-wrap:wrap;
    gap:6px;
    margin-bottom:20px;
}

.menu a{
    text-decoration:none;
    background:#2563eb;
    color:white;
    padding:8px 10px;
    border-radius:6px;
    font-size:14px;
}

.menu a:hover{
    background:#1d4ed8;
}

.objetivo{
    background:white;
    margin-bottom:30px;
    padding:20px;
    border-radius:10px;
    box-shadow:0 0 10px rgba(0,0,0,.08);
}

.objetivo h2{
    color:#2563eb;
}

.tabla{
    width:100%;
    border-collapse:collapse;
}

.tabla th{
    background:#2563eb;
    color:white;
    padding:10px;
}

.tabla td{
    border:1px solid #ddd;
    text-align:center;
    padding:8px;
}

.tabla tr:nth-child(even){
    background:#f8fafc;
}

</style>
</head>

<body>

<h1>RANKING GENERAL DE OBJETIVOS 00-99</h1>

<div class="menu">
"""

for i in range(100):

    html += f'''
    <a href="#objetivo{i:02d}">
        {i:02d}
    </a>
    '''

html += "</div>"


# ============================
# PROCESAR OBJETIVOS
# ============================

for objetivo in range(100):

    par_objetivo = f"{objetivo:02d}"

    bloques = []

    i = 0

    while i < len(df):

        fila = df.iloc[i]

        pares = [
            fila[f"par{j}"]
            for j in range(1,6)
        ]

        if par_objetivo in pares:

            bloque = [fila]

            j = i + 1

            while j < len(df) and len(bloque) < 6:

                fila_sig = df.iloc[j]

                pares_sig = [
                    fila_sig[f"par{k}"]
                    for k in range(1,6)
                ]

                bloque.append(fila_sig)

                if (
                    par_objetivo in pares_sig
                    and len(bloque) > 1
                ):
                    bloques.append(bloque[:-1])
                    bloque = [fila_sig]

                j += 1

            bloques.append(bloque)

            i = j

        else:
            i += 1

    lista_pares = []

    for bloque in bloques:

        for row in bloque:

            for k in range(1,6):

                par = row[f"par{k}"]

                if par != par_objetivo:

                    lista_pares.append(par)

    if len(lista_pares) == 0:

        html += f"""
        <div class="objetivo" id="objetivo{par_objetivo}">
            <h2>Objetivo {par_objetivo}</h2>
            <p>Sin resultados.</p>
        </div>
        """
        continue

    conteo = (
        pd.Series(lista_pares)
        .value_counts()
        .reset_index()
    )

    conteo.columns = [
        "par",
        "repeticiones"
    ]

    total_tablas = len(bloques)

    conteo["porcentaje"] = (
        conteo["repeticiones"]
        * 100
        / total_tablas
    ).round(2)

    html += f"""
    <div class="objetivo" id="objetivo{par_objetivo}">

    <h2>Objetivo {par_objetivo}</h2>

    <table class="tabla">

    <tr>
        <th>Idx</th>
        <th>Par</th>
        <th>Repeticiones</th>
        <th>Porcentaje</th>
    </tr>
    """

    for idx, row in conteo.iterrows():

        html += f"""
        <tr>
            <td>{idx+1}</td>
            <td>{row['par']}</td>
            <td>{row['repeticiones']}</td>
            <td>{row['porcentaje']}%</td>
        </tr>
        """

html += """
    </table>
    </div>
    """

html += """
{% include 'nav_pie.html' %}

</body>
</html>
"""

with open(
    "templates/multi_ranking.html",
    "w",
    encoding="utf-8"
) as f:
    f.write(html)

print("Generado: templates/multi_ranking.html")