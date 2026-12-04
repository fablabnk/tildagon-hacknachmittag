# 🛰️ Tildagon @ 42 Berlin: Hacknachmittag

Welcome to the **42 Berlin FabLab** entry point for the **2026 Spaceagon** edition of the EMF Camp Tildagon badge.  
*(Coming for the 30-min lunch talk? Check out [`LunchingWithTildagon.md`](./LunchingWithTildagon.md) — 3 badges stay permanently in the FabLab afterward!)*

> **📅 NEXT STEP: 42 Berlin Embedded Piscine (Starts Jan 18, 2027)**
> * **42 Intra Event:** https://profile.intra.42.fr/events/46033
> * **Register here before 04.01.2027 👈 required for all participants:** https://hooks.42berlin.de/form/advanced-piscine

---

## 🎯 Your 5-Hour Mission Roadmap (Hacknachmittag)

12 students, 3 teams, 3 badges. Move through **4 Mission Stages** from bare PCBs to a live demo at 17:00:

| Time | Stage | Team Goal & Milestone | Points |
| :--- | :--- | :--- | :--- |
| **13:00 – 14:00** | **Stage 1: Build & Flash Sprint** | 1. **Pick a Team Name** (e.g., `team-alpha`) & register it on the board.<br>2. Complete [hardware assembly](https://tildagon.badge.emfcamp.org/using-the-badge/assembly/) & pass **Pit-Stop Safety Check** *before* powering on.<br>3. Flash 2026 firmware via [Web Flasher](https://tildagon.badge.emfcamp.org/using-the-badge/updating/) (Chrome/Chromium).<br>4. Push `hello42/` via `mpremote` so `"42 BERLIN"` renders on screen. | **+40 pts**<br>*(+10 first team)* |
| **14:00 – 14:15** | **Stage 2: Mission Lock-In** | Pick a lab Hexpansion (or onboard sensor/LEDs), test it with `make scan`, and post your **one-line shared team goal** on the lab board. | **+20 pts** |
| **14:15 – 17:00** | **Stage 3: Build & Hack** | 1. **Fork & Branch:** Fork this repo once per team, branch off `main`, and build inside `apps/<team-name>/`.<br>2. Split roles (UI/graphics vs. hardware/I2C) and build a working MicroPython prototype.<br>3. **Submit a Pull Request** back to this repo before 17:00. *(See [`GitWorkflow.md`](./GitWorkflow.md)).* | **+20 pts** |
| **17:00 – 18:00** | **Stage 4: Show & Tell** | 5-min live demo per team (what worked, what broke, what you learned) + Hexpansion PCB wrap-up. | **+20 pts** |

> ⚠️ **CRITICAL HARDWARE RULE:** The 6 outer USB-C connectors are **Hexpansion ports** (I2C + GPIO + power), **NOT** standard USB ports. Only plug your laptop/charger into the **main board USB-C port**.

---

## ⚡ 60-Second Setup (`hello42/`)

Edit code in any editor and push to the badge over the **main USB-C port** using `mpremote`:

```bash
# 1. Clone your team's fork & install MicroPython CLI
git clone <YOUR_TEAM_FORK_URL> && cd tildagon-42-berlin
pip install mpremote   # or: make install

# 2. Push hello42 app & reboot badge (or pass APP=apps/<team-name>)
mpremote fs cp -r hello42 :apps/ && mpremote reset   # or: make push
```

* **Live debug logs & Python errors:** `mpremote repl` (exit with `Ctrl+]`)
* **Scan attached Hexpansions:** `mpremote run hexpansion-starter/i2c_scanner.py` (or `make scan`)

---

## 🔧 Spaceagon Hardware Cheat Sheet

* **MCU:** ESP32-S3 (Dual-core 240MHz, Wi-Fi + BLE 5, 8MB PSRAM, 16MB Flash)
* **Display:** 1.28" Round IPS LCD (`240x240` px — origin `(0, 0)` is the **center** of the circle)
* **LEDs & Inputs:** 12x bezel NeoPixels + 6x rear LEDs | 6x edge buttons (`A`–`F`)
* **Sensors & Ports:** 6-axis IMU (Accel + Gyro) | 6x Hexpansion ports (I2C + GPIO + 3.3V) + LiPo battery

---

## 🔗 Official Docs & Guides

* **Repo Guides:** [`LunchingWithTildagon.md`](./LunchingWithTildagon.md) | [`GitWorkflow.md`](./GitWorkflow.md) (Forking, Branching & PR Guide)
* **Main Docs & Assembly:** [tildagon.badge.emfcamp.org](https://tildagon.badge.emfcamp.org/) | [Assembly Guide](https://tildagon.badge.emfcamp.org/using-the-badge/tildagon-assembly/) | [Web Flasher](https://tildagon.badge.emfcamp.org/using-the-badge/updating/)
* **MicroPython App APIs:** [Write a Tildagon OS App](https://tildagon.badge.emfcamp.org/tildagon-apps/development/) | [Community Apps](https://apps.badge.emfcamp.org/)
* **Using Lab Hexpansions:** [Hexpansion Pinouts & Docs](https://tildagon.badge.emfcamp.org/hexpansions/)
* **Wrap-Up (Design Your Own PCB):** [Creating Hexpansions Guide (by kliment)](https://tildagon.badge.emfcamp.org/hexpansions/creating-hexpansions/) | [OG KiCad Hexpansion Repo](https://github.com/emfcamp/badge-2024-hardware/tree/main/hexpansion)
* **Source Repos:** [Firmware/OS (`badge-2024-software`)](https://github.com/emfcamp/badge-2024-software) | [Hardware (`badge-2024-hardware`)](https://github.com/emfcamp/badge-2024-hardware)
