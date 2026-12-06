# FAST V2 Taanit pilot (provisional, experimental)

Ticket: `FV2P-TAANIT-R01-1B1159EB0EB1`. Draft PR only; no canonical coverage, admission or ML eligibility.

- Base: coordinator ledger revision 52, commit `f6d358264ceb8cf15ee4a59162f79f52613e139d`; Taanit owner `L04/taanit_resume_20261126` epoch 3, snapshot `749edd7a...320b`.
- Reserved for this pilot: Taanit 28b:12 - 30b:9 (ordinals 821-880, 60 coordinates), disjoint from TAANIT065 (28a:10 - 28b:11). Released first: 28b:12 - 29a:15 (20). Packets 2 and 3 are held.
- Source: Wikisource Talmud Bavli (CC-BY-SA), sha256 `02ca5882...eead`. Raw packets stay outside Git and travel privately.
- Review sample (4 random + 1 difficult per packet) was fixed in advance. Only the salt hash is committed (`PUBLIC_MANIFEST.json`); the salt and coordinates are withheld until the producer output is frozen.
- `RESERVATION.json` lists coordinate IDs and text hashes. `engineering/` holds the builder and the local output checker.
