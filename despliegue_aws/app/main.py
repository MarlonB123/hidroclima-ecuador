"""HidroClima Ecuador · API de predicción (Proyecto Integrador, Avance III).

Al iniciar, descarga el modelo desde Amazon S3 usando el rol IAM de la instancia EC2
(no hay credenciales en el código) y lo carga en memoria. Sirve también el frontend.

Variables de entorno:
    BUCKET_MODELO   bucket de S3 donde está el modelo
    CLAVE_MODELO    ruta del archivo dentro del bucket (por defecto modelos/modelo_hidroclima.joblib)
    AWS_REGION      región del bucket (por defecto us-east-2)
    MODELO_LOCAL    (opcional, solo para pruebas locales) ruta de un .joblib ya descargado
"""
import os
import random
import tempfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BUCKET = os.getenv("BUCKET_MODELO", "")
CLAVE = os.getenv("CLAVE_MODELO", "modelos/modelo_hidroclima.joblib")
REGION = os.getenv("AWS_REGION", "us-east-2")
ESTATICOS = Path(__file__).parent / "static"


def cargar_modelo():
    local = os.getenv("MODELO_LOCAL")
    if local:
        return joblib.load(local), f"archivo local {local}"
    import boto3  # usa automáticamente el rol IAM asociado a la instancia EC2
    destino = Path(tempfile.gettempdir()) / "modelo_hidroclima.joblib"
    boto3.client("s3", region_name=REGION).download_file(BUCKET, CLAVE, str(destino))
    return joblib.load(destino), f"s3://{BUCKET}/{CLAVE}"


MODELO, ORIGEN = cargar_modelo()
app = FastAPI(title="HidroClima Ecuador API", version="1.0",
              description="Predice si mañana lloverán 6 mm o más en la cuenca del río Paute (embalse Mazar).")


class DatosDia(BaseModel):
    """Condiciones medidas HOY en la cuenca (promedio de los 6 puntos de Open-Meteo)."""
    precipitacion: float = Field(..., ge=0, le=200, description="Lluvia promedio de la cuenca hoy (mm)")
    precip_max: float = Field(..., ge=0, le=300, description="Lluvia del punto más lluvioso hoy (mm)")
    horas_precipitacion: float = Field(..., ge=0, le=24, description="Horas con lluvia (h)")
    humedad_media: float = Field(..., ge=0, le=100, description="Humedad relativa media (%)")
    nubosidad_media: float = Field(..., ge=0, le=100, description="Nubosidad media (%)")
    temp_max: float = Field(..., ge=-10, le=40, description="Temperatura máxima (°C)")
    temp_min: float = Field(..., ge=-15, le=35, description="Temperatura mínima (°C)")
    presion_media: float = Field(..., ge=950, le=1080, description="Presión media a nivel del mar (hPa)")
    radiacion: float = Field(..., ge=0, le=40, description="Radiación solar (MJ/m²)")
    viento_max: float = Field(..., ge=0, le=150, description="Viento máximo (km/h)")
    caudal: float = Field(..., gt=0, le=5000, description="Caudal del río Paute (m³/s)")
    lluvia_7d: float = Field(..., ge=0, le=1500, description="Lluvia acumulada de los últimos 7 días (mm)")
    mes: int = Field(..., ge=1, le=12, description="Mes (1 a 12)")


def nivel_probabilidad(p):
    # Mismos cortes del Entregable 3 de Big Data: baja < 0,4 ≤ media < 0,6 ≤ alta
    return "baja" if p < 0.4 else ("media" if p < 0.6 else "alta")


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(ESTATICOS / "index.html")


@app.get("/api/salud")
def salud():
    return {"estado": "ok", "modelo_cargado_desde": ORIGEN}


@app.get("/api/info")
def info():
    return {"modelo": "SVM con kernel RBF (C=10, gamma=0,01)", "modelo_cargado_desde": ORIGEN,
            "umbral_decision": round(MODELO["umbral"], 3), "metricas_prueba_2023_2025": MODELO["metricas_prueba"],
            "predictores": MODELO["predictores"], "dias_de_prueba_disponibles": len(MODELO["dias_prueba"]),
            "rangos_historicos": MODELO["rangos"]}


@app.get("/api/dia-real")
def dia_real():
    """Devuelve un día real al azar del periodo de prueba 2023-2025 (no usado para entrenar)."""
    return random.choice(MODELO["dias_prueba"])


@app.post("/api/predecir")
def predecir(datos: DatosDia):
    fila = pd.DataFrame([datos.model_dump()])[MODELO["predictores"]]
    x_svm = fila.assign(mes_sin=np.sin(2 * np.pi * fila["mes"] / 12),
                        mes_cos=np.cos(2 * np.pi * fila["mes"] / 12))[MODELO["columnas_svm"]]
    puntaje = float(MODELO["svm"].decision_function(x_svm)[0])
    lluvia = puntaje >= MODELO["umbral"]
    prob_rf = float(MODELO["rf"].predict_proba(fila)[0, 1])
    fuera_de_rango = [c for c, (lo, hi) in MODELO["rangos"].items() if not lo <= fila.iloc[0][c] <= hi]
    return {
        "lluvia_importante_manana": bool(lluvia),
        "prediccion": 1 if lluvia else 0,
        "mensaje": ("Mañana se esperan 6 mm o más de lluvia en la cuenca del Paute" if lluvia
                    else "Mañana se esperan menos de 6 mm de lluvia en la cuenca del Paute"),
        "puntaje_svm": round(puntaje, 3),
        "umbral": round(MODELO["umbral"], 3),
        "probabilidad_random_forest": round(prob_rf, 3),
        "nivel_probabilidad": nivel_probabilidad(prob_rf),
        "valores_fuera_del_rango_historico": fuera_de_rango,
        "modelo_cargado_desde": ORIGEN,
    }


app.mount("/static", StaticFiles(directory=ESTATICOS), name="static")
