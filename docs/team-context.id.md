# Menyusun hierarki dan konteks agen

[English](team-context.md) · [Templat](../templates/team/README.md) · [Referensi CLI](cli.md) · [Contoh lengkap](../agent_ssot/templates/team/policies/peta.md)

Kelas Pagi pindah ke ruangan dengan 16 kursi. Laporan lama menyatakan semua tes lulus saat kapasitas masih 20. Sebelum melanjutkan, tim perlu tahu siapa pemilik fitur, keputusan mana yang berlaku, dan apakah laporan lama masih relevan. Semua peran, catatan dan bukti di latihan ini fiktif.

## 1. Tentukan tanggung jawab

```mermaid
flowchart TD
    H["Pemilik manusia"] --> A["Asisten"]
    A --> P["Produk"]
    A --> K["Komersial"]
    P --> T["Teknis"]
    K --> G["Program"]
```

| Agen | Tanggung jawab | Hasil yang diteruskan |
|---|---|---|
| [Asisten](../agent_ssot/templates/team/agents/asisten/context.md) | Asistensi pribadi, prioritas dan koordinasi lintas tim | Ringkasan untuk pemilik |
| [Produk](../agent_ssot/templates/team/agents/produk/context.md) | Produk, platform dan penerimaan fitur | Aturan kuota dan kriteria uji |
| [Komersial](../agent_ssot/templates/team/agents/komersial/context.md) | Klien, kesepakatan dan pendapatan | Batas layanan yang disepakati |
| [Teknis](../agent_ssot/templates/team/agents/teknis/context.md) | Alat uji dan pekerjaan teknis | Hasil aktual untuk Produk |
| [Program](../agent_ssot/templates/team/agents/program/context.md) | Operasi khusus mitra di bawah Komersial | Ringkasan untuk Komersial tanpa daftar peserta |

Asisten melapor kepada Pemilik dan mengoordinasikan dua pemimpin: Produk dan Komersial. Permintaan Asisten untuk Program lewat Komersial; hasilnya kembali melalui Komersial. Teknis melapor melalui Produk. Setiap proyek tetap dimiliki peran yang tercantum pada kartunya.

**Folder sejajar, jalur laporan berbeda.** Kelima folder peran berdampingan di bawah `agents/`. Kolom `owner` pada deskriptor agen, bukan posisi folder, menentukan atasan operasionalnya. Hubungan atasan tidak memberi akses ke catatan bawahan atau izin menghubungi agen. CLI menampilkan rantai tersebut; aplikasi dan pemilik tetap menentukan izin nyata.

Setiap peran memiliki ID tetap, mandat, batas tindakan dan kriteria selesai. Buat peran permanen bila ada tanggung jawab berulang. Gunakan prosedur bersama untuk pekerjaan berulang yang tidak memerlukan identitas tersendiri. Untuk penugasan singkat, catat pelaksana di kartu tugas. Keberadaan berkas peran tidak membuktikan agen sedang berjalan.

## 2. Coba contoh di luar repo

Gunakan Python 3.10+ dari folder utama repo. Ganti `python` dengan `python3` atau `py -3` sesuai sistem. Gunakan direktori baru. Perintah pertama hanya menampilkan rencana.

```sh
python -m agent_at_manef init --template team --target ../class-team
python -m agent_at_manef init --template team --target ../class-team --apply
python -m agent_at_manef doctor --workspace ../class-team
python -m agent_at_manef team --workspace ../class-team --root pemilik
python -m agent_at_manef team --workspace ../class-team --root pemilik --project kelas-pagi
```

Hasilnya memuat lima peran dan lima kartu proyek. Jalur pelaporan `kelas-pagi` adalah Program → Komersial → Asisten → Pemilik. Periksa juga `pendaftaran` yang dimiliki Produk.

Di profil ini, `owner` dalam `agent.json` menunjuk atasan langsung. `owner` pada kepala catatan menunjuk peran yang menyimpan catatan atau `shared`. ID pemilik manusia berasal dari `--root` dan berada di luar daftar agen. Satu kartu `agents/<id>/projects/<proyek>.md` menentukan satu pemilik proyek. Bila proyek pindah, pindahkan satu kartu itu, sesuaikan pemilik catatan dan rujukannya, lalu uji lagi. Siklus, pemilik hilang, dan ID proyek ganda menghentikan pemeriksaan.

## 3. Siapkan konteks secukupnya

| Yang dicari | Sumber utama | Yang boleh masuk ringkasan |
|---|---|---|
| Identitas, mandat, keputusan, prosedur | Memori privat yang disepakati | Keputusan bertanggal, sumber dan alasan perubahan |
| Kode | Repo asli proyek | Rujukan revisi, branch dan hasil uji |
| Aset kerja | Penyimpanan aset berizin | Lokasi dan keterangan penggunaan |
| Antrean, sesi dan rilis | Sistem tempat pekerjaan berjalan | Status dan waktu pemeriksaan |

Jika memori utama berada di tempat lain, kurasi salinan portabel yang diperlukan secara satu arah. Catat sumber, versi dan tanggal pemeriksaan terakhir. Tinjau konflik sebelum memperbarui salinan. Jangan menjadikan keluaran untuk tiap platform sebagai sumber baru. Toolkit bekerja lokal tanpa sinkronisasi latar belakang.

