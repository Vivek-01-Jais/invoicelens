#!/usr/bin/env bash
# WHAT: one-shot InvoiceLens deployment on a fresh Ubuntu 22.04/24.04 AWS EC2 instance.
# WHY: runs FastAPI + Tesseract (eng+hin) + built React UI on a free-tier t3.micro/t2.micro VM.
# RUN: upload frontend/dist via WinSCP first (or run with Node installed), then:
#   bash ~/invoicelens/deploy/aws_ubuntu_setup.sh
set -euo pipefail

APP_DIR=/home/ubuntu/invoicelens
WEB_DIR=/var/www/invoicelens

echo "== 1/6 System packages (Python venv, Tesseract + Hindi, Nginx) =="
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv python3-pip \
    tesseract-ocr tesseract-ocr-hin nginx git

echo "== 2/6 1 GB swap (safety on 1 GB free-tier RAM) =="
if [ ! -f /swapfile ]; then
  sudo fallocate -l 1G /swapfile
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi

echo "== 3/6 Source code =="
if [ ! -d "$APP_DIR/.git" ]; then
  git clone https://github.com/Vivek-01-Jais/invoicelens.git "$APP_DIR"
else
  git -C "$APP_DIR" pull --ff-only
fi

echo "== 4/6 Backend virtualenv + systemd service =="
cd "$APP_DIR/backend"
python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
deactivate

sudo tee /etc/systemd/system/invoicelens.service >/dev/null <<EOF
[Unit]
Description=InvoiceLens FastAPI backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=$APP_DIR/backend
Environment=TESSERACT_LANG=eng+hin
ExecStart=$APP_DIR/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable --now invoicelens

echo "== 5/6 Frontend static build =="
if [ -d "$APP_DIR/frontend/dist" ]; then
  echo "using frontend/dist (uploaded via WinSCP)"
elif command -v npm >/dev/null 2>&1; then
  (cd "$APP_DIR/frontend" && npm install && npm run build)
else
  echo "ERROR: upload your local frontend/dist folder via WinSCP to $APP_DIR/frontend/dist and re-run."
  exit 1
fi
sudo mkdir -p "$WEB_DIR"
sudo cp -r "$APP_DIR/frontend/dist/." "$WEB_DIR/"

echo "== 6/6 Nginx reverse proxy (UI + /api -> 127.0.0.1:8000) =="
sudo tee /etc/nginx/sites-available/invoicelens >/dev/null <<EOF
server {
    listen 80;
    server_name _;
    client_max_body_size 20M;

    root $WEB_DIR;
    index index.html;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_read_timeout 180s;
    }
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
    }
    location / {
        try_files \$uri \$uri/ /index.html;
    }
}
EOF
sudo ln -sf /etc/nginx/sites-available/invoicelens /etc/nginx/sites-enabled/invoicelens
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

echo "== Verify =="
sleep 3
curl -fsS http://127.0.0.1:8000/health && echo
curl -fsS -o /dev/null -w "UI HTTP %{http_code}\n" http://127.0.0.1/
echo "DONE. Open http://<EC2-public-IP>/ in your browser."
