<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
  <img alt="Bilal Murtaza — Systems, Reverse Engineering, Embedded Linux, Security" src="./assets/banner-dark.svg" width="100%" />
</picture>

<p align="left">
  <img src="https://img.shields.io/badge/Award-1st_Place_All--Pakistan_PGC-d4af37?style=flat-square" alt="1st Place All-Pakistan PGC" />
  <img src="https://img.shields.io/badge/Focus-RE_%C2%B7_Embedded_Linux_%C2%B7_Security-161b22?style=flat-square&amp;labelColor=0d1117" alt="Focus" />
  <img src="https://img.shields.io/badge/Open_Source-rokartur%2Frscode-0969da?style=flat-square" alt="Open Source" />
</p>

Systems, reverse engineering, embedded Linux, and security-focused developer based in Pakistan. I like stripping away bloat, auditing opaque hardware and software, and building lean, clean-room replacements.

- **1st Position Winner** — All-Pakistan Punjab Group of Colleges (PGC) Competition (`Manzil`)
- **Focus:** Hardware & firmware reverse engineering (MIPS32, Amlogic ARM, Windows binaries), Rust desktop tooling, Linux drivers/daemons, and zero-trust web/edge security
- **Open Source:** Contributing Windows support improvements to [`rokartur/rscode`](https://github.com/rokartur/rscode) (VS Code rebuilt in Rust)

---

### Selected Projects

| Project | Stack | What it does |
|---|---|---|
| **[zte-b760hs3-s805x-re](https://github.com/bilalmurtaza-ops/zte-b760hs3-s805x-re)** | Python · U-Boot · Armbian 6.12 | Reverse-engineering monograph, eMMC 50 MHz DTB fix, and zero-dependency Python toolkit for the PTCL ZTE ZXV10 B760HS3 (Amlogic S805X) STB. |
| **[kasda-kw58283-bcm6318-re](https://github.com/bilalmurtaza-ops/kasda-kw58283-bcm6318-re)** | MIPS32 · Broadcom · Python | Deep firmware audit, zero-trust firewall hardening, DNS ad-block sinkhole, custom Web UI, and reusable BCM6318 / SDK 4.12L tools. |
| **[spectrix-d50](https://github.com/bilalmurtaza-ops/spectrix-d50)** | Rust · WebView2 · TypeScript | 1.65 MB, zero-telemetry replacement for XPG Prime (1+ GB) for ADATA XPG SPECTRIX D50 DDR4 RGB RAM. |
| **[everest-linux](https://github.com/bilalmurtaza-ops/everest-linux)** | TypeScript · Electron · `hidraw` | Clean-room Linux control center, daemon (`everestd`), and CLI (`everest-ctl`) for Mountain Everest keyboards. |
| **[edge-shield](https://github.com/bilalmurtaza-ops/edge-shield)** | TypeScript · Deno · PostgreSQL | Zero-trust edge anti-abuse reference architecture: dual-stack IPv4/IPv6 HMAC attestation, RFC 4941 `/64` identity graph, replay-proof nonces, and atomic SQL quotas. |
| **[Manzil](https://github.com/bilalmurtaza-ops/Manzil)** | TypeScript · React Native · Expo | 1st Position All-Pakistan PGC winner — local-first AI study planner & exam coach for Pakistani Matric (Punjab BISE) students. |
| **[mountain-basecamp-everest360-usb-patcher](https://github.com/bilalmurtaza-ops/mountain-basecamp-everest360-usb-patcher)** | Python · Windows · Binary Patching | In-place patcher fixing the `0xC0000005` Access Violation crash in Mountain Base Camp's `Everest360_USB.dll`. |

---

### Live Pulse

<!-- LIVE-PULSE:START -->
#### Recently Updated Repositories

| Repository | Language | Release / Topics | Last Push |
|---|---|---|---|
| [`zte-b760hs3-s805x-re`](https://github.com/bilalmurtaza-ops/zte-b760hs3-s805x-re) | `Python` | 10 topics | `2027-01-01` |
| [`mountain-basecamp-everest360-usb-patcher`](https://github.com/bilalmurtaza-ops/mountain-basecamp-everest360-usb-patcher) | `Python` | 8 topics | `2027-01-01` |
| [`edge-shield`](https://github.com/bilalmurtaza-ops/edge-shield) | `TypeScript` | 10 topics | `2027-01-01` |
| [`spectrix-d50`](https://github.com/bilalmurtaza-ops/spectrix-d50) | `Rust` | `v1.1.2` | `2027-01-01` |
| [`Manzil`](https://github.com/bilalmurtaza-ops/Manzil) | `TypeScript` | 10 topics | `2027-01-01` |

#### Upstream Open Source PRs

- `OPEN` [`rokartur/rscode#1969`](https://github.com/rokartur/rscode/pull/1969) — fix(windows): support extension sign-in secrets over 2560 bytes
- `OPEN` [`rokartur/rscode#1915`](https://github.com/rokartur/rscode/pull/1915) — feat(windows): register file associations and per-language file icons

<sub>Auto-synced daily via GitHub Actions · Last updated 2027-01-01 UTC</sub>
<!-- LIVE-PULSE:END -->

---

### Contribution Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilalmurtaza-ops/bilalmurtaza-ops/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/bilalmurtaza-ops/bilalmurtaza-ops/output/github-snake.svg" />
  <img alt="GitHub contribution snake animation" src="https://raw.githubusercontent.com/bilalmurtaza-ops/bilalmurtaza-ops/output/github-snake-dark.svg" width="100%" />
</picture>

---

### Core Stack

- **Languages:** Rust · TypeScript · Python · Kotlin · SQL · Shell
- **Systems & RE:** Embedded Linux (Armbian, U-Boot, DTB) · Broadcom BCM6318 (MIPS32) · Amlogic S805X · Android Binder/JNI · `hidraw` / SMBus · Windows DLL/PE patching
- **App & Security:** Edge / Deno · PostgreSQL · Supabase · React Native (Expo) · Electron · Edge WebView2 · GitHub Actions

---

<sub>All reverse-engineering and firmware research published here is performed strictly on personally owned, offline lab hardware for interoperability, defensive hardening, and education. No proprietary firmware or binaries are redistributed.</sub>
