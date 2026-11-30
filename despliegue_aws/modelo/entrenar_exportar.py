"""Exporta el modelo final del Avance II (SVM con kernel RBF) para desplegarlo en AWS.

Reproduce el mismo procedimiento del notebook Proyecto_Integrador_Avance_II_HidroClima.ipynb:
- 13 predictores medidos el día actual; el mes se convierte en seno y coseno.
- Estandarización + SVC(kernel="rbf", C=10, gamma=0.01, class_weight="balanced").
- Umbral de decisión elegido en validación (2021-2022) maximizando F1.
- Reentrenamiento con 2015-2022 y comprobación en prueba (2023-2025).

También exporta el Random Forest del Entregable 3 de Big Data, que se usa solo para
mostrar el nivel de probabilidad (baja / media / alta) como complemento.

Uso:
    python entrenar_exportar.py ruta/hidroclima_mazar_preparado.csv salida/modelo_hidroclima.joblib
"""
import sys
from datetime import date

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score, accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PREDICTORES = ["precipitacion", "precip_max", "horas_precipitacion", "humedad_media", "nubosidad_media",
               "temp_max", "temp_min", "presion_media", "radiacion", "viento_max", "caudal", "lluvia_7d", "mes"]
COLUMNAS_SVM = [c for c in PREDICTORES if c != "mes"] + ["mes_sin", "mes_cos"]


def preparar_svm(X: pd.DataFrame) -> pd.DataFrame:
    """Mismo preprocesamiento del Avance II: el mes pasa a seno y coseno."""
    X = X.copy()
    X["mes_sin"] = np.sin(2 * np.pi * X["mes"] / 12)
    X["mes_cos"] = np.cos(2 * np.pi * X["mes"] / 12)
    return X[COLUMNAS_SVM]


def elegir_umbral(y, puntajes):
    candidatos = np.unique(np.quantile(puntajes, np.arange(0.05, 0.951, 0.01)))
    f1s = [f1_score(y, (puntajes >= u).astype(int), zero_division=0) for u in candidatos]
    return float(max(u for u, f in zip(candidatos, f1s) if f == max(f1s)))


def main(ruta_csv, ruta_salida):
    df = pd.read_csv(ruta_csv, parse_dates=["fecha"])
    assert df.shape == (4011, 16) and df["lluvia_manana"].sum() == 1322

    objetivo = df["fecha"] + pd.Timedelta(days=1)
    tr = objetivo < "2021-01-01"
    val = ~tr & (objetivo < "2023-01-01")
    te = objetivo >= "2023-01-01"
    X, y = df[PREDICTORES], df["lluvia_manana"]

    # SVM: umbral en validación, reentrenamiento con 2015-2022
    def nueva_svm():
        return make_pipeline(StandardScaler(), SVC(kernel="rbf", C=10, gamma=0.01, class_weight="balanced"))

    svm = nueva_svm().fit(preparar_svm(X[tr]), y[tr])
    umbral = elegir_umbral(y[val], svm.decision_function(preparar_svm(X[val])))
    svm = nueva_svm().fit(preparar_svm(X[tr | val]), y[tr | val])
    pred = (svm.decision_function(preparar_svm(X[te])) >= umbral).astype(int)
    metricas = {"accuracy": accuracy_score(y[te], pred), "precision": precision_score(y[te], pred),
                "recall": recall_score(y[te], pred), "f1": f1_score(y[te], pred)}
    print(f"SVM  umbral={umbral:.3f}  prueba 2023-2025: " + ", ".join(f"{k}={v:.3f}" for k, v in metricas.items()))
    assert abs(metricas["f1"] - 0.657) < 0.005, "El F1 no coincide con el del Avance II"

    # Random Forest del Entregable 3 (solo para el nivel de probabilidad)
    rf = RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=5, max_features=0.5,
                                class_weight="balanced", random_state=314, n_jobs=-1).fit(X[tr | val], y[tr | val])

    # Días reales del periodo de prueba (2023-2025), que el modelo no vio al entrenarse.
    # La app carga uno al azar y, después de predecir, muestra cuánto llovió realmente al día siguiente.
    def dia(fila):
        valores = {c: round(float(fila[c]), 2) for c in PREDICTORES}
        valores["mes"] = int(fila["mes"])
        return {"fecha": str(fila["fecha"].date()), "precip_manana_real": round(float(fila["precip_manana"]), 1),
                "lluvia_manana_real": int(fila["lluvia_manana"]), "valores": valores}
    dias_prueba = [dia(fila) for _, fila in df[te].iterrows()]

    paquete = {
        "svm": svm, "umbral": umbral, "rf": rf,
        "predictores": PREDICTORES, "columnas_svm": COLUMNAS_SVM,
        "metricas_prueba": {k: round(float(v), 3) for k, v in metricas.items()},
        "dias_prueba": dias_prueba,
        "rangos": {c: [round(float(X[c].min()), 2), round(float(X[c].max()), 2)] for c in PREDICTORES},
        "version_sklearn": sklearn.__version__, "exportado": str(date.today()),
    }
    joblib.dump(paquete, ruta_salida, compress=3)
    print("Guardado en", ruta_salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
