# Agent@Manef

**Satu sumber konteks. Banyak platform. Bisa dirapikan, dibackup, dan dipindahkan.**

[Satu core dan konteks per proyek](docs/scoped-context.md) · [Skill portabel](skills/agent-at-manef/README.md)

[English README](README.md) · [Mulai](docs/getting-started.md) · [Migrasi](docs/migration.md) · [Backup](docs/backup-restore.md)

Agent@Manef adalah toolkit lokal untuk menyimpan identitas, mandat, konteks proyek, keputusan, dan prosedur agent secara terpusat. File untuk masing-masing platform dibuat dari sumber tersebut—bukan menjadi versi kebenaran yang berbeda.

Ini bukan server AI, layanan sinkronisasi otomatis, atau jaminan bahwa semua model akan berperilaku sama. Toolkit tidak memindahkan login, menyalin credential, menjalankan model, maupun membuat bot cloud otomatis.

## Coba tim dengan lima agen

Kelas Pagi pindah ruangan. Laporan lama menyebut semua tes lulus untuk 20 kursi.
Siapa yang bertanggung jawab atas kuota baru 16 kursi? Bukti apa yang perlu dicek ulang?

[Panduan hierarki dan konteks](docs/team-context.id.md) · [Templat siap salin](templates/team/README.md) ·
[Peta contoh](agent_ssot/templates/team/policies/peta.md)

```mermaid
flowchart TD
    H["Pemilik"] --> A["Asisten"]
    A --> P["Produk"]
    A --> K["Komersial"]
    P --> T["Teknis"]
    K --> G["Program"]
```

Asisten melapor ke Pemilik; permintaan untuk Program melalui Komersial, sedangkan pekerjaan Teknis melalui Produk. Folder kelima peran tetap sejajar. Untuk menguji keputusan sebelum bekerja, [ikuti panduan Grill Me](docs/grill-me.md) atau [salin prompt Indonesia/Inggris](templates/grill-me.md).

Dari folder repo dengan Python 3.10+, jalankan pratinjau lalu buat contoh di luar repo.

```sh
python -m agent_at_manef init --template team --target ../class-team
python -m agent_at_manef init --template team --target ../class-team --apply
python -m agent_at_manef team --workspace ../class-team --root pemilik --project pendaftaran
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/changed.json
```

Hasilnya menunjukkan `produk` sebagai penanggung jawab. Langkah terakhir sengaja
menghasilkan `file-changed` (kode keluar 1) karena salinan penerima berubah.
Semua data latihan fiktif. Simpan konteks asli di ruang kerja privat terpisah.
Tanpa opsi `--template team`, contoh lama dengan satu agen tetap berlaku.

## Tiga cara menggunakan

| Kebutuhan | Alur |
|---|---|
| Membuat agent baru | Buat workspace → definisikan mandat → isi konteks → render → verifikasi |
| Merapikan agent lama | Inventory → pilih file → import ke inbox → review → perbarui sumber canonical |
| Pindah mesin/platform | Backup konteks → restore ke folder baru → render platform lain → login privat → uji |

## Mulai dari source

Butuh Python 3.10+; tidak ada dependency runtime pihak ketiga.

```sh
git clone https://github.com/rahmanef63/agent-at-manef.git
cd agent-at-manef
python -m agent_at_manef init --target ../konteks-agent
python -m agent_at_manef init --target ../konteks-agent --apply
python -m agent_at_manef doctor --workspace ../konteks-agent
python -m agent_at_manef render --workspace ../konteks-agent --platform codex --target ../agent-codex --apply
python -m agent_at_manef verify --target ../agent-codex
```

Pada Windows, gunakan `py -3` bila diperlukan. Pada Linux/macOS, gunakan `python3` bila itulah nama interpreter yang tersedia. Perintah pertama hanya preview. `--apply` menulis hasil ke folder tujuan.

Workspace awal berisi contoh fiktif `researcher`. Ubah mandat dan konteksnya, atau tambahkan agent menggunakan perintah `new`. Buka folder agent hasil render di aplikasi tujuan dan ikuti panduan platformnya.

## Sudah pernah memasang?

Salin instruksi ini ke agent: **Perbarui Agent@Manef ke revisi source terbaru yang sudah direview dari repo terverifikasi. Identifikasi cara instalasi yang sedang dipakai, catat commit dan versi persisnya, pertahankan workspace canonical privat saya, preview perubahan output, dan berhenti jika ada konflik. Jangan memasang ulang dari registry yang belum terverifikasi atau membuat ulang konteks saya.**

