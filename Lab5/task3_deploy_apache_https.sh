#!/usr/bin/env bash
set -euo pipefail

# Lab 5 - Task 3: Deploy HTTPS virtual host in Apache (Ubuntu/Debian)
# Usage:
#   sudo ./task3_deploy_apache_https.sh example.com /absolute/path/to/server.crt /absolute/path/to/server.key
#   sudo ./task3_deploy_apache_https.sh webserverlab.com /absolute/path/to/server.crt /absolute/path/to/server.key
#
# Prereqs: Apache installed, site content exists under /var/www/<domain>/html

DOMAIN="${1:-}"
CERT="${2:-}"
KEY="${3:-}"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <domain> <cert.crt> <key.key>" >&2
  exit 1
fi
if [ -z "$DOMAIN" ] || [ -z "$CERT" ] || [ -z "$KEY" ]; then
  echo "Usage: sudo $0 <domain> <cert.crt> <key.key>" >&2
  exit 1
fi
if [ ! -f "$CERT" ] || [ ! -f "$KEY" ]; then
  echo "Cert or key file not found." >&2
  exit 1
fi

CONF="/etc/apache2/sites-available/${DOMAIN}-ssl.conf"
DOCROOT="/var/www/${DOMAIN}/html"
mkdir -p "$DOCROOT"
if [ ! -f "$DOCROOT/index.html" ]; then
  cat > "$DOCROOT/index.html" <<HTML
<html><head><title>${DOMAIN} (HTTPS)</title></head>
<body><h1>${DOMAIN} is served over HTTPS</h1></body></html>
HTML
fi

cat > "$CONF" <<APACHE
<IfModule mod_ssl.c>
<VirtualHost *:443>
    ServerAdmin admin@${DOMAIN}
    ServerName ${DOMAIN}
    ServerAlias www.${DOMAIN}
    DocumentRoot ${DOCROOT}
    ErrorLog \${APACHE_LOG_DIR}/${DOMAIN}_ssl_error.log
    CustomLog \${APACHE_LOG_DIR}/${DOMAIN}_ssl_access.log combined

    SSLEngine on
    SSLCertificateFile ${CERT}
    SSLCertificateKeyFile ${KEY}
</VirtualHost>
</IfModule>
APACHE

a2enmod ssl
a2ensite "$(basename "$CONF")"
apache2ctl configtest
systemctl restart apache2

echo "[+] HTTPS vhost deployed for ${DOMAIN}"
echo "    Visit: https://${DOMAIN}"
