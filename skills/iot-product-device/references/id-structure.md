# GSPE `ID-001` Installed Device Inventory Structure Reference

Use this exact structure when authoring `GSPE-<PRODUCT>-ID-001_Daftar_Installed_Device_<Product>.md`.

---

## Frontmatter

```yaml
---
lang: id
product: NexaBrick SmartRack IOT
title: DAFTAR INSTALLED DEVICE & INVENTARIS PERANGKAT
subtitle: Sistem Monitoring & Kontrol NexaBrick SmartRack IOT
doc_no: GSPE-SMARTRACK-ID-001
revision: Rev. 00
date: 17 Desember 2026
author: Engineering & IoT Software Team — PT Graha Sumber Prima Elektronik
---
```

---

## Required Opening Section (Page 2)

```markdown
# RIWAYAT REVISI & PENGESAHAN DOKUMEN

## Tabel Riwayat Revisi
| Revisi | Tanggal | Uraian Perubahan | Penyusun |
|---|---|---|---|
| Rev. 00 | <Tanggal> | Terbitan resmi perdana Daftar Installed Device & Inventaris Perangkat Sistem <Product>. | Engineering & IoT Software Team |

## Lembar Pengesahan
| Peran | Nama / Divisi | Jabatan | Tanda Tangan | Tanggal |
|---|---|---|---|---|
| Disusun Oleh | Tim Engineering IoT | IoT Software & Embedded Engineer | | <Tanggal> |
| Diperiksa Oleh | Koordinator Teknis | Lead System Integration | | <Tanggal> |
| Disetujui Oleh | Manajemen Engineering | Engineering Manager — PT GSPE | | <Tanggal> |

## Daftar Acuan Dokumen Terkait
| No. | Nomor Dokumen | Judul Dokumen | Cakupan Keterkaitan |
|---|---|---|---|
| 1 | GSPE-<PRODUCT>-UM-001 | User Manual Aplikasi <Product> | Panduan pengoperasian antarmuka web, dashboard, alarm, dan kontrol perangkat. |
| 2 | GSPE-<PRODUCT>-ID-001 | Daftar Installed Device & Inventaris Perangkat | Dokumen ini — inventaris perangkat keras, IP/MAC LAN, bus komunikasi, dan parameter. |
| 3 | GSPE-<PRODUCT>-PC-001 | Dokumen Protokol Komunikasi <Product> | Spesifikasi integrasi Northbound (SNMP Agent, Modbus TCP Server, BACnet/IP, MQTT). |

<!-- pagebreak -->
```

---

## 6-Chapter Blueprint (`BAB 1`..`BAB 6`)

1. `# BAB 1. PENDAHULUAN & RINGKASAN ARSITEKTUR PERANGKAT`
   - `## 1.1 Tujuan & Ruang Lingkup`
   - `## 1.2 Ringkasan Total Inventaris Perangkat Sistem` (Summary table by device group + `> **Ringkasan Kuantitatif Perangkat Terpasang:** ...` callout box)
   - `## 1.3 Arsitektur Alur Data Akuisisi & Distribusi`
2. `# BAB 2. INVENTARIS JARINGAN LAN (IP, MAC & MODE PENGALAMATAN)`
   - `## 2.1 Tabel Inventaris IP Address & MAC Address LAN Site`
   - `## 2.2 Catatan Teknis Jaringan & Tindak Lanjut Verifikasi` (flag any unconfirmed/placeholder IPs from config)
3. `# BAB 3. DAFTAR PERANGKAT INTERNAL MIDDLEWARE (INSTALLED DEVICES)`
   - `## 3.1 Tabel Master Perangkat Terpasang (Installed Devices)`
   - `## 3.2 Perangkat Eksternal MQTT & Status Verifikasi Poller` (include `seed-devices.js` external MQTT devices and any discrepancy between root vs `deploy/` JSONs)
4. `# BAB 4. SPESIFIKASI KOMUNIKASI BUS & ANTARMUKA`
   - `## 4.1 Ringkasan Spesifikasi Bus & Protokol Komunikasi` (Ethernet SNMP, RS485, Modular I2C, CORE I2C, MQTT)
   - `## 4.2 Pemetaan Alamat Slave Modbus RTU RS485`
   - `## 4.3 Spesifikasi Hardware CORE Board — IC5 PCF8574` *(if applicable)*
5. `# BAB 5. DAFTAR PARAMETER LENGKAP PER PERANGKAT`
   - `## 5.1 .. 5.N` one subsection per installed device with parameter table (`VarName`, `Register/OID/Channel`, `Data Type`, `Unit/Scale`, `Access`, `Sample Value`).
6. `# BAB 6. PERANGKAT VIRTUAL ANALITIK & KATALOG APLIKASI`
   - `## 6.1 Perbedaan Perangkat Fisik Middleware vs Perangkat Virtual Analitik`
   - `## 6.2 Daftar Perangkat Virtual Analitik Aplikasi` (`seed-bill-configs.js`, `seed-pue-*.js`)
   - `## 6.3 Tata Letak Kabinet & Catatan Katalog Aplikasi` (`seed-devices-rack.js` if present)
