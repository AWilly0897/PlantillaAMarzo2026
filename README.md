Quiniela
Aplicación desarrollada en Python para la recopilación, procesamiento y análisis estadístico de resultados de la Quiniela de la Ciudad.

El proyecto permite descargar datos históricos, procesarlos, generar estadísticas de frecuencia y estudiar combinaciones de números para identificar tendencias dentro del conjunto de sorteos analizados.

Características
Descarga de resultados históricos.
Procesamiento automático de datos.
Análisis de pares frecuentes.
Análisis de pares poco frecuentes.
Estadísticas por año.
Múltiples criterios de clasificación y ranking.
Exportación y almacenamiento de resultados.
Interfaz web mediante plantillas HTML.
Estructura del proyecto
Quiniela/
│
├── templates/
├── app.py
├── config.py
├── carga_datos.py
├── descarga_salida.py
├── importar_mysql.py
├── de29pares1.py
├── pares_frecuentes.py
├── pares_no_frecuentes.py
├── pares_por_anio.py
├── multi_objetivos.py
├── multi_ranking.py
├── quiniela.py
├── pares_por_anio.csv
├── quiniela.xlsx
└── favicon.ico
Requisitos
Python 3.10 o superior
Bibliotecas Python necesarias para el procesamiento de datos
Instalación
Clonar el repositorio:


cd Quiniela
Crear entorno virtual:


source venv/bin/activate
Instalar dependencias:

pip install -r requirements.txt
Uso
Ejecutar la aplicación principal:

python app.py
o

python quiniela.py
según la funcionalidad deseada.

Archivos de datos
Los siguientes archivos contienen información procesada utilizada por la aplicación:

quiniela.xlsx
pares_por_anio.csv
Seguridad
No se incluyen archivos de configuración sensibles.



Estado del proyecto
Proyecto personal de análisis estadístico y exploración de resultados históricos de la Quiniela.

Autor
AWilly0897

Repositorio reconstruido y actualizado en diciembre de 2026.