1. Baca [peta](../agent_ssot/templates/team/policies/peta.md), aturan, keputusan yang berlaku dan log perubahan terbaru. Periksa kewenangan serta lingkup sebelum mengutamakan keputusan yang lebih baru.
2. Baca mandat dan satu `context.md` yang mewakili ranah itu. Lanjutkan hanya ke kartu proyek dan bukti yang dibutuhkan. Ringkasan pendek dengan tautan ke rincian biasanya cukup.
3. Sebelum mengubah kode atau layanan, cocokkan target, akun, cabang, lingkungan, izin, pekerjaan yang belum tersimpan dan cara pemulihan. Pertahankan pilihan akun, model, penyedia dan tingkat penalaran pengguna hingga ada izin perubahan.
4. Akhiri sesi dengan bukti yang bisa diperiksa, hambatan dan satu tindakan berikutnya. Minta sesi baru menyebut pemilik, keputusan, dua batas tindakan dan rujukan bukti.

Untuk catatan baru, salin [templat](../templates/team/README.md). Ubah tanggal dan ID, gunakan satu topik per catatan dan tulis ringkasan mandiri di bawah `## Untuk agent berikutnya`. Semua catatan Markdown di profil tim kecuali `AGENT.md` memakai delapan kolom datar seperti [contoh](../agent_ssot/templates/team/agents/produk/context.md). Gunakan `public`, `internal`, atau `restricted`. Catatan `restricted` hanya boleh berada di ranah agen yang berizin. Tinjau akses sebenarnya di sistem sumber.

### Saat ada keputusan baru

Periksa duplikasi, baca isi dan versi sebelum menulis. Catat alasan dan versi yang diganti. Periksa perubahan dari penulis lain dan pertahankan kedua versi bila bertentangan. Arsipkan versi lama secara privat. Perbarui peta serta ringkasan terkait, baca ulang hasilnya dan tulis log. Lihat [revisi 1](../agent_ssot/templates/team/decisions/kuota-r1.md), [revisi 2](../agent_ssot/templates/team/decisions/kuota-r2.md) dan [log](../agent_ssot/templates/team/policies/perubahan.md).

| Status | Bukti minimum |
|---|---|
| `proposed` | Usulan tertulis |
| `planned` | Lingkup disetujui |
| `implemented` | Perubahan nyata yang dapat ditelusuri |
| `verified in target environment` | Pemeriksaan aktual pada lingkungan tujuan dan revisi yang sesuai |
| `deprecated` | Keputusan penghentian atau penggantian |
| `unknown` | Bukti belum memadai |

## 4. Buat tampilan satu peran

```sh
python -m agent_at_manef render --workspace ../class-team --team-root pemilik --project pendaftaran --platform codex --target ../view-produk
python -m agent_at_manef render --workspace ../class-team --team-root pemilik --project pendaftaran --platform codex --target ../view-produk --apply
python -m agent_at_manef verify --target ../view-produk
```

Buka `../view-produk/agents/produk/AGENTS.md`. Untuk menguji pelaksana, ganti `--project pendaftaran` dengan `--agent teknis` dan gunakan tujuan baru. Pilihan proyek memuat deskriptor pemilik, mandat, dan satu kartu proyek. Pilihan peran tetap memuat folder bersama. Validasi v1 membaca seluruh tim. Pakai [konteks per instance](scoped-context.md) untuk membatasi pembacaan. Gunakan tujuan baru bila isi proyek berubah. Pisahkan ruang kerja, akun dan izin untuk klien yang berbeda. Cadangan v1 memuat seluruh tim.

Gunakan `--team-root` juga ketika menjalankan `reconcile`. Tanpa opsi ini, perilaku v1 tetap berlaku dan semua peran dapat masuk ke keluaran. Periksa juga berkas lokal yang tidak dikelola dan riwayat keluaran lama.

## 5. Uji serah terima

```sh
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/ready.json
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/changed.json
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/conflict.json
```

- `safe` berarti dua laporan sesuai. Untuk mengakui penerimaan, ulangi perintah pertama dengan tambahan `--ack` dan nilai `inspection` yang baru dikembalikan.
- `file-changed` berarti revisi berbeda meskipun hasil uji sama. Bandingkan perubahan lokal sebelum melanjutkan.
- `conflict` berarti lingkungan atau hasil tes tidak cocok, tidak ada tes lulus, atau ada tes gagal. Ulangi pemeriksaan di lingkungan yang tepat.

Dua contoh terakhir sengaja keluar dengan kode 1. Perubahan isi draf atau konteks mengharuskan pemeriksaan baru. Alat membandingkan laporan yang diberikan. Pengguna tetap memeriksa Git, menjalankan tes serta mencatat persetujuan rilis terpisah. Simpan bukti privat sesuai wewenang. Gunakan [lembar serah terima](../templates/team/handoff.md) untuk merangkum hasil.

## 6. Bagikan metode

Susun contoh baru dari data rekaan. Periksa nama dan isi berkas, tautan, metadata commit, lampiran, serta riwayat. Jangan membagikan direktori keluaran, arsip memori asli, isi percakapan, informasi pelanggan, identitas akun, alamat infrastruktur atau kredensial. Pemeriksaan format tidak bisa menjamin anonimitas.
