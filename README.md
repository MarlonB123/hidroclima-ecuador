# HidroClima Ecuador

**Pipeline de datos para predecir lluvia importante en la cuenca del río Paute (embalse Mazar)**

Proyecto Integrador, Sexto Semestre  
Ingeniería en Sistemas de la Información, Universidad Internacional del Ecuador (UIDE)

## Descripción

HidroClima Ecuador es un prototipo académico que responde una pregunta diaria: ¿lloverán mañana 6 mm o más en la cuenca del río Paute? Ese umbral es la cantidad a partir de la cual empieza a subir el caudal que llega al embalse Mazar.

El pipeline obtiene datos abiertos de tres fuentes, los limpia, valida e integra en Google Colab, y genera un dataset de 4.011 días (2015 a 2025). Con él se entrenan modelos de clasificación, se validan con datos de 2026 que el modelo no conoció y se comprueban con el caudal real de ingreso a Mazar publicado por CELEC Sur. Los resultados se presentan en un dashboard y en una aplicación web desplegada en AWS.

El proyecto integra las asignaturas de Desarrollo de Proyectos de Sistemas de Información, Tendencias en Tecnologías Emergentes y Modelos de Negocios Digitales, Prácticas y Herramientas de Big Data, Machine Learning y Ciberseguridad.

## Fuentes de datos

- Open-Meteo Historical Weather: clima diario ERA5 de 6 puntos de la cuenca.
- Open-Meteo Flood: caudal diario estimado por GloFAS en Mazar.
- CELEC Sur: caudal real de ingreso a Mazar en 2025 y 2026.
- Open-Meteo Forecast: datos de los últimos días para predecir mañana.

## Resultados principales

- Modelo final: SVM con kernel RBF. Random Forest para el nivel de probabilidad (baja, media o alta).
- Validación con 334 días de 2026: F1 de 0,612 frente a 0,591 de la persistencia, con 78,2 % de las lluvias importantes anunciadas.
- Comparación de procesamiento con 24.108 registros: pandas 0,055 s, PySpark 4,485 s y DuckDB 0,026 s, con resultados idénticos.

## Estructura

- `notebooks/`: notebooks de Big Data y Machine Learning, y el notebook final `HidroClima_Proyecto_Final.ipynb`.
- `data/`: dataset preparado y caudal real de CELEC Sur.
- `despliegue_aws/`: aplicación FastAPI desplegada en EC2 con modelos en S3.
- `docs/`: entregables de cada asignatura y diagrama del pipeline.

## Cómo ejecutar

1. Abrir `notebooks/HidroClima_Proyecto_Final.ipynb` en Google Colab.
2. Ejecutar todas las celdas. Las librerías y sus versiones están en `requirements.txt`.

## Trabajo en equipo

Cada cambio se integra mediante Pull Request revisado por otro integrante. La planificación se lleva en Trello: https://trello.com/b/qpNd0I8z

## Autores

- Martin Andrade: Equipo de Desarrollo
- Marlon Benavides: Scrum Master
- Zayo Vieira: Product Owner
