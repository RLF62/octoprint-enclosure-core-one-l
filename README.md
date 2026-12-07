# Core One L Enclosure updates

This repository stores four customized Enclosure 4.13.2 plugin files for a Core One L, captured November 28, 2026. It includes earlier chamber and heater work, Pushover notification support, and GitHub update controls. It is a restore package for the installed Enclosure plugin.

## What is saved

- Prusa chamber and linked sensor readings, heater temperature alerts, optional target adjustment, and previously customized Enclosure controls.
- Runtime heater targets that do not rearm after an OctoPrint restart.
- Pushover delivery through the separately configured Pushover plugin. Temperature and sensor failure alerts use it with repeat protection.
- An Enclosure settings control to check this repository, install a newer saved update, and restart OctoPrint.

The archive contains `__init__.py`, `static/js/enclosure.js`, `templates/enclosure_settings.jinja2`, and `templates/enclosure_tab.jinja2`. The same files are visible in [`source/octoprint_enclosure`](source/octoprint_enclosure) for review. No server configuration or credentials are included.

## Use the button

In OctoPrint, open **Settings → Enclosure → Core One L updates**. Click **Check GitHub Update**, then **Install Update & Restart** if a new version is available. The button refuses to install during a print or pause, verifies the GitHub download checksum, and backs up the four installed files under `~/.octoprint/data/enclosure_core_one_l/`.

If a normal Enclosure plugin reinstall removes the button, restore it using the command below from the Pi's SSH terminal. This restore is limited to Enclosure **4.13.2**; if the upstream plugin version changes, review and adapt the changes before applying.

```bash
curl -fsSL https://raw.githubusercontent.com/RLF62/octoprint-enclosure-core-one-l/main/restore.py -o /tmp/restore-enclosure.py && /opt/octopi/oprint/bin/python /tmp/restore-enclosure.py --apply
```

The script checks that OctoPrint is idle, validates the archive's SHA-256 digest, backs up the current files, applies the four saved files, and requests an OctoPrint restart. Run without `--apply` to check the version only. After restoration, confirm **Pushover** is selected under Enclosure notifications and use **Send Test Pushover**.

## Core One L chamber heater hardware

This build adds a 400 W, 120 V recirculating heater to warm the chamber more quickly. The heater draws air from inside the enclosure and returns the warmed air to the chamber; it is not intended to draw in outside air. The heater used for this build is linked [here](https://www.amazon.com/dp/B0F62STF3M).

- A custom printed mount holds the Raspberry Pi and the relay board that switches the heater's AC supply.
- [Pi-to-relay interconnect PCB on OSH Park](https://oshpark.com/shared_projects/ZjXFhrzb) (`pi_to_relay_v8_gerber`), shared by Rick. The board is 2.70 × 1.01 inches (68.5 × 25.6 mm). Confirm its connections and assembly parts against your build before ordering.
- A replacement plexiglass panel takes the place of the top right enclosure panel. Its cutouts accommodate the heater and the printed mounting parts.
- The two large circular airflow openings in the panel layout are **2.9 inches in diameter** (73.66 mm). The remaining outlined shapes represent cuts in the replacement panel, including the mounting features.

Download the [replacement panel SVG](hardware/Plexi_cover_CoreOneL.svg), [printable parts and PCB files](hardware/), including the DipTrace source and Gerbers. The SVG has a 20 × 16 inch canvas; use its actual cut geometry and check units and fit against the printer, heater, and mounts before cutting plexiglass.

**Electrical and heat safety:** The heater uses 120 V AC. Keep mains terminals enclosed, strain-relieve wiring, and separate it from the Pi and low-voltage sensor wiring. Use a relay and wiring rated for the heater load, preserve any heater thermal protection, and keep the airflow paths clear. Verify clearances and temperature behavior in the installed enclosure before unattended operation. OctoPrint software control alone is not an independent over-temperature cutoff.

## Publishing another update

Capture the four changed installed files into `core-one-l-files.tar.gz` with the same internal paths, increment `version` in `update.json`, and set `archive_sha256` to the archive's SHA-256 digest. If `restore.py` changes, update `installer_sha256` too. The in-app button reads this manifest; it never stores GitHub credentials on the Pi.

The upstream Enclosure plugin is by Vitor Henrique and uses AGPL-3.0. This repository holds changes to that plugin and should retain its license notices.
