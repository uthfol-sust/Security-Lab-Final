#!/usr/bin/env bash
set -euo pipefail

# Lab 6 - Task 3: Apache auth backed by MySQL (mod_authn_dbd)
# Usage:
#   sudo ./task3_mysql_auth.sh setup-db
#   sudo ./task3_mysql_auth.sh add-user sammy "sammys_password"
#   sudo ./task3_mysql_auth.sh configure-apache example.com
#
# Notes:
# - MySQL root password assumed 'cse' per lab; override with MYSQL_ROOT_PW env.
# - Requires Ubuntu/Debian packages: mysql-server, libaprutil1-dbd-mysql, apache2-utils

ACTION="${1:-}"
ARG2="${2:-}"
ARG3="${3:-}"
DB_NAME="apache"
DB_USER="root"
DB_PASS="${MYSQL_ROOT_PW:-cse}"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo $0 <setup-db|add-user|configure-apache> [args...]" >&2
  exit 1
fi

case "$ACTION" in
  setup-db)
    apt-get update
    apt-get install -y mysql-server libaprutil1-dbd-mysql apache2-utils
    systemctl enable --now mysql

    mysql -u "$DB_USER" -p"$DB_PASS" <<SQL
CREATE DATABASE IF NOT EXISTS ${DB_NAME};
USE ${DB_NAME};
CREATE TABLE IF NOT EXISTS users (
  username VARCHAR(30) PRIMARY KEY,
  password VARCHAR(512) NOT NULL
);
SQL
    echo "[+] MySQL database '${DB_NAME}' and table 'users' ready."
    ;;

  add-user)
    USER_NAME="${ARG2:?username required}"
    PLAIN_PW="${ARG3:?password required}"
    # Generate SHA hash in Apache htpasswd format and extract the {SHA}... part
    HASH_LINE="$(htpasswd -bns "$USER_NAME" "$PLAIN_PW")"
    HASH_ONLY="${HASH_LINE#*:}"
    SQL_USER_NAME="${USER_NAME//\'/\'\'}"
    SQL_HASH="${HASH_ONLY//\'/\'\'}"
    mysql -u "$DB_USER" -p"$DB_PASS" <<SQL
USE ${DB_NAME};
REPLACE INTO users (username, password) VALUES ('${SQL_USER_NAME}', '${SQL_HASH}');
SQL
    echo "[+] Added/updated user ${USER_NAME} (hash: ${HASH_ONLY})"
    ;;

  configure-apache)
    DOMAIN="${ARG2:-example.com}"
    CONF="/etc/apache2/sites-available/${DOMAIN}-ssl.conf"
    if [ ! -f "$CONF" ]; then
      echo "Missing $CONF. Run Lab 5 task 3 first." >&2
      exit 1
    fi

    a2enmod dbd authn_dbd socache_shmcb authn_socache

    # Replace any existing Directory auth block for the domain with DBD-based auth
    python3 - "$CONF" "$DOMAIN" "$DB_NAME" "$DB_USER" "$DB_PASS" <<'PY'
import sys, re
path, domain, db, user, pw = sys.argv[1:6]
conf = open(path).read()
block = f"""
DBDriver mysql
DBDParams "dbname={db} user={user} pass={pw}"
DBDMin 4
DBDKeep 8
DBDMax 20
DBDExptime 300
<Directory "/var/www/{domain}/html">
  AuthType Basic
  AuthName "My Server"
  AuthBasicProvider socache dbd
  AuthnCacheProvideFor dbd
  AuthnCacheContext my-server
  Require valid-user
  AuthDBDUserPWQuery "SELECT password FROM users WHERE username = %s"
</Directory>
"""
# remove previous Directory block(s)
conf2 = re.sub(r'\s*<Directory\s+"/var/www/[^"]+">.*?</Directory>\s*', '\n', conf, flags=re.S)
conf2 = re.sub(r'\s*DBDriver.*?DBDExptime\s+\d+\s*', '\n', conf2, flags=re.S)
conf2 = conf2.replace('</VirtualHost>', block + '</VirtualHost>', 1)
open(path, 'w').write(conf2)
print('updated')
PY

    apache2ctl configtest
    systemctl restart apache2
    echo "[+] Apache MySQL auth configured for ${DOMAIN}"
    ;;

  *)
    echo "Usage:" >&2
    echo "  sudo $0 setup-db" >&2
    echo "  sudo $0 add-user <username> <password>" >&2
    echo "  sudo $0 configure-apache <domain>" >&2
    exit 1
    ;;
esac
