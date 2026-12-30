#!/usr/bin/env bash
set -euo pipefail
APP_DIR="${APP_DIR:-/opt/fmbeats-clock}"
SERVICE_USER="${SUDO_USER:-$USER}"
if [[ $EUID -ne 0 ]]; then
  echo "Execute: sudo bash scripts/install.sh" >&2
  exit 1
fi
if [[ ! -f README.md || ! -d src/fmbeats_clock ]]; then
  echo "Execute a partir da raiz de um clone do FMBEATS CLOCK." >&2
  exit 1
fi
apt-get update
apt-get install -y python3 python3-venv libasound2 alsa-utils
install -d -o "$SERVICE_USER" -g "$SERVICE_USER" "$APP_DIR"
cp -a . "$APP_DIR/"
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR"
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --no-deps -r "$APP_DIR/requirements.txt"
install -m 0644 "$APP_DIR/systemd/fmbeats-clock.service" /etc/systemd/system/fmbeats-clock.service
sed -i "s|__APP_DIR__|$APP_DIR|g; s|__SERVICE_USER__|$SERVICE_USER|g" /etc/systemd/system/fmbeats-clock.service
usermod -aG audio "$SERVICE_USER" || true
systemctl daemon-reload
systemctl enable fmbeats-clock
systemctl restart fmbeats-clock
printf 'FMBEATS CLOCK instalado. Acesse http://%s:8080\n' "$(hostname -I | awk '{print $1}')"
