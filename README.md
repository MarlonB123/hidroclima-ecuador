# HidroClima Ecuador

**Pipeline de Datos para la Predicción de Lluvias en Zonas de Interés Hidroeléctrico**

Proyecto Integrador, Sexto Semestre  
Ingeniería en Sistemas de la Información, Universidad Internacional del Ecuador (UIDE)

## Descripción

HidroClima Ecuador es un prototipo académico que obtiene datos meteorológicos históricos desde la API de Open-Meteo para dos zonas de interés hidroeléctrico de la vertiente amazónica del Ecuador: la captación de Coca Codo Sinclair y el embalse Mazar. Los datos se limpian, transforman y almacenan mediante un pipeline ETL en Google Colab, y se utilizan para entrenar y comparar modelos de Machine Learning que predicen la ocurrencia de lluvia al día siguiente. Los resultados se presentan en un dashboard.

El proyecto integra las asignaturas de Desarrollo de Proyectos de Sistemas de Información, Tendencias en Tecnologías Emergentes y Modelos de Negocios Digitales, Prácticas y Herramientas de Big Data, Machine Learning y Ciberseguridad.

## Tecnologías

- Python y Google Colab
- API Historical Weather de Open-Meteo
- Pandas
- Scikit-learn
- FastAPI, HTML, CSS y JavaScript
- AWS: Amazon S3, Amazon EC2 e IAM
- Git y GitHub

## Avance III: Despliegue en AWS

El modelo final de clasificación del Avance II (SVM con kernel RBF) quedó desplegado en AWS. Está guardado en Amazon S3 y lo usa una aplicación FastAPI con frontend en HTML, CSS y JavaScript que corre en Amazon EC2. La instancia accede al bucket mediante un rol de IAM. El código y las instrucciones están en [`despliegue_aws/`](despliegue_aws/).

## Autores

- Zayo Vieria: Product Owner
- Marlon Benavides: Scrum Master
- Martin Andrade: Equipo de Desarrollo
