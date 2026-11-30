# Avance III · Despliegue del modelo en AWS

En este avance se despliega el modelo final del Avance II, una SVM con kernel RBF que obtuvo F1 = 0,657 en el periodo de prueba 2023–2025. El modelo predice si **mañana lloverán 6 mm o más** en la cuenca del río Paute (embalse Mazar) a partir de 13 variables del día actual. Se guarda en Amazon S3 y lo usa una aplicación FastAPI que corre en Amazon EC2.

## Arquitectura

```text
Navegador ──HTTP 80──▶ EC2 (FastAPI + uvicorn)
                         │  sirve el frontend HTML/CSS/JS
                         │  POST /api/predecir → SVM
                         ▼
                  Rol IAM HidroClimaEC2Role (solo lectura)
                         ▼
                  S3: modelo_hidroclima.joblib + hidroclima-app.tar.gz
```

La API descarga el modelo desde S3 al iniciar, usando las credenciales temporales del rol IAM de la instancia. **No hay credenciales en el código.**

## Estructura

| Ruta | Contenido |
|---|---|
| `modelo/entrenar_exportar.py` | Reproduce la SVM del Avance II con `data/hidroclima_mazar_preparado.csv` y comprueba que el F1 sea 0,657. Exporta con `joblib` el modelo, el umbral de decisión (−0,028), los días reales de prueba 2023–2025 y el Random Forest del Entregable 3, que solo se usa para mostrar el nivel de probabilidad. |
| `app/main.py` | API FastAPI. Endpoints: `GET /`, `GET /api/info`, `GET /api/dia-real`, `GET /api/salud`, `POST /api/predecir` y la documentación automática en `/docs`. |
| `app/static/` | Frontend en HTML, CSS y JavaScript, servido por la misma aplicación FastAPI. Muestra un formulario con los 13 campos, la predicción y, si se carga un día real, la comparación con la lluvia observada. |
| `despliegue/user_data.sh` | Script de arranque de EC2 (Amazon Linux 2023). Instala Python 3.11, descarga la app desde S3 y deja el servicio systemd `hidroclima` escuchando en el puerto 80. Se ejecuta en cada arranque. |

## Recursos en AWS (us-east-2)

| Servicio | Recurso |
|---|---|
| S3 | Bucket `hidroclima-modelo-254654103692` con `modelo_hidroclima.joblib` y `hidroclima-app.tar.gz`. Acceso público bloqueado y cifrado AES-256. |
| IAM | Rol `HidroClimaEC2Role` con el perfil de instancia `HidroClimaEC2Profile`. Solo permite `s3:GetObject` y `s3:ListBucket` sobre ese bucket. |
| EC2 | Instancia `hidroclima-app` (t3.micro, Amazon Linux 2023). Security group `hidroclima-web-sg`: HTTP 80 abierto, SSH solo desde EC2 Instance Connect. |

## Ejecución local

Desde esta carpeta:

```bash
pip install -r requirements.txt
python modelo/entrenar_exportar.py ../data/hidroclima_mazar_preparado.csv modelo_hidroclima.joblib
cd app && MODELO_LOCAL=../modelo_hidroclima.joblib uvicorn main:app --port 8000
```

Luego se abre http://localhost:8000.

## Actualizar la aplicación en AWS

```bash
tar czf hidroclima-app.tar.gz app/main.py app/static requirements.txt
```

1. Subir `hidroclima-app.tar.gz` y, si cambió, `modelo_hidroclima.joblib` a la raíz del bucket.
2. Reiniciar la instancia. Al arrancar descarga la versión nueva. Un reinicio mantiene la IP pública; detener y volver a encender la instancia la cambia.

Los archivos `.joblib` y `.tar.gz` no se versionan: se generan con los comandos de arriba y se guardan en S3.

Al terminar las pruebas hay que **detener la instancia EC2** para no generar costos.
