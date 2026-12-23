#!/usr/bin/env bash
set -euo pipefail

# Lab 7 (Web Lab 1) - Task 2: Virtual hosts (example.com + anothervhost.com)
# Usage:
#   sudo ./task2_virtual_hosts.sh setup example.com
#   sudo ./task2_virtual_hosts.sh setup anothervhost.com
#   sudo ./task2_virtual_hosts.sh disable-default

ACTION="${1:-setup}"
DOMAIN="${2:-example.com}"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <setup|disable-default> [domain]" >&2
  exit 1
fi

setup_site() {
  local domain="$1"
  local root="/var/www/${domain}/html"
  mkdir -p "$root"
  chown -R "$SUDO_USER":"$SUDO_USER" "/var/www/${domain}" 2>/dev/null || true
  chmod -R 755 "/var/www/${domain}"

  cat > "$root/index.html" <<HTML
<html>
  <head><title>Welcome to ${domain}!</title></head>
  <body>
    <h1>Success! The ${domain} server block is working!</h1>
  </body>
</html>
HTML

  cat > "/etc/apache2/sites-available/${domain}.conf" <<APACHE
<VirtualHost *:80>
    ServerAdmin admin@${domain}
    ServerName ${domain}
    ServerAlias www.${domain}
    DocumentRoot /var/www/${domain}/html
    ErrorLog \${APACHE_LOG_DIR}/${domain}_error.log
    CustomLog \${APACHE_LOG_DIR}/${domain}_access.log combined
</VirtualHost>
APACHE

  a2ensite "${domain}.conf"
  apache2ctl configtest
  systemctl reload apache2
  echo "[+] Virtual host configured: http://${domain}"
}

case "$ACTION" in
  setup)
    setup_site "$DOMAIN"
    ;;
  disable-default)
    a2dissite 000-default.conf || true
    apache2ctl configtest
    systemctl reload apache2
    echo "[+] Default site disabled."
    ;;
  *)
    echo "Usage: sudo $0 <setup|disable-default> [domain]" >&2
    exit 1
    ;;
esac
