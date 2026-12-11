# Nexora 9RouterX — AI Router & Token Saver

**Nexora 9RouterX** adalah dashboard AI gateway berbasis [9RouterX](https://github.com/yanstd888/9routerx) dengan branding Nexora, bahasa Indonesia, dan bot Telegram untuk manajemen router dari HP.

- Dashboard: https://xrouter.zelixofficial.eu.cc
- API: https://xrouter.zelixofficial.eu.cc/v1
- Grup Telegram: https://t.me/NexoraRounter
- Donasi: lewat grup Telegram di atas

## Quick Start

```bash
docker run -p 20128:20128 ghcr.io/museplenger/9routerx:latest
# Dashboard: http://127.0.0.1:20128
```

## Fitur

- Provider, model, combo, proxy pool, API key router
- Bot Telegram: status, provider aktif/nonaktif, tambah/hapus provider, hapus model, combo, proxy pool, API key, test model, statistik, backup ZIP, ganti password, notifikasi error
- Telegram Connect satu kali dari dashboard (FITUR LANJUTAN)
- Branding Nexora 9RouterX, logo NX, bahasa Indonesia

## Struktur Repo

```
scripts/   bot manajemen Telegram
web/       inject branding + bahasa dashboard
docs/      dokumentasi
```

## Dokumentasi

Lihat folder `docs/`. Token bot dan password dashboard tidak disimpan di repo.
