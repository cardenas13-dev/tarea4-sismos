# Sismos significativos del mundo, 1965–2016 · Dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)]https://tarea4-sismos-toji3rm58iinwtynpca5ay.streamlit.app/

## Descripción

Este proyecto convierte el análisis exploratorio de datos (EDA) de la Tarea 3 del curso *Programación para el análisis de datos* (UNAD, 203008069) en un dashboard interactivo hecho con Streamlit y pensado para personas que no son expertas en estadística.

El dataset es el catálogo *Significant Earthquakes, 1965–2016* del Servicio Geológico de Estados Unidos (USGS), publicado en Kaggle: 23.412 eventos de magnitud 5,5 o más, con fecha, ubicación, profundidad y magnitud. Se eligió porque cubre más de 50 años de registro y permite ver dónde ocurren los sismos, qué tan fuertes y profundos son, y cómo cambia el registro con el tiempo.

El dashboard no es un análisis nuevo: usa los mismos datos y conclusiones de la Tarea 3. Tiene filtros laterales (tipo de evento, categoría de magnitud, profundidad y años) y cuatro secciones: exploración de datos, visualizaciones, validación estadística y hallazgos.

## Captura de pantalla

![Dashboard](captura_dashboard.png)

## Dashboard publicado

https://tarea4-sismos-toji3rm58iinwtynpca5ay.streamlit.app/

## Hallazgos principales

- Siete de cada diez eventos son de fuerza moderada (magnitud menor a 6,0); solo 40 superan magnitud 8.
- La mitad de los eventos ocurre a menos de 33 km de profundidad, con casos de hasta 700 km.
- La profundidad y la magnitud prácticamente no se relacionan (r = 0,02).
- Sismos y explosiones nucleares tienen una magnitud media casi igual (prueba t de Welch, p = 0,119: no se rechaza H0).
- Los eventos registrados por año aumentan (≈ +4,4 por año) con magnitud media estable (≈ 5,9); probablemente por mejoras en la detección, no por mayor actividad sísmica.

## Instalación y ejecución local

1. Instale Python 3.10 o superior.
2. Descargue o clone este repositorio y abra una terminal en la carpeta.
3. (Opcional) cree un entorno virtual: `python -m venv venv` y actívelo.
4. Instale las librerías: `pip install -r requirements.txt`
5. Ejecute: `streamlit run app.py`
6. Abra http://localhost:8501 en el navegador.

## Archivos

- `app.py`: código del dashboard.
- `database.csv`: datos (Kaggle, `usgs/earthquake-database`).
- `requirements.txt`: librerías.
- `.streamlit/config.toml`: tema de colores (opcional).

## Autoría

Eder Cárdenas · Grupo 13 · Programación para el análisis de datos (203008069) · Universidad Nacional Abierta y a Distancia (UNAD) · 2 de diciembre de 2026.

Datos: U.S. Geological Survey, *Significant earthquakes, 1965–2016*, Kaggle.
