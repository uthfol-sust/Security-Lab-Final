# Lab 5 — Securing Apache Web Server (HTTPS / TLS)

## Goal
Configure a secure web server using Apache + OpenSSL certificates (local CA, certificate issuance, HTTPS deployment).

Manual: `Lab Manual - 5.pdf`

## Files
| File | Purpose |
|---|---|
| `task1_become_ca.sh` | Task 1: create a local root Certificate Authority (CA). |
| `task2_issue_cert_openssl_server.sh` | Task 2: issue a server certificate and run a test HTTPS server with `openssl s_server`. |
| `task3_deploy_apache_https.sh` | Task 3: configure Apache HTTPS (port 443) virtual host. |
| `openssl_lab.cnf` | OpenSSL config used by Task 1 and Task 2. |

## Requirements
- Linux (Ubuntu/Debian recommended)
- `openssl`
- Apache2 (for Task 3)
- `sudo` permission for Task 3

---

## Task 1 — Become a Certificate Authority (CA)
### Task requirement
- Set up OpenSSL CA workspace/config.
- Create a self-signed root CA certificate (`ca.key`, `ca.crt`).
- Use this CA later to sign server certificates.

### How the solution works
- Creates `demoCA/` structure (`certs`, `crl`, `newcerts`, `private`, `index.txt`, `serial`).
- Generates a self-signed CA key/certificate using `openssl req -new -x509 ...`.

### Run
```bash
cd Lab5
chmod +x task1_become_ca.sh
./task1_become_ca.sh
```

### Output
- `demoCA/ca.key` (CA private key)
- `demoCA/ca.crt` (CA certificate)

---

## Task 2 — Issue Server Certificate + Test HTTPS (Checkpoints 1-2)
### Task requirement
For `example.com` (then repeat for `webserverlab.com`):
1. Generate server key pair (`server.key`)
2. Generate CSR (`server.csr`) with correct Common Name
3. Sign CSR using local CA to get `server.crt`
4. Combine key+cert into `server.pem` and run:
   - `openssl s_server -cert server.pem -www` (port 4433)
5. Import `ca.crt` in browser and access `https://example.com:4433` (Checkpoint 1)
6. Repeat for `webserverlab.com` (Checkpoint 2)

### How the solution works
- `task2_issue_cert_openssl_server.sh <domain>`:
  - creates `certs/<domain>/`
  - generates key (`server.key`) and CSR (`server.csr`)
  - signs CSR with local CA (`demoCA/ca.crt`, `demoCA/ca.key`)
  - creates `server.pem`
  - starts test HTTPS server on port `4433`

### Run
```bash
cd Lab5
chmod +x task2_issue_cert_openssl_server.sh

# Add hostname mapping if needed (one-time)
# echo "127.0.0.1 example.com" | sudo tee -a /etc/hosts
# echo "127.0.0.1 webserverlab.com" | sudo tee -a /etc/hosts

# Checkpoint 1
./task2_issue_cert_openssl_server.sh example.com

# Stop server (Ctrl+C), then Checkpoint 2
./task2_issue_cert_openssl_server.sh webserverlab.com
```

### Browser check (manual)
- Import `demoCA/ca.crt` into browser trust store.
- Open:
  - `https://example.com:4433`
  - `https://webserverlab.com:4433`

---

## Task 3 — Deploy HTTPS in Apache (Checkpoints 3-4)
### Task requirement
- Configure Apache virtual host for HTTPS (`*:443`) with SSL cert/key.
- Enable SSL module and test/restart Apache.
- Verify `https://example.com` (Checkpoint 3).
- Repeat for `webserverlab.com` (Checkpoint 4).

### How the solution works
- `task3_deploy_apache_https.sh <domain> <cert> <key>`:
  - creates `/etc/apache2/sites-available/<domain>-ssl.conf`
  - sets `SSLEngine on`, cert, key, docroot
  - enables `ssl` module and site
  - runs `apache2ctl configtest` and restarts Apache

### Run
```bash
cd Lab5
chmod +x task3_deploy_apache_https.sh

sudo ./task3_deploy_apache_https.sh example.com "$PWD/certs/example.com/server.crt" "$PWD/certs/example.com/server.key"
sudo ./task3_deploy_apache_https.sh webserverlab.com "$PWD/certs/webserverlab.com/server.crt" "$PWD/certs/webserverlab.com/server.key"
```

### What to check
- `apache2ctl configtest` returns OK (script does this).
- `https://example.com` and `https://webserverlab.com` load over HTTPS.

## Notes
- Run Task 1 before Task 2.
- Task 2 certificate files are reused by Task 3.
- Keep CA/server private key passphrases safe.
