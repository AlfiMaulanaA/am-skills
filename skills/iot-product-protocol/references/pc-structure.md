# GSPE `PC-001` Protocol Specification Structure Reference

Use this exact structure when authoring `GSPE-<PRODUCT>-PC-001_Dokumen_Protokol_Komunikasi_<Product>.md`.

---

## Frontmatter

```yaml
---
lang: id
product: NexaBrick SmartRack IOT
title: PROTOKOL KOMUNIKASI PROTOCOL OUT (SNMP & MODBUS TCP)
subtitle: Peta Alamat Lengkap SNMP OID, Modbus TCP Holding Register, dan Kapabilitas Multi-Protokol Sistem NexaBrick SmartRack IOT
doc_no: GSPE-SMARTRACK-PC-001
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
| Rev. 00 | <Tanggal> | Penerbitan perdana Dokumen Protokol Komunikasi resmi <Product> mencakup spesifikasi SNMP, Modbus TCP, dan panduan uji BMS. | Engineering & IoT Software Team |

## B. Lembar Pengesahan
| Peran | Nama / Departemen | Jabatan | Tanda Tangan & Tanggal |
|---|---|---|---|
| Disusun Oleh | IoT Software Engineering | System Engineer | ________________________ |
| Diperiksa Oleh | Technical Lead / QA | Lead Engineer | ________________________ |
| Disetujui Oleh | PT Graha Sumber Prima Elektronik | Engineering Manager | ________________________ |

> **Referensi Dokumen Terkait:** Dokumen ini merupakan bagian dari paket dokumentasi resmi <Product> bersama **GSPE-<PRODUCT>-UM-001** (User Manual Aplikasi) dan **GSPE-<PRODUCT>-ID-001** (Daftar Installed Device).

<!-- pagebreak -->
```

---

## 4-Chapter Blueprint (`BAB 1`..`BAB 4`)

1. `# BAB 1. PENDAHULUAN & KAPABILITAS MULTI-PROTOKOL <PRODUCT>`
   - `## 1.1 Tujuan dan Ruang Lingkup Dokumen`
   - `## 1.2 Arsitektur Aliran Data Protocol Out (Single Source of Truth)`
   - `## 1.3 Kapabilitas Integrasi Multi-Protokol` (Tables: `PROTOCOL_OUT_SERVER` & `PROTOCOL_OUT_POLLER` active for this product)
2. `# BAB 2. SPESIFIKASI KOMUNIKASI SNMP PROTOCOL OUT`
   - `## 2.1 Parameter Koneksi dan Konfigurasi SNMP Agent` (IP, UDP 161/162, SNMPv1/v2c/v3, community, `sysOID`, `oidStructure`, MIB file)
   - `## 2.2 Ringkasan Struktur Section Parameter Skalar & Section Alarm`
   - `## 2.3 Daftar Lengkap SNMP OID per Section` (generated via `parse_protocol_seed.py --markdown`)
   - `## 2.4 Spesifikasi SNMP Alarm Log Table & SNMP Alarm Trap`
3. `# BAB 3. SPESIFIKASI KOMUNIKASI MODBUS TCP PROTOCOL OUT`
   - `## 3.1 Parameter Koneksi dan Karakteristik Modbus TCP Server` (TCP 502, Unit ID, byte/word order)
   - `## 3.2 Aturan Tipe Data, Lebar Register, dan Codec Deterministik`
   - `## 3.3 Ringkasan Alokasi Blok Register per Section`
   - `## 3.4 Daftar Lengkap Modbus TCP Register Map`
   - `## 3.5 Blok Register Alarm Event Log (ALARM_V2)`
4. `# BAB 4. PANDUAN PENGUJIAN KONEKSI & TROUBLESHOOTING INTEGRASI BMS`
   - `## 4.1 Checklist Keamanan Jaringan & Pembukaan Port Firewall`
   - `## 4.2 Prosedur Pengujian Koneksi SNMP (snmpwalk, snmpget, snmpset, Trap)`
   - `## 4.3 Prosedur Pengujian Koneksi Modbus TCP (modpoll & Python pyModbusTCP)`
   - `## 4.4 Panduan Troubleshooting Integrasi BMS / DCIM`
