# Lab 7 (Web Lab 1) — Apache Web Server Installation & Maintenance

## Goal
Install and manage Apache, configure virtual hosts, and deploy two simple dynamic HTML+JavaScript websites.

Manual: `Web Lab Manual - 1.pdf`

## Files
| File | Purpose |
|---|---|
| `task1_apache_setup.sh` | Task 1: install/start Apache, firewall allow, local host mappings. |
| `task2_virtual_hosts.sh` | Task 2: create/enable virtual hosts and disable default site. |
| `task3_dynamic_site1_calculator.html` | Task 3 site 1: calculator form handled by JavaScript. |
| `task3_dynamic_site2_registration.html` | Task 3 site 2: registration form validated/handled by JavaScript. |
| `task3_deploy_dynamic_sites.sh` | Task 3 deploy helper: publishes both sites to two Apache vhosts. |

## Requirements
- Ubuntu/Debian Linux (for Apache scripts)
- `sudo` access
- Browser (to test pages/forms)

---

## Task 1 — Install and Check Apache (Checkpoint 1)
### Task requirement
- Install Apache (`apache2`).
- Allow Apache in UFW firewall.
- Check Apache service status.
- Map `webserverlab.com` to `127.0.0.1` in `/etc/hosts`.
- Verify Apache page via `localhost` / IP / `webserverlab.com`.

### How the solution works
- Installs Apache packages.
- Allows `Apache` profile in UFW (if available).
- Enables/starts `apache2` and prints status.
- Adds local host mappings (`webserverlab.com`, `example.com`, `anothervhost.com`) if missing.

### Run
```bash
cd "Lab7(web)"
chmod +x task1_apache_setup.sh
sudo ./task1_apache_setup.sh
```

### What to check
- Open `http://localhost` or `http://webserverlab.com` and confirm Apache/default page works.

---

## Task 2 — Virtual Hosts (Checkpoints 2-4)
### Task requirement
- Practice Apache service management commands.
- Create virtual host for `example.com` (document root, index page, vhost config, enable site).
- Test config and reload/restart Apache.
- Observe behavior when default site is enabled/disabled (Checkpoint 3 explanation).
- Create another vhost for `anothervhost.com` (Checkpoint 4).

### How the solution works
`task2_virtual_hosts.sh` supports:
- `setup <domain>`: creates `/var/www/<domain>/html/index.html`, writes vhost config, enables site, tests config, reloads Apache.
- `disable-default`: disables `000-default.conf`, tests config, reloads Apache.

### Run
```bash
cd "Lab7(web)"
chmod +x task2_virtual_hosts.sh

# Checkpoint 2
sudo ./task2_virtual_hosts.sh setup example.com

# Checkpoint 4
sudo ./task2_virtual_hosts.sh setup anothervhost.com

# Disable default site for vhost testing
sudo ./task2_virtual_hosts.sh disable-default
```

### What to check
- `http://example.com` shows Example.com page.
- `http://anothervhost.com` shows a different vhost page.
- Compare behavior of `webserverlab.com` / `127.0.0.1` before vs after disabling default site (for checkpoint explanation).

---

## Task 3 — Two Dynamic HTML + JavaScript Sites (Checkpoint 5)
### Task requirement
- Host two simple dynamic websites using **only HTML and JavaScript**.
- Each site must use a form with 2-3 inputs and handle submitted input with JavaScript.
- Deploy on two virtual hosts.

### How the solution works
- `task3_dynamic_site1_calculator.html`
  - Inputs: number 1, number 2, operation
  - JavaScript validates input and shows result on submit (no backend)
- `task3_dynamic_site2_registration.html`
  - Inputs: name, email, age, department, password, confirm password
  - JavaScript validates and displays submitted data (no backend)
- `task3_deploy_dynamic_sites.sh` copies each HTML to a separate vhost document root and enables both sites.

### Run (Option A: quick local test, no Apache)
Open these files directly in a browser:
- `task3_dynamic_site1_calculator.html`
- `task3_dynamic_site2_registration.html`

### Run (Option B: deploy on two Apache vhosts)
```bash
cd "Lab7(web)"
chmod +x task3_deploy_dynamic_sites.sh
sudo ./task3_deploy_dynamic_sites.sh dyn1.local dyn2.local
```

### What to check
- `http://dyn1.local` performs calculator operations.
- `http://dyn2.local` validates and shows registration form output.

## Notes
- Scripts are written for Ubuntu/Debian Apache layout (`/etc/apache2/...`).
- If testing in browser on the same machine, `127.0.0.1` host mappings are enough.
- For separate client VM/browser, map domain names to the server VM IP.
