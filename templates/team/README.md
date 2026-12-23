# Templat tim / Team templates

[Panduan Indonesia](../../docs/team-context.id.md) · [English guide](../../docs/team-context.md) · [Contoh terisi](../../agent_ssot/templates/team/policies/peta.md)

Salin hanya ke ruang kerja privat. Ganti tanggal, ID peran dan isian sebelum menjalankan `team`. Gunakan satu nama proyek yang unik di seluruh tim. Di jalur bersama, pakai `owner: shared` dan tinjau siapa saja yang akan menerima isinya.

| Kebutuhan | Templat | Tujuan dalam ruang kerja |
|---|---|---|
| Identitas dan mandat | [Contoh identitas](../../agent_ssot/templates/team/agents/produk/agent.json) dan [mandat](../../agent_ssot/templates/team/agents/produk/AGENT.md) | `agents/<id>/agent.json` dan `AGENT.md` |
| Ringkasan utama satu ranah | [Konteks](context.md) | `agents/<id>/context.md` |
| Peta catatan | [Peta ranah](map.md) | `agents/<id>/map.md` |
| Kartu sumber, izin dan rilis | [Proyek](project.md) | `agents/<id>/projects/<project-id>.md` |
| Keputusan bertanggal | [Keputusan](decision.md) | `decisions/<date>-<topic>.md` jika aman untuk semua |
| Pengetahuan yang tahan lama | [Memori](memory.md) | `agents/<id>/memory/<topic>.md` |
| Satu tugas dengan satu penanggung jawab | [Tugas](task.md) | `agents/<id>/tasks/<task-id>.md` untuk ringkasan yang ditinjau |
| Pengalihan pelaksana | [Serah terima](handoff.md) dan [format JSON](../../examples/handoff/ready.json) | Catatan terkurasi di ranah peran. Simpan JSON mentah di luar ruang kerja |
| Riwayat pembaruan | [Audit](audit.md) | `agents/<id>/audit/<month>.md` untuk riwayat yang boleh dibaca peran itu |

Use the templates in a private copy. Replace dates, headings, IDs and prompts. Agent-scoped notes use the agent's own ID. Shared folders use `shared`. The descriptor's `owner` is the reporting parent. A note's `owner` is its scope. Use the [long project checklist](../project-context.md) for supporting detail.

All six adapters copy the selected role's complete subtree and every shared note. Review paths, metadata and content before rendering. A private backup covers the whole canonical workspace.
