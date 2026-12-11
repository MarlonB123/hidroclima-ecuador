# HidroClima Ecuador

**Pipeline de datos para predecir lluvia importante en la cuenca del río Paute**

Proyecto Integrador, Sexto Semestre
Ingeniería en Sistemas de la Información, Universidad Internacional del Ecuador (UIDE)

## Descripción

HidroClima Ecuador es un prototipo académico que predice si al día siguiente caerán **6 mm o más de lluvia** en la cuenca del río Paute, que alimenta al embalse de la hidroeléctrica Mazar.

El pipeline descarga el clima diario de seis puntos de la cuenca (Cajas, Chiquintad, Cuenca, Azogues, Gualaceo y Mazar) y el caudal del río Paute desde las APIs de Open-Meteo, entre 2015 y 2025. Luego limpia, integra y valida los datos en Google Colab y genera un dataset de 4.011 días. Con ese dataset se entrenan y comparan tres modelos de clasificación. Los resultados se presentan en un dashboard y el modelo final se ofrece en una aplicación web desplegada en AWS. El caudal real de Mazar publicado por CELEC Sur se usa para comprobar la relación entre la lluvia y el agua que llega al embalse.

El umbral de 6 mm se eligió porque desde ese valor el caudal sube al menos la mitad de los días.

Es un prototipo académico: no controla infraestructura, no emite alertas oficiales y no predice el caudal ni la generación eléctrica.

El proyecto integra las asignaturas de Desarrollo de Proyectos de Sistemas de Información, Tendencias en Tecnologías Emergentes y Modelos de Negocios Digitales, Prácticas y Herramientas de Big Data, Machine Learning y Ciberseguridad.

## Resultados principales

- pandas, PySpark y DuckDB producen el mismo dataset. DuckDB fue la más rápida (0,024 s) y pandas se mantiene como herramienta principal.
- Modelos comparados: regresión logística, SVM y Random Forest, con división por fechas y prueba en 2023–2025.
- Modelo final: **SVM**, con F1 de 0,657 frente a 0,611 de la regla de persistencia.

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `data/` | Dataset preparado de la cuenca y caudal real de Mazar 2025 (CELEC Sur) |
| `notebooks/` | Notebooks de Google Colab. `HidroClima_Proyecto_Final.ipynb` reúne el pipeline completo, los modelos, el dashboard y los controles de seguridad |
| `docs/` | Documentos entregados en cada materia |
| `docs/ciberseguridad/` | Fases de Ciberseguridad |
| `despliegue_aws/` | Aplicación FastAPI y scripts del despliegue en AWS |

## Tecnologías

- Python y Google Colab
- APIs de Open-Meteo (Historical Weather y Flood) y datos de hidrología de CELEC Sur
- pandas, PySpark y DuckDB
- scikit-learn y Plotly
- FastAPI, HTML, CSS y JavaScript
- AWS: Amazon S3, Amazon EC2 e IAM
- Git, GitHub y Trello

## Despliegue en AWS

El modelo SVM está guardado en Amazon S3 y lo usa una aplicación FastAPI con frontend en HTML, CSS y JavaScript que corre en Amazon EC2. La instancia accede al bucket con un rol de IAM, sin claves en el código. El código y las instrucciones están en [`despliegue_aws/`](despliegue_aws/).

## Flujo de trabajo

Cada integrante trabaja en una rama propia (`nombre/tema`). Los cambios entran a `main` por Pull Request, con la revisión de otro integrante, y se integran con un merge commit para conservar la autoría.

Gestión del proyecto: [tablero de Trello](https://trello.com/b/qpNd0I8z)

## Autores

- Zayo Vieira: Product Owner y desarrollo
- Marlon Benavides: Scrum Master y desarrollo
- Martin Andrade: Equipo de Desarrollo
