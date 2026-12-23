#!/usr/bin/env bash
set -euo pipefail

# Lab 6 - Task 1: Redirect HTTP -> HTTPS using mod_rewrite (Apache)
# Usage: sudo ./task1_force_https_rewrite.sh example.com

DOMAIN="${1:-example.com}"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <domain>" >&2
  exit 1
fi

CONF="/etc/apache2/sites-available/${DOMAIN}.conf"
DOCROOT="/var/www/${DOMAIN}/html"
mkdir -p "$DOCROOT"

cat > "$CONF" <<APACHE
<VirtualHost *:80>
    ServerAdmin admin@${DOMAIN}
    ServerName ${DOMAIN}
    ServerAlias www.${DOMAIN}
    DocumentRoot ${DOCROOT}

    RewriteEngine On
    RewriteCond %{HTTPS} !=on
    RewriteRule ^/?(.*) https://%{SERVER_NAME}/\$1 [R=301,L]

    ErrorLog \${APACHE_LOG_DIR}/${DOMAIN}_error.log
    CustomLog \${APACHE_LOG_DIR}/${DOMAIN}_access.log combined
</VirtualHost>
APACHE

a2enmod rewrite
a2ensite "${DOMAIN}.conf"
apache2ctl configtest
systemctl restart apache2

echo "[+] HTTP->HTTPS redirect configured for ${DOMAIN}"
echo "    Test: http://${DOMAIN} (should redirect to https://${DOMAIN})"
