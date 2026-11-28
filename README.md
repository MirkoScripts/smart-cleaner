<div align="center">

# Smart Cleaner

**A fast, local disk analysis and storage management utility for Windows.**

Scan, measure, and reclaim space — without touching your apps.

[![Latest Release](https://img.shields.io/badge/release-v2.0-00e5ff?style=flat-square)](https://github.com/MirkoScripts/smart-cleaner/releases/tag/v2.0)
[![Python](https://img.shields.io/badge/python-3.8%2B-a855f7?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows-22c55e?style=flat-square&logo=windows&logoColor=white)](https://github.com/MirkoScripts/smart-cleaner)
[![License](https://img.shields.io/badge/license-MIT-8b93a7?style=flat-square)](LICENSE)

[**Website**](https://mirkoscripts.github.io/smart-cleaner/) · [**Downloads**](https://mirkoscripts.github.io/smart-cleaner/downloads.html) · [**Releases**](https://github.com/MirkoScripts/smart-cleaner/releases) · [**Report a Bug**](https://github.com/MirkoScripts/smart-cleaner/issues)

</div>

---

## Why Smart Cleaner?

Windows grows. Caches bloat. Downloads pile up. The built-in tools either show you a vague "Storage" bar or hide behind installers that want to upload your files to a cloud you didn't ask for.

Smart Cleaner is the opposite:

- **Local** — nothing leaves your machine. No cloud, no telemetry, no accounts.
- **Fast** — v2 scans 2–5× faster than v1 using cached `os.scandir` stat data.
- **Honest** — every deletion requires an explicit `yes`. Nothing is hidden behind a "clean now" button.
- **Tiny** — a single `.py` file. No installer, no dependencies, no background processes.

## Features

| | Feature | Description |
|---|---|---|
| ⚡ | **Blazing-fast traversal** | Recursive `os.scandir` with cached stat data. No file-type skipping — every byte is counted. |
| 📊 | **Top 10 largest folders** | Ranks the heaviest data stores and presents them with precise measurements, sorted by size. |
| 🎯 | **Multi-select deletion** | Delete several folders in one pass. Type `1,2,5` or a range like `1-3,7`. |
| 📈 | **Live progress bars** | Animated scan and delete bars with spinner, current path, and file/folder counters. |
| 🛡 | **Confirmation-gated cleanup** | Every destructive action requires typing `yes`. The running script protects itself from deletion. |
| ⌨ | **Keyboard-first TUI** | Four keys — `W` / `S` / `Enter` / `Esc`. Instant feedback, zero mouse needed. |

## Requirements

- **Windows 10 / 11** — the script uses `msvcrt`, so Linux and macOS are not supported.
- **Python 3.8 or newer** — [download here](https://www.python.org/downloads/).
- **Administrator privileges** — needed to access `AppData` and `ProgramData`.

## Installation

Smart Cleaner is a single-file script. You don't install it — you download it and run it.

### Option A — Download from the website (recommended)

1. Open the [**Downloads page**](https://mirkoscripts.github.io/smart-cleaner/downloads.html).
2. Click **Download v2.0** — the file `Smart_cleaner_2.0.py` is saved directly.
3. Move it somewhere convenient, e.g. `C:\Tools\Smart_cleaner_2.0.py`.

### Option B — Download from Releases

1. Go to the [**Releases tab**](https://github.com/MirkoScripts/smart-cleaner/releases).
2. Under the latest release, download `Smart_cleaner_2.0.py`.
