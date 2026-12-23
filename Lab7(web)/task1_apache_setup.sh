#!/usr/bin/env bash
set -euo pipefail

# Lab 7 (Web Lab 1) - Task 1: Install Apache and configure basic access
# Usage: sudo ./task1_apache_setup.sh

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0" >&2
  exit 1
fi

apt update
apt install -y apache2

# Firewall (UFW) - allow Apache profile
if command -v ufw >/dev/null 2>&1; then
  ufw allow 'Apache' || true
  ufw status || true
fi

systemctl enable --now apache2
systemctl status apache2 --no-pager | sed -n '1,12p'

# Map lab domains to localhost for local testing
for host in webserverlab.com example.com anothervhost.com; do
  if ! grep -qE "[[:space:]]${host}$" /etc/hosts; then
    echo "127.0.0.1 ${host}" >> /etc/hosts
  fi
done

echo "[+] Apache installed. Test: http://localhost or http://webserverlab.com"
