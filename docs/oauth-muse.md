# Rencana OAuth Muse.ai

Target: Muse.ai muncul di Penyedia OAuth dan Penyedia Media.

## Yang sudah dicek
- Fork: https://github.com/museplenger/9routerx (clone lokal untuk inspeksi)
- Provider registry ada di `internal/providers/` (Go), kategori di `category.go`, alias di `aliases.go`
- OAuth flow ditangani `internal/auth/`, koneksi di `internal/db/connections.go`

## Yang dibutuhkan sebelum implementasi
Endpoint OAuth resmi Muse.ai: authorization URL, token URL, client ID publik, scope, dan base URL API + daftar model. Tanpa itu, provider OAuth tidak bisa dibuat tanpa mengarang endpoint.

## Langkah implementasi (setelah endpoint diketahui)
1. Tambah definisi provider `muse` di registry + kategori oauth + media
2. Tambah OAuth flow (PKCE bila didukung) di internal/auth
3. Tambah model catalog + routing chat/media
4. Test, build image, publish ghcr.io/museplenger/9routerx
5. Deploy ke VPS, verifikasi di dashboard
