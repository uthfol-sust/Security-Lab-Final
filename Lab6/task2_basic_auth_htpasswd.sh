#!/usr/bin/env bash
set -euo pipefail

# Lab 6 - Task 2: Basic Apache authentication using .htpasswd
# Usage:
#   sudo ./task2_basic_auth_htpasswd.sh example.com adduser alice
#   sudo ./task2_basic_auth_htpasswd.sh example.com init firstuser

DOMAIN="${1:-example.com}"
ACTION="${2:-init}"   # init|adduser
USER_NAME="${3:-sammy}"
HTPASSWD_FILE="/etc/apache2/.htpasswd"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <domain> [init|adduser] <username>" >&2
  exit 1
fi

if ! command -v htpasswd >/dev/null 2>&1; then
  echo "htpasswd not found. Install: sudo apt-get install apache2-utils" >&2
  exit 1
fi

if [ "$ACTION" = "init" ]; then
  htpasswd -c "$HTPASSWD_FILE" "$USER_NAME"
else
  htpasswd "$HTPASSWD_FILE" "$USER_NAME"
fi

echo "[*] Current htpasswd entries:"
cat "$HTPASSWD_FILE"

CONF="/etc/apache2/sites-available/${DOMAIN}-ssl.conf"
if [ ! -f "$CONF" ]; then
  echo "HTTPS vhost not found at $CONF. Create it (Lab 5 Task 3) first." >&2
  exit 1
fi

# Append/ensure Directory auth block (idempotent simple approach)
if ! grep -q "AuthUserFile ${HTPASSWD_FILE}" "$CONF"; then
  # Insert before closing VirtualHost
  awk -v ht="$HTPASSWD_FILE" '
    /<\/VirtualHost>/ && !done {
      print "    <Directory \"/var/www/html\">"
      print "        AuthType Basic"
      print "        AuthName \"Restricted Content\""
      print "        AuthUserFile " ht
      print "        Require valid-user"
      print "    </Directory>"
      done=1
    } { print }
  ' "$CONF" > "${CONF}.tmp" && mv "${CONF}.tmp" "$CONF"
fi

# Ensure directory matches domain docroot (common lab case /var/www/<domain>/html)
sed -i "s|<Directory \"/var/www/html\">|<Directory \"/var/www/${DOMAIN}/html\">|g" "$CONF"

apache2ctl configtest
systemctl restart apache2

echo "[+] Basic auth enabled for ${DOMAIN} using ${HTPASSWD_FILE}"
