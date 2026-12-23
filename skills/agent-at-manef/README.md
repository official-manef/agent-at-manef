# Portable context skill

From a reviewed Git checkout, build once with `python scripts/build_skill.py --output ../context.zip`. The builder reads tracked blobs at HEAD. Record the printed commit, tree and archive SHA-256 separately. Two builds of that commit must match. A checksum stored inside an archive alone cannot establish trust.

On a clean offline machine, verify the trusted archive digest before extraction. Extract into a new folder and enter `agent-at-manef`. Python 3.10+ is sufficient. Git, pip, an account, a provider and a running agent are unnecessary. The wrapper checks the bundled engine against `receipt.json` on every call. Source checkouts use `python -m agent_at_manef context` in place of the wrapper.

Run the following commands from the extracted directory. This walkthrough edits only its synthetic example. Use a fresh extraction to repeat it.

```sh
python -I scripts/context.py --receipt
python -I scripts/context.py list --workspace examples/scoped --instance frontend-booking
python -I scripts/context.py resolve --workspace examples/scoped --instance frontend-booking
python -I scripts/context.py get --workspace examples/scoped --instance frontend-booking --path design.md
python -I -c "from pathlib import Path; Path('reviewed.md').write_bytes(b'Booking review')"
python -I scripts/context.py save --workspace examples/scoped --instance frontend-booking --path design.md --from-file reviewed.md --expected-sha256 fa469107b79d1cb56584105383b01ce2251bea687ba3cf3d713475a874f47eae
python -I scripts/context.py save --workspace examples/scoped --instance frontend-booking --path design.md --from-file reviewed.md --expected-sha256 fa469107b79d1cb56584105383b01ce2251bea687ba3cf3d713475a874f47eae --apply
python -I scripts/context.py resolve --workspace examples/scoped --instance frontend-booking
python -I scripts/context.py render --workspace examples/scoped --instance frontend-booking --target booking-view
python -I scripts/context.py render --workspace examples/scoped --instance frontend-booking --target booking-view --apply
```

The expected file digest above belongs only to the shipped example. For real work also pass `--expected-revision` from the latest resolve. Stop on JSON errors. Exit codes are 0 success, 1 invalid input or scope, 2 usage, 3 conflict, 4 incomplete, 5 unsupported backend, 6 unverified engine. Never remove an active lock. A host without a local runner must use human-reviewed output and cannot claim a verified read or edit.

The bundle contains a generated zip application built from the same context modules used by the main CLI. No fork or runtime installation is required. It supports context operations only. Review `LICENSE` before redistribution.
