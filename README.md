# Análisis interactivo de la actividad sísmica mundial (1965–2016)

## Información académica

- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD).
- **Programa:** Ingeniería Multimedia.
- **Curso:** Programación para el análisis de datos.
- **Código del curso:** 203008069.
- **Actividad:** Tarea 4 – Comunicación de resultados mediante dashboard interactivo.
- **Estudiante:** Oscar Eduardo Losada Tocora.
- **Año:** 2026.

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado en Python y Streamlit, basado en el análisis exploratorio de datos realizado durante la Tarea 3.

Su propósito es facilitar la exploración, visualización e interpretación de los registros de terremotos ocurridos entre 1965 y 2016, comunicando los resultados estadísticos de manera clara y comprensible para una audiencia no técnica.

## Objetivo

Comunicar los principales hallazgos del análisis de datos sobre la actividad sísmica mundial mediante una aplicación interactiva que facilite la exploración de la información y la comprensión de los resultados.

## Conjunto de datos

- **Nombre:** Significant Earthquakes, 1965–2016.
- **Fuente:** United States Geological Survey (USGS) – Kaggle.
- **Registros de terremotos analizados:** 23.232.
- **Periodo:** 1965–2016.
- **Licencia del dataset:** CC0 – Dominio público.

[Consultar el dataset original](https://www.kaggle.com/datasets/usgs/earthquake-database)

## Funcionalidades del dashboard

### 1. Exploración de datos

- Filtro por tipo de magnitud.
- Filtro por rango de profundidad.
- Cantidad de terremotos.
- Magnitud promedio.
- Desviación estándar.
- Tabla interactiva de registros.

### 2. Visualizaciones

- Gráfico de frecuencia por tipo de magnitud.
- Gráfico circular de categorías de profundidad.
- Diagrama de caja de las profundidades.

### 3. Validación estadística

- Comparación de profundidades promedio entre los grupos MB y MS.
- Prueba t de Welch.
- Interpretación de los resultados.

### 4. Hallazgos y recomendaciones

- Narrativa analítica dirigida a una audiencia no técnica.
- Diagrama de caja comparativo MB y MS.
- Histograma de magnitudes.
- Gráfico de dispersión entre magnitud y profundidad.
- Recomendaciones y limitaciones del análisis.

## Principales resultados

| Indicador | Resultado |
|---|---:|
| Terremotos analizados | 23.232 |
| Magnitud promedio | 5,88 |
| Desviación estándar de magnitud | 0,42 |
| Profundidad promedio | 71,31 km |
| Mediana de profundidad | 33 km |
| Profundidad promedio MB | 85,36 km |
| Profundidad promedio MS | 30,14 km |
| Correlación magnitud-profundidad | 0,0232 |

Los resultados muestran una relación lineal muy débil entre la magnitud y la profundidad de los terremotos, sin que esto permita afirmar independencia o causalidad entre las variables.

## Tecnologías utilizadas

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- GitHub

## Estructura del repositorio

- `app.py`: código principal del dashboard.
- `database.csv`: conjunto de datos original.
- `requirements.txt`: dependencias necesarias.
- `README.md`: documentación del proyecto.
- `.gitignore`: exclusión de archivos innecesarios.

## Ejecución local

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar la aplicación:

```bash
python -m streamlit run app.py
```

## Aplicación en línea

Publicación en Streamlit Community Cloud pendiente.

## Uso de inteligencia artificial

Durante el desarrollo del proyecto se utilizaron Google Gemini y ChatGPT como herramientas de apoyo en los siguientes ejercicios:

- IA T4-A: comparación de prompts para generación del dashboard.
- IA T4-B: revisión y optimización del código.
- IA T4-C: evaluación crítica de la comunicación de resultados estadísticos.

Las recomendaciones generadas por estas herramientas fueron evaluadas, adaptadas y verificadas mediante pruebas de funcionamiento.

## Limitaciones

El análisis corresponde a un conjunto histórico de datos comprendido entre 1965 y 2016. Los resultados permiten comprender las características de los terremotos registrados, pero no predecir futuros eventos ni establecer relaciones de causalidad.

## Autor

Oscar Eduardo Losada Tocora.

Universidad Nacional Abierta y a Distancia – UNAD.

2026.
