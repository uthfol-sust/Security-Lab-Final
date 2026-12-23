# Lab 6 — Securing Apache Web Server (Part 2: Redirect + Auth)

## Goal
Extend the HTTPS setup from Lab 5 by:
1. forcing HTTP -> HTTPS redirect
2. adding Basic Auth (`.htpasswd`)
3. adding MySQL-backed authentication (`mod_authn_dbd`)

Manual: `Lab Manual - 6.pdf`

## Files
| File | Purpose |
|---|---|
| `task1_force_https_rewrite.sh` | Task 1: redirect HTTP traffic to HTTPS using `mod_rewrite`. |
| `task2_basic_auth_htpasswd.sh` | Task 2: protect site with Basic Auth (`.htpasswd`). |
| `task3_mysql_auth.sh` | Task 3: protect site with MySQL-backed auth (DBD). |

## Prerequisites
- Lab 5 completed (HTTPS vhost already working, e.g. `example.com-ssl.conf`)
- Ubuntu/Debian + Apache2
- `sudo` access

---

## Task 1 — Force HTTPS Redirect (5 Marks)
### Task requirement
- Make sure users cannot keep using `http://example.com`.
- Enable `mod_rewrite` and redirect HTTP (port 80) to HTTPS (port 443).
- Test config and restart Apache.

### How the solution works
- Writes/updates `/etc/apache2/sites-available/<domain>.conf` (port 80 vhost).
- Adds redirect rules:
  - `RewriteEngine On`
  - `RewriteCond %{HTTPS} !=on`
  - `RewriteRule ^/?(.*) https://%{SERVER_NAME}/$1 [R=301,L]`
- Enables module/site, tests config, restarts Apache.

### Run
```bash
cd Lab6
chmod +x task1_force_https_rewrite.sh
sudo ./task1_force_https_rewrite.sh example.com
```

### What to check
- Open `http://example.com` -> browser redirects to `https://example.com`.

---

## Task 2 — Basic Authentication with `.htpasswd` (7 Marks)
### Task requirement
- Restrict site access to authenticated users.
- Create users with `htpasswd` (`-c` for first user only).
- View `/etc/apache2/.htpasswd`.
- Configure Apache Basic Auth in HTTPS vhost and restart.

### How the solution works
- Creates/updates `/etc/apache2/.htpasswd` using `htpasswd`.
- Ensures HTTPS vhost has a `<Directory ...>` block with:
  - `AuthType Basic`
  - `AuthName "Restricted Content"`
  - `AuthUserFile /etc/apache2/.htpasswd`
  - `Require valid-user`
- Tests config and restarts Apache.

### Run
```bash
cd Lab6
chmod +x task2_basic_auth_htpasswd.sh

# first user (creates file)
sudo ./task2_basic_auth_htpasswd.sh example.com init sammy

# second user (append)
sudo ./task2_basic_auth_htpasswd.sh example.com adduser another_user
```

### What to check
- `cat /etc/apache2/.htpasswd` shows hashed users.
- Opening `https://example.com` prompts for username/password.

---

## Task 3 — MySQL-backed Authentication (8 Marks)
### Task requirement
- Install MySQL and required Apache modules.
- Create DB `apache` and table `users(username, password)`.
- Store hashed passwords (SHA format from `htpasswd -bns`) in DB.
- Configure Apache to authenticate via MySQL (`mod_dbd`, `mod_authn_dbd`, etc.).
- Verify login works with DB users.

### How the solution works
`task3_mysql_auth.sh` has 3 actions:
- `setup-db`: installs packages, starts MySQL, creates DB/table.
- `add-user`: generates `{SHA}...` password hash and inserts/replaces user in MySQL.
- `configure-apache`: enables required Apache modules and writes DBD auth config into the domain's SSL vhost.

### Run
```bash
cd Lab6
chmod +x task3_mysql_auth.sh

# 1) Setup DB/table
sudo ./task3_mysql_auth.sh setup-db

# 2) Add users (passwords stored as hashes)
sudo ./task3_mysql_auth.sh add-user sammy "sammys_password"
sudo ./task3_mysql_auth.sh add-user alice "alice_password"

# 3) Configure Apache HTTPS vhost
sudo ./task3_mysql_auth.sh configure-apache example.com
```

### What to check
- Browser prompts for login on `https://example.com`.
- DB users (e.g., `sammy`) can log in successfully.

## Notes
- Default MySQL root password in script is `cse` (per manual). Override if needed:
  ```bash
  sudo MYSQL_ROOT_PW='your_password' ./task3_mysql_auth.sh setup-db
  ```
- Task 2 and Task 3 both modify the HTTPS vhost auth config; run the one you want to demonstrate last.
