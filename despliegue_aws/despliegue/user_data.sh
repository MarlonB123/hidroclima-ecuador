#!/bin/bash
# User data de la instancia EC2 (Amazon Linux 2023).
# Se registra como MIME con cloud-config `cloud_final_modules: [[scripts-user, always]]`, así que corre en CADA arranque:
# para actualizar la app basta con subir el nuevo tar.gz a S3 y reiniciar la instancia.
# El rol IAM HidroClimaEC2Role da a la instancia permiso de lectura sobre el bucket: no hay credenciales aquí.
set -euxo pipefail
BUCKET=hidroclima-modelo-254654103692
REGION=us-east-2

command -v python3.11 || dnf install -y python3.11 python3.11-pip
mkdir -p /opt/hidroclima && cd /opt/hidroclima

# Descarga el código de la aplicación desde S3 (reintenta hasta que el archivo exista)
until aws s3 cp "s3://$BUCKET/hidroclima-app.tar.gz" . --region "$REGION"; do sleep 20; done
tar xzf hidroclima-app.tar.gz
[ -d venv ] || python3.11 -m venv venv
venv/bin/pip install --no-cache-dir -r requirements.txt

# Servicio que levanta FastAPI en el puerto 80; la API descarga el modelo de S3 al iniciar
cat > /etc/systemd/system/hidroclima.service <<EOF
[Unit]
Description=HidroClima Ecuador - FastAPI
After=network-online.target
Wants=network-online.target

[Service]
WorkingDirectory=/opt/hidroclima/app
Environment=BUCKET_MODELO=$BUCKET
Environment=CLAVE_MODELO=modelo_hidroclima.joblib
Environment=AWS_REGION=$REGION
ExecStart=/opt/hidroclima/venv/bin/uvicorn main:app --host 0.0.0.0 --port 80
Restart=always
RestartSec=15

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable hidroclima
systemctl restart hidroclima