Ikuti [panduan pembaruan](docs/getting-started.md#5-update-an-existing-installation) untuk checkout, paket Python terpasang, dan arsip skill portabel.

## Bukan hanya install

`inventory` memeriksa file instruksi yang dikenal tanpa membuka penyimpanan credential atau database sesi. `import` hanya mengambil file teks yang dipilih eksplisit dan menaruhnya sebagai kandidat di inbox; sumber lama tidak diubah.

Review kandidat, identitas pemilik, scope, konflik keputusan, tanggal informasi dan data privat. Baru perbarui charter/konteks canonical melalui review. Tidak ada promosi otomatis atau penggabungan akun hanya karena nama agent mirip.

`reconcile` menunjukkan file baru, berubah, konflik, dan usang. File yang diedit lokal tidak ditimpa. Opsi `--quarantine-stale --apply` hanya memindahkan output usang yang sebelumnya dikelola dan belum berubah ke `.ssot-history/`. Tidak ada penghapusan permanen otomatis.

## Backup dan pindah platform

```sh
python -m agent_at_manef backup --workspace ../konteks-agent --output ../backup-konteks.zip --apply
python -m agent_at_manef restore --archive ../backup-konteks.zip --target ../konteks-pulih --apply
python -m agent_at_manef render --workspace ../konteks-pulih --platform gemini --target ../agent-gemini --apply
```

Backup memuat konteks terkurasi dan checksum, bukan `.env`, cookie, database sesi atau inbox yang belum direview. ZIP belum dienkripsi dan belum ditandatangani. Simpan privat dan gunakan enkripsi yang disetujui untuk transfer.

## Dukungan platform

Generic, Codex, Claude, Gemini, Hermes, dan Grokbot memiliki output konteks/petunjuk setup. **Level dukungannya berbeda.** Hermes dan Grokbot pada toolkit publik ini berupa blueprint/paket pengaturan, bukan installer runtime atau importer bot live otomatis. Lihat [matriks kemampuan](docs/platforms.md).

## Yang perlu dijaga

Repo ini publik, tetapi konteks agent milikmu harus berada di workspace/repo privat terpisah. Template `env.example` hanya berisi nama variabel kosong. Credential asli disimpan di penyimpanan privat runtime/provider. Folder berbeda tidak otomatis menjadi sandbox.

Bedakan file disiapkan, konteks dibaca, pemahaman dibuktikan, akun terotorisasi, tugas berhasil, dan sesi berikutnya bisa melanjutkan. Semuanya membutuhkan bukti tersendiri.

[Arsitektur](docs/architecture.md) · [CLI](docs/cli.md) · [Keamanan](SECURITY.md) · [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)

## Independen dari model, harness, dan host

Format canonical tidak memilih model, provider, agent harness atau vendor VM. Core memakai
Python 3.10+ dan filesystem lokal. Model, tool, OAuth, proses dan state sesi diatur runtime.
Enam adapter adalah keluaran konteks/pengaturan, bukan enam runtime yang otomatis aktif.

`python -m agent_at_manef capabilities` menghasilkan kontrak versi, schema dan batas dukungan
berformat JSON, tanpa membaca akun atau workspace. MSO dapat menjadi consumer kontrak ini;
Agent@Manef tetap dapat digunakan tanpa MSO. Integrasi live MSO belum diverifikasi.

[Kontrak portabilitas](docs/portability.md) · [Integrasi MSO](docs/integrations/mso.md) ·
[Kepemilikan dan fork](docs/governance.md)

Upstream resmi: **rahmanef63/agent-at-manef**. Dibuat oleh
[Rahman](https://github.com/rahmanef63), dikelola bersama
[Manef](https://github.com/official-manef). Fork dipakai untuk kontribusi yang diperlukan,
bukan menggandakan sumber keputusan. Perubahan organisasi tidak dilakukan otomatis.

## Agent@Manef dan library

Nama produk kini **Agent@Manef**, slug repo `agent-at-manef`. Ini produk Manef yang dibuat Rahman.
Upstream resmi berada di akun Rahman; transfer repository asli terverifikasi pada 25 Desember 2026.
Perubahan ini bukan publikasi paket baru. Jangan menganggap pergantian nama saja sebagai bukti transfer.

Namespace baru `agent_at_manef` dan CLI `agent-at-manef` tersedia melalui instalasi source.
Namespace/CLI lama dan format backup versi 1 dipertahankan. Belum ada publikasi PyPI/npm.
[API library](docs/library.md), [riset ekosistem](docs/research.md),
[pembagian file instruksi](docs/instruction-files.md), dan [rencana produk](docs/product.md).

Perintah `assess` membandingkan kebutuhan model, harness dan host dengan deklarasi target.
Kemampuan wajib yang hilang, belum diketahui, atau tanpa referensi bukti/tanggal tidak dianggap
terpenuhi. Hasilnya bukan izin eksekusi dan bukan bukti autentikasi atau keamanan VM.
Contoh di folder examples sengaja belum kompatibel; exit 2 adalah hasil yang diharapkan.

Kita mengambil pola yang berguna, bukan menyalin semua produk. Lisensi open-source,
source-available, model open-weight dan layanan hosted harus dibedakan. Integrasi manef.dev
dan library terdistribusi masih tahap berikutnya, bukan sudah live dari perubahan dokumentasi.

## Kandidat source saat ini: 0.2.0rc2

[Pemeriksaan rilis](docs/release.md) · [Kontrak adapter](docs/adapters.md) · [Metadata katalog](docs/catalog.md)

Metadata `pyproject.toml` menetapkan kandidat `0.2.0rc2`. Kandidat ini menggabungkan registry
adapter yang direview dan validasi katalog lokal dari `0.2.0rc1` dengan pemulihan terenkripsi
opsional dari `0.2.0rc2`. Katalog tidak mengunduh atau memasang agent. CI membangun wheel/sdist
serta menguji instalasi offline dan pemulihan. Ini artefak kandidat, bukan rilis registry,
katalog hosted atau integrasi runtime live. Bagian **Unreleased** di
[CHANGELOG.md](CHANGELOG.md) mencatat pekerjaan source tambahan, bukan rilis kandidat yang
sudah dipublikasikan. Rilis source awal `0.1.0` tetap dicatat di changelog.

## Pemulihan terenkripsi opsional

ZIP konteks standar tetap tanpa enkripsi/signature. Modul opsional
[age/minisign](docs/secure-transfer.md) mengenkripsi ZIP yang tervalidasi dan memeriksa signature
pengirim tepercaya sebelum dekripsi serta restore v1. Signing tetap di terminal privat pengirim;
tidak ada key di repo. Program eksternal hanya berjalan dengan apply/execute eksplisit.
Pengujian kriptografi nyata terpisah dari core yang tidak memerlukan model atau harness.


## Status alamat repository

Pada pemeriksaan 17 Oktober 2026, repository ID `1414110928` masih berada di
`official-manef/agent-at-manef`. Transfer repository asli selesai dan ID yang sama
terverifikasi pada 25 Desember 2026 di [rahmanef63/agent-at-manef](https://github.com/rahmanef63/agent-at-manef).
Gunakan upstream ini untuk clone, CI, issue dan PR review. Alamat sebelumnya mengarah
ke repository yang sama saat verifikasi. Transfer ini bukan publikasi paket baru.

## Runtime deterministik opsional

Modul [runtime lokal](docs/runtime.md) membuat bundle action Python terpisah. Command
yang cocok langsung menjalankan action tanpa AI. Input yang belum punya rute dapat
memakai satu callback planner dari host; hasilnya tetap diperiksa terhadap schema,
izin action dan hash kode. Tidak ada request provider atau login otomatis di library.

```sh
python -m agent_at_manef.runtime scaffold --target ../runtime-saya --apply
python -m agent_at_manef.runtime run --bundle ../runtime-saya --request '{"command":"echo","args":{"text":"halo"}}' --execute
```

Tanpa `--execute`, perintah run hanya preview. Python hasil generator masuk candidate;
aktivasi memerlukan review dan registrasi eksplisit. Action yang sudah terdaftar dipakai
ulang tanpa inferensi. Runner memakai proses baru, environment terbatas dan timeout,
namun bukan sandbox OS untuk kode tidak tepercaya. Bundle runtime disimpan terpisah dari
workspace/backup konteks v1. API planner/generator dan benchmark ada di panduan runtime.
