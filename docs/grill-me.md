# Grill Me: make the hard choices before writing the plan

[Copy the prompt (English or Bahasa Indonesia)](../templates/grill-me.md) · [Team context](team-context.md) · [Konteks tim](team-context.id.md)

## English

**Use it when a plan still hides a real choice.** The interviewer surfaces the decision that affects the next steps. It should recommend a default and tell you what you give up by choosing it. It should **not** make you repeat facts in the brief.

1. Open an ordinary text chat with the model of your choice. Copy **one complete block** from the [prompt file](../templates/grill-me.md), replace the goal, and add any shareable facts or constraints. Send it as a message. No installation, slash command, account connection, or repository is needed.
2. Answer the one question, correct the premise, or say “defer to the owner.” To speed things up, say “batch the independent questions.” A question about the details of an option must wait until that option is chosen.
3. Say “recap” or “stop” at any time. At the end, correct the handoff before adopting it. The prompt does not write files or message other people. Pasting text into a hosted chat still shares it with that provider; redact private details. If you later want to save a decision, make a new request to the appropriate owner. A recap is not permission to ship.

**Try it (fictional):**

> **You:** Design registration for a 16-seat workshop. The room limit is fixed. The organizer owns admissions; I own the form.
>
> **Interviewer:** When 16 places are filled, should the form close or offer a waitlist? I suggest a waitlist: it helps refill cancellations, but the organizer must manage invitations. The answer changes which screen I design.
>
> **You:** For the draft, assume a waitlist. Admissions hasn't approved it. Recap.
>
> **Handoff:** Confirmed constraint: maximum 16 seats. Assumption: offer a waitlist at capacity, pending the organizer's decision. Check: the 17th visitor never receives a confirmed place. Next: show the organizer the proposed full-room screen. No invitations were sent.

**Another useful check:** If the brief includes `SUPPORTED_EXPORTS = ["csv"]`, the interviewer should not ask “Which format does it support?” It can ask whether adding a second format is in scope. In a chat with no file access, paste that one line, not an entire private repository.

## Bahasa Indonesia

**Pakai saat rencana masih menyembunyikan sebuah pilihan.** Pewawancara menanyakan keputusan yang paling menentukan langkah berikutnya. Ia menyarankan pilihan dan menjelaskan konsekuensinya, bukan meminta kamu mengulang fakta di brief.

1. Buka chat teks biasa di model pilihanmu. Salin **satu blok utuh** dari [berkas prompt](../templates/grill-me.md), ganti tujuannya, lalu tambahkan fakta atau batasan yang boleh dibagikan. Kirim sebagai pesan. Tidak perlu instalasi, perintah khusus, konektor, atau akses repo.
2. Jawab pertanyaannya, koreksi premisnya, atau katakan “tunda sampai pemilik keputusan menjawab.” Kalau ingin cepat, katakan “gabungkan pertanyaan yang tidak saling bergantung.” Jangan putuskan rincian suatu opsi sebelum opsinya dipilih.
3. Ketik “rangkum” atau “berhenti” kapan saja. Periksa ringkasan sebelum memakainya. Prompt ini tidak menulis berkas atau menghubungi orang lain. Teks yang ditempel di layanan chat tetap diterima penyedia layanan itu; hapus detail privat. Untuk menyimpan keputusan, minta secara terpisah kepada pemilik yang berwenang. Menyetujui ringkasan bukan izin untuk merilis.

**Coba (contoh fiktif):**

> **Kamu:** Buat alur pendaftaran kelas dengan kapasitas tetap 16 orang. Panitia memutuskan siapa yang diterima; aku merancang formulir.
>
> **Pewawancara:** Kalau 16 kursi terisi, formulir ditutup atau menawarkan daftar tunggu? Saranku daftar tunggu: kursi yang batal lebih mudah terisi, tetapi panitia harus mengurus undangannya. Pilihannya menentukan layar yang perlu dirancang.
>
> **Kamu:** Untuk draf, anggap ada daftar tunggu. Panitia belum menyetujui. Rangkum.
>
> **Ringkasan:** Batas pasti: 16 kursi. Asumsi: tawarkan daftar tunggu, menunggu keputusan panitia. Kriteria uji: pendaftar ke-17 tidak mendapat konfirmasi kursi. Berikutnya: tunjukkan rancangan layar kelas penuh ke panitia. Belum ada undangan yang dikirim.

**Cek tambahan:** Jika brief memuat `SUPPORTED_EXPORTS = ["csv"]`, tidak perlu bertanya “Format apa yang didukung?” Yang bisa ditanyakan: apakah format kedua masuk lingkup pekerjaan? Kalau model tidak bisa membuka berkas, cukup tempel baris yang relevan.

## Source / Sumber

This is an independently worded adaptation. The [earlier **grill-me**](https://github.com/mattpocock/skills/blob/62f43a18177be6ec82da242e59ffbc490a4c22ea/skills/productivity/grill-me/SKILL.md) by Matt Pocock favors one question at a time; the [later **grilling**](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grilling/SKILL.md) groups independent decisions whose prerequisites are settled. Upstream is [MIT-licensed](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/LICENSE). This version keeps the earlier default and makes batching opt-in. Different models may follow it differently.

Prompt ini ditulis ulang, bukan salinan. Mode satu pertanyaan mengikuti versi awal; pertanyaan independen boleh digabung hanya jika diminta. Model yang berbeda dapat merespons berbeda.
