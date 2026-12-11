<div align="center">

# ZTE Home Router

**A first-class Home Assistant integration for ZTE home Wi-Fi routers**<br>
**中兴家用路由器 · Home Assistant 深度集成**

*Local-first · No cloud · No MQTT · No firmware modification*

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.10%2B-41BDF5.svg)](https://www.home-assistant.io/)
[![Version](https://img.shields.io/github/v/release/MarcPolaris/ZTE-Home-Router)](https://github.com/MarcPolaris/ZTE-Home-Router/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=MarcPolaris&repository=ZTE-Home-Router&category=integration)

English | [简体中文](README.zh-Hans.md)
</div>

---


---
Turn a ZTE consumer router into a first-class Home Assistant device: every connected client becomes a tracker, every radio and SSID becomes a switch, and WAN/Wi-Fi health is exposed as sensors — all over the local network, with no cloud relay, no MQTT bridge and no firmware modification.

The protocol was reverse-engineered from the ZTE Vue web console (`?_type=...&_tag=...` endpoints) and verified on **ZTE 巡天 BE5100 Pro+ (ZXSLC SR7110)** and **ZTE 晴天 BE5100 Pro+ (ZXSLC SR7115)**, firmware **V1.0.0.4B8.8000**, in a Mesh setup with master and slave nodes.

## Contents

| <div align="center">Section</div> | <div align="center">What you'll find</div> |
| :-- | :-- |
| [Supported models](#supported-models) | Verified hardware and how to test your own |
| [Architecture](#architecture) | Data flow from the router API to HA entities |
| [Highlights](#highlights) | What the integration can do |
| [Entities](#entities) | 13 switches · 57 sensors · 1 button · per-client trackers |
| [Installation](#installation) | HACS or manual install |
| [Configuration](#configuration) | Connection settings and polling intervals |
| [Automation examples](#automation-examples) | Ready-to-use YAML snippets |
| [How it works](#how-it-works) | Session preemption, form writes and other internals |
| [Troubleshooting](#troubleshooting) | Common symptoms and fixes |

## Architecture

```mermaid
flowchart LR
    R["ZTE router<br/>Vue web API"] -->|"login · CSRF · preempt"| C["zte_client.py"]
    C -->|"5 s status · 30 s full"| D["DataUpdateCoordinator"]
    D --> S["57 sensors"]
    D --> W["13 switches"]
    D --> T["device trackers"]
    D --> B["1 button"]
    S --> HA["Home Assistant"]
    W --> HA
    T --> HA
    B --> HA
    style R fill:#e8f4fd,stroke:#41BDF5
    style C fill:#e8f4fd,stroke:#41BDF5
    style D fill:#e8f4fd,stroke:#41BDF5
    style HA fill:#e8f4fd,stroke:#41BDF5
```

> All traffic stays on your LAN. The integration talks to the router's own web console — the same endpoints the browser and the ZTE app use.

## Highlights

| | |
| :--: | :--: |
| **📍 Presence that works** | One `device_tracker` per LAN/Wi-Fi client, named by the alias you set on the router or in the ZTE app (kept while offline), with IP, hostname, link type, band, RSSI, guest flag, parent mesh node and per-device traffic. |
| **🎛 Full Wi-Fi control** | Dual-band sync, MLO, per-band on/off, SSID hiding, guest networks and the Wi-Fi 5 compatibility network (master + per-band). |
| **⚡ Two-speed polling** | Wi-Fi/WAN state every 5 s, device list and topology every 30 s; both configurable. |
| **🔕 Quiet on demand** | A local-only *Pause polling* switch stops polling completely so the integration never fights your browser session. |

## Supported models

> **Scope**: this integration targets ZTE **home Wi-Fi routers** — dual-band, Wi-Fi 6 / Wi-Fi 7 consumer routers.

**✅ Verified**

| <div align="center">Model</div> | <div align="center">Hardware model</div> | <div align="center">Firmware</div> | <div align="center">Mesh slave</div> | <div align="center">Mesh master</div> |
| :-- | :-- | :-- | :--: | :--: |
| 巡天 BE5100 Pro+ | ZXSLC SR7110 | V1.0.0.4B8.8000 | ✅ | — |
| 晴天 BE5100 Pro+ | ZXSLC SR7115 | V1.0.0.4B8.8000 | — | ✅ |
| 问天 BE6800 Pro+ | ZXSLC SR7310 | V1.0.0.4B8.8000 | — | ✅ |

> 问天 BE6800 Pro+ was reported by a user in [issue #1](https://github.com/MarcPolaris/ZTE-Home-Router/issues/1).

**🧪 Expected to work** (community testing needed): 问天 BE7200 MAX · 问天 BE7200 Pro+ · 晴天 BE5100 · 巡天 BE5100 · 巡天 BE3600 Pro · 巡天 BE3600 Pro 青云版 · AX5400 Pro+ · 巡天 AX3000 Pro+ · 巡天 AX3000 · 晴天 AX3000

Any ZTE router whose web console speaks the same `?_type=vueData|hiddenData|vuejsonData&_tag=...` API (Vue-based admin page) should work — that covers most Wi-Fi 6/7 models from 2022 onwards. Some features degrade gracefully: the MU-MIMO switch only appears when the router exposes the Wi-Fi 7 special-features endpoint. If your model works, please [open an issue](https://github.com/MarcPolaris/ZTE-Home-Router/issues) and report it — the table grows from user reports.

## Entities

### Switches (13)

| <div align="center">Switch</div> | <div align="center">Underlying field</div> | <div align="center">Notes</div> |
| :-- | :-- | :-- |
| Wi-Fi dual band sync | `DualBandSync` | Merges 2.4 / 5 GHz into one SSID |
| Wi-Fi MLO aggregation | `MLOEnable` | Wi-Fi 7 multi-link operation; **mutually exclusive** with dual-band sync |
| 2.4GHz Wi-Fi / 5GHz Wi-Fi | `AP1` / `AP5` `Enable` | Main radios on/off |
| Hide 2.4GHz / 5GHz SSID | `ESSIDHideEnable` | |
| Guest 2.4GHz / 5GHz Wi-Fi | guest `Enable` | |
| Wi-Fi 5 compatibility network | `ForceWiFi` | Master switch of the compatibility network |
| Wi-Fi 5 compatibility network 2.4GHz / 5GHz | `AP3` / `AP7` `Enable` | Per-band switches, independent of the master switch |
| MU-MIMO | Wi-Fi 7 special features | Created only when the endpoint exists |
| Pause polling | local only | Stops all polling; entities freeze at their last state |

> **How the compatibility network behaves.** On the router page there is one master switch and two band switches, all independent. A firmware quirk: after the master switch is turned off, both band switches stay "on" internally (the SSIDs are simply not broadcast), and turning the master back on restores them. To avoid a misleading "master off, bands still on" state, the two band switches in Home Assistant show the **effective** state (`master on AND band on`): with the master off they read *off*, and turning either band on automatically turns the master on. Turning the master on while both bands are off turns both bands on.

### Sensors (57)

| <div align="center">Group</div> | <div align="center">Entities</div> |
| :-- | :-- |
| **System** | Uptime · Working mode · Mesh status · LED indicator · Auto restart · Connected devices · Access devices total |
| **WAN** | Connection status · Connection type · IP address · Gateway · MAC · DNS servers · Uptime · Dual WAN · IPv6 status / address / LLA / gateway · **Live up / down rate** · **Negotiated speed** |
| **Wi-Fi main** | 2.4GHz SSID + status + channel + max rate · 5GHz SSID + status + channel + max rate · Band preference |
| **Guest Wi-Fi** | Guest 2.4GHz SSID + status · Guest 5GHz SSID + status |
| **Compatibility network** | Wi-Fi 5 compat 2.4GHz / 5GHz SSID |
| **Schedule** | Wi-Fi schedule · Wi-Fi schedule window (read-only) |
| **Traffic totals** | Total received · Total sent |
| **Mesh roaming** | Roaming threshold 2.4GHz / 5GHz (dBm) · Legacy device roaming |
| **Network services** | DMZ host · DDNS status · Smart QoS · Port forwarding rules · Parental control devices |
| **Diagnostic** | Model · Firmware version · Hardware version · Manufacturer · Serial number · Firmware release date · NTP sync · Router local time |

> The firmware only provides the `vue_internet_advanced_rftimer_data` (hiddenData) endpoint for the Wi-Fi schedule, so it is currently a **read-only sensor**. Wi-Fi repeater (`wlan_link_data`) and Preamble Puncturing have no usable write endpoint in the tested firmware, so no switches are created for them.

### Button (1)

| <div align="center">Button</div> | <div align="center">Action</div> |
| :-- | :-- |
| Reboot | Reboots the router |

### Device tracker (one per client)

`home` / `not_home`, with attributes: `mac`, `ip`, `hostname`, `connection_type` (LAN / 2.4GHz / 5GHz), `interface`, `band`, `rssi`, `is_guest`, `parent_device` (upstream mesh node), `device_type`, `rx_bytes`, `tx_bytes`, plus from the app-side client table: `alias` (name set in the ZTE app), `ipv6` / `ipv6_gua`, `iface_type`, `last_connection`, `up_rate` / `down_rate` (live).

- **Display-name priority**: router alias (DevName) > app alias (AliasName) > self-reported hostname (HostName). When a poll hiccup returns no name, the last meaningful name is kept instead of degrading to `unknown`; renames and cleared aliases apply immediately.
- **Mesh networks**: tracker entities are created only by the master router (controller), auto-detected via the topology endpoint; standalone routers are unaffected. Agent nodes no longer duplicate trackers — devices connected to them are listed under the master router's device group.
- Trackers are enabled by default, so newly connected devices are visible right away.

## Installation

**HACS (recommended)**

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=MarcPolaris&repository=ZTE-Home-Router&category=integration)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/MarcPolaris/ZTE-Home-Router`, category **Integration**.
2. Search for **ZTE Home Router** and install it.
3. Restart Home Assistant.

**Manual**

Copy `custom_components/zte_home_router` into your HA `config/custom_components/` directory and restart.

> **Upgrading from v1.x (breaking change):** the integration identifier changed from `zte_router_hass` to `zte_home_router`. Existing v1.x config entries and entities will not carry over — remove the old integration (v1.x), install v2.0.0, then re-add your routers. Device names, areas and automations referencing the old entities need to be re-pointed. Log entries are now tagged `zte_home_router`.

## Configuration

**Settings → Devices & Services → Add Integration → ZTE Home Router**

| <div align="center">Option</div> | <div align="center">Default</div> | <div align="center">Description</div> |
| :-- | :-- | :-- |
| Host | `192.168.2.1` | Router IP address |
| Username | `admin` | Web console username |
| Password | `admin` | Web console password |
| Name | *model + IP* | Device name, leave empty to auto-generate |

After setup, open **Configure** on the integration to tune polling:

| <div align="center">Option</div> | <div align="center">Default</div> | <div align="center">Range</div> | <div align="center">What it refreshes</div> |
| :-- | :-- | :-- | :-- |
| Status interval | 5 s | 3–600 s | Wi-Fi, WAN, MU-MIMO, client detail (rates/IPv6) — state changed in the router UI or the ZTE app shows up here within seconds |
| Full interval | 30 s | — | Device list, mesh topology, LED / auto-restart, mesh roaming thresholds, DMZ / DDNS / QoS / NTP status |

All entities hang off one device registered during the config flow (unique id = router serial number). The integration ships its own brand icon, so the device is rendered with the ZTE logo.

## Automation examples

Turn guest Wi-Fi off at night and back on in the morning:

```yaml
automation:
  - alias: "Router: guest Wi-Fi off at night"
    triggers:
      - trigger: time
        at: "23:30:00"
    actions:
      - action: switch.turn_off
        target:
          entity_id: switch.guest_wifi_2g
```

Notify when the number of connected clients jumps (new device joined):

```yaml
automation:
  - alias: "Router: many new clients"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.connected_devices
        above: 20
    actions:
      - action: notify.persistent_notification
        data:
          message: >-
            {{ states('sensor.connected_devices') }}
            clients are connected to the router.
```

Script to free the admin session before you open the router web UI:

```yaml
script:
  router_maintenance:
    alias: "Router: pause polling for 10 minutes"
    sequence:
      - action: switch.turn_on
        target:
          entity_id: switch.pause_tracker
      - delay: "00:10:00"
      - action: switch.turn_off
        target:
          entity_id: switch.pause_tracker
```

> Entity IDs depend on your device name — check **Developer Tools → States** for the exact values.

## How it works

| <div align="center">Topic</div> | <div align="center">Behaviour</div> |
| :-- | :-- |
| **Admin session preemption** | ZTE routers allow very few concurrent admin sessions. When all are taken, the integration *kicks the oldest* session to log in — this can sign out a browser tab that is logged into the router. Use *Pause polling* if that is a problem. |
| **Switches submit the whole form** | Toggling any main Wi-Fi switch re-submits the complete Wi-Fi configuration (SSIDs, security, power). Do not edit Wi-Fi settings in the web console and in HA at the same time. |
| **`-1452` "page expired" is expected** | For radio-restarting changes this firmware writes the new configuration *first* and only then answers `-1452`, because restarting the radio invalidates the page session. The integration re-reads the real state and treats the change as successful when it took effect. |
| **Dual-band state source** | Dual-band sync and MLO are read from `dualband_lua` — the same endpoint the web console uses. `wifi_advancedssid_data` keeps a stale copy of those two flags, so it is ignored. |
| **MLO vs dual-band sync** | Mutually exclusive in firmware: enabling MLO turns dual-band sync off automatically (the web UI does the same). |
| **Compatibility network** | Master switch `ForceWiFi` and per-band `Enable` (AP3 / AP7) are independent; band switches report the effective state. See the switch table above. |
| **Reboot** | `POST ?_type=vueData&_tag=vue_derestart_data` with `IF_ACTION=Restart` — exactly what the web console sends. The router restarts immediately, so the HTTP reply is often cut off or never arrives; the integration therefore confirms the reboot by watching the router *leave the network* and only reports success once it is gone. |
| **Privacy** | All traffic stays on your LAN. The firmware offers no HTTPS, so the integration speaks plain HTTP — keep it on a trusted home network. Credentials are stored by Home Assistant only and are never sent anywhere else. |

## Troubleshooting

| <div align="center">Symptom</div> | <div align="center">Cause</div> | <div align="center">Fix</div> |
| :-- | :-- | :-- |
| Entities intermittently show *unavailable* | A poll round failed (session taken by the router UI or the app) | Raise the status interval to 10–30 s, or turn on *Pause polling* while you use the web console |
| A switch action fails with `-1452` | Session/page expired, or the radio restart invalidated it after a write | Retry once — the integration verifies by re-reading state. If it persists, pause polling and retry |
| A browser tab keeps getting logged out of the router | Admin session preemption | Turn on *Pause polling* before opening the router UI |
| Wi-Fi settings revert unexpectedly | Two writers: HA and the web console | Edit Wi-Fi only from one place at a time |
| MU-MIMO switch missing | Router does not expose the Wi-Fi 7 special-features endpoint | Expected; not every model has it |
| Some offline devices show `unknown` | The device never reported a hostname (e.g. a phone using a random MAC address) and no alias was set, so all name sources are empty | Shows the hostname automatically once online; set an alias on the router or in the app to pin a permanent name |

<details>
<summary><b>Protocol notes (for developers)</b></summary>

`zte_client.py` implements the reversed protocol:

1. `GET /?_type=loginsceneData&_tag=login_token_json` → `logintoken` + `_sessionToken`.
2. `POST /?_type=loginData&_tag=login_entry` with `Password = sha256(password + logintoken)`.
3. If `loginErrType == e_exceed_max_user_preempt`: `preempt_cancel` then `login_preempt`.
4. Every response may rotate the CSRF token in the `X_XSRF_TOKEN` header; every mutating POST must carry the latest token as `_sessionTOKEN` in the body, otherwise the router answers `-1452`.
5. Data endpoints: `?_type=vueData|hiddenData|vuejsonData&_tag=<tag>`, returning XML (`ParaName` / `ParaValue` pairs) or JSON.
6. Wi-Fi passwords: `IF_ACTION=GetPassword`, decrypted with AES-256-CBC (key `sha256(token)`, iv `sha256(reverse(token))[:16]`); write-back encrypts with AES + RSA (`encode` field).
7. Config writes go through the UI channel `wiazrdAuthor_data` — AP1 fields have **no** numeric suffix, AP5 uses the `5` suffix, and the password field uses the sentinel `false` to mean "unchanged".

</details>

## Debug logging

```yaml
logger:
  logs:
    custom_components.zte_home_router: debug
```

## Credits & disclaimer

- Inspired by [juacas/zte_tracker](https://github.com/juacas/zte_tracker) (device tracking for ZTE routers). This project started when I wanted Wi-Fi control and WAN monitoring on top of tracking.
- Thanks to [jero7me](https://github.com/jero7me) and everyone who reported tested models in [issues](https://github.com/MarcPolaris/ZTE-Home-Router/issues) — the supported-model table is built from your reports.
- 5G CPE owners: see [Kajkac/ZTE-MC-Home-assistant-repo](https://github.com/Kajkac/ZTE-MC-Home-assistant-repo).
- Unofficial and not affiliated with or endorsed by ZTE; trademarks belong to their respective owners. No official support is provided.
- The protocol is undocumented and may break after a firmware update. Admin session preemption can sign out other sessions, and writing settings from HA and the web console at the same time can overwrite each other — keep a configuration backup and use at your own risk.

---

## License / 许可

[MIT](LICENSE)
