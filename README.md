<div align="center">

<img src="https://xrouter.zelixofficial.eu.cc/telegram-logo.jpg" width="120" alt="Nexora 9RouterX"/>

# Nexora 9RouterX — AI Router & Token Saver

**Dashboard AI gateway berbasis 9RouterX dengan branding Nexora, bahasa Indonesia, dan bot Telegram untuk manajemen router dari HP.**

[![Telegram](https://img.shields.io/badge/Telegram-NexoraRounter-229ED9?logo=telegram)](https://t.me/NexoraRounter)
[![Docker](https://img.shields.io/badge/GHCR-museplenger%2F9routerx-blue?logo=docker)](https://github.com/museplenger/9routerx/pkgs/container/9routerx)
[![Dashboard](https://img.shields.io/badge/Dashboard-xrouter.zelixofficial.eu.cc-orange)](https://xrouter.zelixofficial.eu.cc)

[Quick Start](#quick-start) • [Fitur](#fitur) • [Bot Telegram](#bot-telegram) • [Dokumentasi](docs/README.md) • [Grup Telegram](https://t.me/NexoraRounter)

</div>

---

## Tampilan

Dashboard Nexora 9RouterX: sidebar bahasa Indonesia, logo NX, menu Telegram Connect di FITUR LANJUTAN, halaman Penyedia, Combo, Pemakaian, dan Endpoint & Kunci.

> Screenshot: buka https://xrouter.zelixofficial.eu.cc

## Quick Start

```bash
docker run -p 20128:20128 ghcr.io/museplenger/9routerx:latest
# Dashboard: http://127.0.0.1:20128
```

Atau pakai compose:

```bash
docker compose up -d
```

Lalu buat API key di dashboard dan kirim request:

```bash
curl http://127.0.0.1:20128/v1/chat/completions \
  -H "Authorization: Bearer sk-..." \
  -H "Content-Type: application/json" \
  -d '{"model":"masb/glm-5.3-flash","messages":[{"role":"user","content":"halo"}]}'
```

## Fitur

- **Provider & Model** — tambah provider custom (base URL + API key + banyak model), aktif/nonaktif per provider, hapus per model
- **Combo** — gabungan model dengan failover
- **Proxy Pool** — kelola proxy untuk provider
- **API Key Router** — buat/hapus key untuk client
- **Pemakaian** — statistik permintaan, token, biaya, error
- **Bahasa Indonesia** — sidebar dan isi halaman diterjemahkan
- **Branding Nexora** — logo NX, nama Nexora 9RouterX, favicon, PWA

## Bot Telegram

Manajemen router langsung dari Telegram, khusus ID yang terdaftar:

- `/start` — banner Nexora + statistik router
- Status, Provider (toggle aktif/nonaktif), Model (hapus per model)
- Tambah Provider: nama → base URL → API key bulk → model bulk
- Combo, Proxy Pool, API Key Router, Hapus Provider
- Test Model, Statistik, Backup ZIP lengkap, Ganti Password
- Notifikasi error tiap 5 menit

Setup: dashboard → **FITUR LANJUTAN → Telegram Connect**, isi password dashboard + token bot dari BotFather. Satu kali saja; ganti token butuh password dashboard.

## Struktur Repo

```
scripts/            bot manajemen Telegram (telegram-bot.py)
web/                inject branding + bahasa dashboard (inject.js)
docs/               dokumentasi
docker-compose.yml  jalanin router pakai Docker
install.sh          install cepat
```

## Dokumentasi

Lihat [docs/README.md](docs/README.md). Upstream: https://github.com/yanstd888/9routerx

## Komunitas & Donasi

Grup Telegram: https://t.me/NexoraRounter — tanya jawab, info update, dan donasi lewat grup.

## Keamanan

Jangan commit token bot, password dashboard, atau API key. Lihat [SECURITY.md](SECURITY.md).
