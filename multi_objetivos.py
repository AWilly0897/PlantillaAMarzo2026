import pandas as pd
from descarga_salida import data

# =====================================
# CARGAR DATOS
# =====================================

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

df["anio"] = df["anio"].astype(str).str.strip().astype(int)
df["mes"] = df["mes"].astype(str).str.strip().astype(int)
df["dia"] = df["dia"].astype(str).str.strip().astype(int)
df["dia_semana"] = df["dia_semana"].astype(str).str.strip()

df["fecha"] = pd.to_datetime(
    df["anio"].astype(str)
    + "-"
    + df["mes"].astype(str)
    + "-"
    + df["dia"].astype(str)
)

df["weekday"] = df["fecha"].dt.weekday

# excluir domingos

df = df[df["weekday"] != 6]

# =====================================
# EXTRAER PARES
# =====================================

for i in range(1, 6):

    df[f"par{i}"] = (
        df[f"valor{i}"]
        .astype(str)
        .str.strip()
        .str[-2:]
        .str.zfill(2)
    )
# =====================================
# VERIFICAR PARES EXTRAÑOS
# =====================================

for i in range(1, 6):

    valores = sorted(
        df[f"par{i}"].unique()
    )

    for valor in valores:

        if len(str(valor)) != 2:

            print(
                "Valor extraño:",
                valor
            )
# =====================================
# INICIO HTML
# =====================================

html = """
<!DOCTYPE html>
<html lang="es">

<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon"  href="../favicon.ico">

<title>Multi Objetivos 00-99</title>

<style>

body{
    margin:0;
    padding:20px;
    font-family:Arial,sans-serif;
    background:#f3f6f9;
}

.contenedor{
    max-width:1400px;
    margin:auto;
}

h1{
    text-align:center;
    color:#0F172A;
}

.menu{
    display:flex;
    flex-wrap:wrap;
    gap:6px;
    margin-bottom:25px;
}

.menu a{
    background:#0078D7;
    color:white;
    text-decoration:none;
    padding:8px 10px;
    border-radius:6px;
    font-size:14px;
}

.menu a:hover{
    background:#005cb0;
}

.objetivo{
    background:white;
    margin-bottom:35px;
    border-radius:12px;
    padding:20px;
    box-shadow:0 0 12px rgba(0,0,0,0.08);
}

.objetivo h2{
    color:#0078D7;
    margin-bottom:20px;
}

.bloque{
    margin-bottom:20px;
    border-left:4px solid #0078D7;
    padding-left:15px;
}

.bloque h3{
    margin:10px 0;
}

pre{
    background:#111827;
    color:#e5e7eb;
    padding:15px;
    border-radius:8px;
    overflow:auto;
    white-space:pre-wrap;
}

.ranking{
    margin-top:25px;
}

.tabla{
    width:100%;
    border-collapse:collapse;
}

.tabla th{
    background:#0078D7;
    color:white;
    padding:10px;
}

.tabla td{
    border:1px solid #ddd;
    padding:8px;
    text-align:center;
}

.tabla tr:nth-child(even){
    background:#f5f5f5;
}

</style>

</head>

<body>

<div class="contenedor">

<h1>MULTI OBJETIVOS 00-99</h1>

<div class="menu">
"""

# =====================================
# MENU SUPERIOR
# =====================================

for i in range(100):

    html += f'''
    <a href="#objetivo{i:02d}">
        {i:02d}
    </a>
    '''

html += "</div>"

# =====================================
# OBJETIVOS
# =====================================

objetivos = [f"{i:02d}" for i in range(100)]

for par_objetivo in objetivos:

    bloques = []

    i = 0

    while i < len(df):

        fila = df.iloc[i]

        pares = [
            fila[f"par{j}"]
            for j in range(1, 6)
        ]

        if par_objetivo in pares:

            bloque = [fila]

            j = i + 1

            while j < len(df) and len(bloque) < 6:

                fila_sig = df.iloc[j]

                pares_sig = [
                    fila_sig[f"par{k}"]
                    for k in range(1, 6)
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

    html += f"""
    <div class="objetivo"
         id="objetivo{par_objetivo}">

    <h2>OBJETIVO {par_objetivo}</h2>
    """

    if len(bloques) == 0:

        html += """
        <p>No se encontraron bloques.</p>
        </div>
        """

        continue

    # ===========================
    # BLOQUES
    # ===========================

    for idx, bloque in enumerate(
        bloques,
        start=1
    ):

        html += f"""
        <div class="bloque">

        <h3>
        Bloque {idx}
        (inicia {bloque[0]['fecha'].date()})
        </h3>

        <pre>
"""

        for row in bloque:

            pares = [
                row[f"par{i}"]
                for i in range(1, 6)
            ]

            html += (
                f"{row['fecha'].date()} "
                f"({row['dia_semana']:<10}) : "
                f"[{', '.join(pares)}]\n"
        )

        html += """
        </pre>

        </div>
"""

    # ===========================
    # RANKING
    # ===========================

    lista_pares = []

    for bloque in bloques:

        for row in bloque:

            for i in range(1, 6):

                par = row[f"par{i}"]

                if par != par_objetivo:

                    lista_pares.append(par)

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
    

    html += """
    <div class="ranking">

    <h3>
    Ranking de pares que acompañaron
    </h3>

    <table class="tabla">

    <tr>
        <th>Idx</th>
        <th>Par</th>
        <th>Reps</th>
        <th>Porcentaje</th>
    </tr>
"""

    for idx, row in conteo.iterrows():

        html += f"""
        <tr>
            <td>{idx}</td>
            <td>{row['par']}</td>
            <td>{row['repeticiones']}</td>
            <td>{row['porcentaje']}%</td>
        </tr>
"""

    html += """
    </table>

    </div>

    </div>
"""

# =====================================
# FIN HTML
# =====================================

html += """

</div>

{% include 'nav_pie.html' %}

</body>
</html>
"""


# =====================================
# GUARDAR
# =====================================

with open(
    "templates/multi_objetivos.html",
    "w",
    encoding="utf-8"
) as f:
    f.write(html)


print("Generado: templates/multi_objetivos.html")