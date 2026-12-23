#!/usr/bin/env bash
set -euo pipefail

# Lab 7 (Web Lab 1) - Task 3 (Checkpoint 5): Deploy two dynamic HTML+JS sites on two virtual hosts
# Usage:
#   sudo ./task3_deploy_dynamic_sites.sh example.com anothervhost.com

DOMAIN1="${1:-example.com}"
DOMAIN2="${2:-anothervhost.com}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <domain1> <domain2>" >&2
  exit 1
fi

deploy() {
  local domain="$1" src="$2"
  local root="/var/www/${domain}/html"
  mkdir -p "$root"
  cp "$src" "$root/index.html"
  chown -R "$SUDO_USER":"$SUDO_USER" "/var/www/${domain}" 2>/dev/null || true
  chmod -R 755 "/var/www/${domain}"

  cat > "/etc/apache2/sites-available/${domain}.conf" <<APACHE
<VirtualHost *:80>
    ServerAdmin admin@${domain}
    ServerName ${domain}
    ServerAlias www.${domain}
    DocumentRoot ${root}
    ErrorLog \${APACHE_LOG_DIR}/${domain}_error.log
    CustomLog \${APACHE_LOG_DIR}/${domain}_access.log combined
</VirtualHost>
APACHE
  a2ensite "${domain}.conf" >/dev/null
  if ! grep -qE "[[:space:]]${domain}$" /etc/hosts; then
    echo "127.0.0.1 ${domain}" >> /etc/hosts
  fi
  echo "[+] Deployed ${domain} -> ${root}/index.html"
}

deploy "$DOMAIN1" "$SCRIPT_DIR/task3_dynamic_site1_calculator.html"
deploy "$DOMAIN2" "$SCRIPT_DIR/task3_dynamic_site2_registration.html"

apache2ctl configtest
systemctl reload apache2

echo "[+] Done. Open:"
echo "    http://${DOMAIN1}"
echo "    http://${DOMAIN2}"
