#!/usr/bin/env bash
set -euo pipefail

# Lab 5 - Task 2: Create certificate for a domain and run OpenSSL HTTPS test server
# Usage:
#   ./scripts/task2_issue_cert_and_run_server.sh example.com
#   ./scripts/task2_issue_cert_and_run_server.sh webserverlab.com
#
# Checkpoints:
# - For example.com: import demoCA/ca.crt into browser, open https://example.com:4433
# - For webserverlab.com: repeat with that domain

DOMAIN="${1:-example.com}"
BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
CA_DIR="$BASE_DIR/demoCA"
CONF="$BASE_DIR/openssl_lab.cnf"
OUT_DIR="$BASE_DIR/certs/$DOMAIN"

if [ ! -f "$CA_DIR/ca.crt" ] || [ ! -f "$CA_DIR/ca.key" ]; then
  echo "CA not found. Run: ./scripts/task1_become_ca.sh" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"

echo "[*] Generating RSA private key for $DOMAIN..."
openssl genrsa -des3 -out "$OUT_DIR/server.key" 1024

echo "[*] Generating CSR for $DOMAIN (set Common Name to $DOMAIN)..."
openssl req -new -key "$OUT_DIR/server.key" -out "$OUT_DIR/server.csr" \
  -config "$CONF" -subj "/CN=$DOMAIN"

echo "[*] Signing CSR with local CA..."
# Make a temp config that sets SAN for the requested domain
TMP_CONF="$(mktemp)"
sed "s/DNS\\.1 = .*/DNS.1 = $DOMAIN/; s/DNS\\.2 = .*/DNS.2 = www.$DOMAIN/" "$CONF" > "$TMP_CONF"
cd "$BASE_DIR"
openssl ca -batch -notext -in "$OUT_DIR/server.csr" -out "$OUT_DIR/server.crt" \
  -cert "$CA_DIR/ca.crt" -keyfile "$CA_DIR/ca.key" \
  -config "$TMP_CONF" -extensions server_cert
rm -f "$TMP_CONF"

echo "[*] Creating combined PEM for openssl s_server..."
cp "$OUT_DIR/server.key" "$OUT_DIR/server.pem"
cat "$OUT_DIR/server.crt" >> "$OUT_DIR/server.pem"

echo "[+] Certificate created for $DOMAIN in $OUT_DIR"
echo "[*] Starting test HTTPS server on port 4433 (Ctrl+C to stop)..."
echo "    Open: https://$DOMAIN:4433/"
cd "$OUT_DIR"
openssl s_server -cert server.pem -www -accept 4433
