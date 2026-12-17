# GSPE `UM-001` User Manual Structure Reference

Use this exact structure when authoring `GSPE-<PRODUCT>-UM-001_User_Manual_<Product>.md`.

---

## Frontmatter

```yaml
---
product: NexaBrick <Product Name>
title: User Manual Aplikasi NexaBrick <Product Name>
subtitle: Panduan Operasional, Pemantauan, Konfigurasi, dan Pemeliharaan Sistem
doc_no: GSPE-<PRODUCT>-UM-001
revision: Rev. 00
date: 17 Desember 2026
author: Engineering & IoT Software Team — PT Graha Sumber Prima Elektronik
---
```

---

## Required Opening Section (Page 2)

```markdown
# LEMBAR KENDALI DOKUMEN & PENGESAHAN

## A. Riwayat Revisi Dokumen
| Revisi | Tanggal | Ringkasan Perubahan | Penyusun |
|---|---|---|---|
| Rev. 00 | <Tanggal> | Penerbitan perdana User Manual resmi <Product> mencakup panduan operasional antarmuka web, manajemen perangkat, alarm, konfigurasi sistem, dan troubleshooting. | Engineering & IoT Software Team |

## B. Lembar Pengesahan
| Peran | Nama / Departemen | Jabatan | Tanda Tangan & Tanggal |
|---|---|---|---|
| Disusun Oleh | IoT Software Engineering | System Engineer | ________________________ |
| Diperiksa Oleh | Technical Lead / QA | Lead Engineer | ________________________ |
| Disetujui Oleh | PT Graha Sumber Prima Elektronik | Engineering Manager | ________________________ |

## C. Daftar Isi Ringkas
| Bab | Judul Bab & Cakupan Materi Utama |
|---|---|
| Bab 1 | Pendahuluan & Gambaran Umum Sistem — Fungsi produk, spesifikasi akses, peran RBAC, dan ringkasan kapabilitas. |
| Bab 2 | Akses Sistem — Panduan Login (`/login`), Mode Preview (`/preview` jika ada), serta struktur navigasi Sidebar & Topbar. |
| Bab 3 | Dashboard Utama — Panduan lengkap per tab yang aktif pada produk. |
| Bab 4..N | Modul Operasional Aktif — Disusun sesuai `productModules` (mis. Rack/SCADA, Devices, Protocol & MQTT, Alarm & Reports, Rule Chains, Maintenance). |
| Bab Terakhir-1 | Konfigurasi Sistem, Manajemen Pengguna, & Operasional Perangkat Keras (LED/Reset). |
| Bab Terakhir | Troubleshooting Dasar — Matriks gejala operasional, kemungkinan penyebab, dan langkah penanganan cepat. |

> **Referensi Dokumen Terkait:** Dokumen ini merupakan bagian dari paket dokumentasi resmi <Product> bersama **GSPE-<PRODUCT>-ID-001** (Daftar Installed Device) dan **GSPE-<PRODUCT>-PC-001** (Dokumen Protokol Komunikasi).

<!-- pagebreak -->
```

---

## Chapter Blueprint (Adapt to `productModules`)

1. `# BAB 1. PENDAHULUAN & GAMBARAN UMUM SISTEM`
   - `## 1.1 Tujuan Dokumen & Fungsi <Product>`
   - `## 1.2 Spesifikasi Akses Sistem` (URL/port, browser, akun awal)
   - `## 1.3 Peran Pengguna & Hak Akses (Role-Based Access Control / RBAC)` (table of roles & permissions)
   - `## 1.4 Ringkasan Kapabilitas Sistem`
2. `# BAB 2. AKSES SISTEM — LOGIN, MODE PREVIEW, & NAVIGASI`
   - `## 2.1 Panduan Langkah demi Langkah Login (/login)` + numbered bold steps + `Gambar 2.1`
   - `## 2.2 Mode Preview / Kiosk (/preview)` *(if route exists)* + `Gambar 2.2`
   - `## 2.3 Struktur Navigasi Sidebar & Topbar` (table of active menu groups & routes)
3. `# BAB 3. DASHBOARD UTAMA — PANDUAN PER TAB`
   - One `## 3.X` subsection per active dashboard tab + `Gambar 3.X` screenshot.
4. **Operational Chapters (`# BAB 4` .. `# BAB N-2`)** — Include only modules present in `product.manifest.ts` / active preset menus (e.g., Rack/Container/SCADA, Internal & External Devices, Protocol Out & MQTT, Alarm Management & Log Reports, Rule Chains & Automation, Maintenance & OTA). Each route gets a `## X.Y <Name> (<route>)` subsection + numbered bold steps + `Gambar X.Y`.
5. `# BAB <N-1>. KONFIGURASI SISTEM, MANAJEMEN PENGGUNA, & PERANGKAT KERAS`
   - General Config & Backup, User Management, and Hardware LED/Reset Button table (if applicable).
6. `# BAB <N>. TROUBLESHOOTING DASAR`
   - Table with columns: `No. | Gejala / Masalah | Kemungkinan Penyebab | Langkah Penanganan Cepat`.
