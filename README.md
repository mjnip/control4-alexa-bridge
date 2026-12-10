# Control4 + Alexa Bridge (Home Assistant on Windows Docker Desktop)

Local Home Assistant stack for bridging a **Control4 OS 3.x** lighting system to **Amazon Alexa** without a Control4 4Sight / Connect subscription.

## What's in this Repo
- `docker-compose.yml` — Home Assistant (`ghcr.io/home-assistant/home-assistant:stable`) + optional Caddy HTTPS proxy (`Caddyfile`).
- `.env.example` — Template for local config path and timezone (copy to `.env`; kept out of Git).
- `ssdp_relay.py` — Optional Windows-native SSDP responder for `emulated_hue` testing.

> **Security Note:** Your Home Assistant state folder (`C:\Users\matth\homeassistant-config` on the dev machine) contains Control4 credentials/tokens and is intentionally **not** committed to Git. Copy it manually (USB / ZIP / Home Assistant Backup) when moving to your dedicated laptop.

---

## Deploying on a New Windows Laptop

### 1. Prerequisites
In **PowerShell as Administrator**:
```powershell
wsl --install --no-distribution
winget install -e --id Docker.DockerDesktop
```
Reboot Windows if prompted, then launch **Docker Desktop** and wait for the engine to start.

### 2. Lock a Static IP & Prevent Sleep
- Reserve a static IP (DHCP reservation) for the laptop on your router (and plug in via Ethernet if possible).
- In **Windows PowerShell / Power Options**: set *"When I close the lid"* → **Do nothing** (Plugged in) and *"Sleep"* → **Never**.
- In **Docker Desktop Settings → General**, enable **Start Docker Desktop when you sign in to your computer**.

### 3. Clone & Configure
```powershell
git clone https://github.com/mjnip/control4-alexa-bridge.git
cd control4-alexa-bridge
Copy-Item .env.example .env
```
Edit `.env` if you want a different `HA_CONFIG_PATH` (keep it **outside OneDrive** so OneDrive doesn't lock Home Assistant's SQLite database).

### 4. Migrate Existing Home Assistant State (Optional)
To keep your Control4 integration and all 20 lights without reconfiguring:
1. On the old PC, run `docker compose down`.
2. Copy `C:\Users\matth\homeassistant-config` to the `HA_CONFIG_PATH` folder on the new laptop.

### 5. Start the Stack
```powershell
docker compose up -d
```
Open **http://localhost:8123** to verify Home Assistant is running.

### 6. Common Commands
```powershell
docker compose logs -f homeassistant
docker compose restart
docker compose down
```
