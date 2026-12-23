#!/usr/bin/env bash
set -euo pipefail

# Lab 5 - Task 1: Become a Certificate Authority (self-signed root CA)
# Usage: ./scripts/task1_become_ca.sh

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
CA_DIR="$BASE_DIR/demoCA"
CONF="$BASE_DIR/openssl_lab.cnf"

cd "$BASE_DIR"
mkdir -p "$CA_DIR"/{certs,crl,newcerts,private}
chmod 700 "$CA_DIR/private"
touch "$CA_DIR/index.txt"
[ -f "$CA_DIR/serial" ] || echo 1000 > "$CA_DIR/serial"

echo "[*] Generating self-signed root CA certificate..."
openssl req -new -x509 -days 3650 -newkey rsa:2048 -sha256 \
  -keyout "$CA_DIR/ca.key" -out "$CA_DIR/ca.crt" \
  -config "$CONF" -extensions v3_ca

echo "[+] CA created:"
echo "    Key : $CA_DIR/ca.key"
echo "    Cert: $CA_DIR/ca.crt"
echo "[*] Verify with: openssl x509 -noout -text -in $CA_DIR/ca.crt | head -n 20"
