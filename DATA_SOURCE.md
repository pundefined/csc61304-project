# Dataset source log: OpenPowerlifting

## Source
- **Project:** OpenPowerlifting, https://www.openpowerlifting.org
- **Data repo:** https://gitlab.com/openpowerlifting/opl-data
- **CSV docs:** https://openpowerlifting.gitlab.io/opl-csv/bulk-csv-docs.html
- **Download URL used:** https://openpowerlifting.gitlab.io/opl-csv/files/openpowerlifting-latest.zip
- **Licence:** Public domain (see `LICENSE.txt` in the zip). Attribution not required but requested.

Suggested attribution text (from their LICENSE.txt):
> This page uses data from the OpenPowerlifting project, https://www.openpowerlifting.org. You may download a copy of the data at https://gitlab.com/openpowerlifting/opl-data.

## Download record
- **Downloaded:** 2026-12-01 (08:34 UTC)
- **Snapshot inside zip:** `openpowerlifting-2026-11-28` (server `last-modified`: Sat, 28 Nov 2026 03:05:16 GMT)
- **Zip:** `data_raw/opl.zip`, 171,880,988 bytes
- **Zip SHA-256:** `febfd2b7801c5630c16fc1cbf5bd81218f1732d457b6958c11a7dd4b80647c88`
- **CSV:** `data_raw/extracted/openpowerlifting-2026-11-28/openpowerlifting-2026-11-28-8f6b8c6a.csv` (834,473,925 bytes)
- Note: `-latest.zip` changes over time, so cite the snapshot date above, not "latest".

## First-look profile (script: `scripts/profile_opl.py`, stdlib only)
- **Rows:** 4,079,444, **columns:** 42 (one row = one lifter at one meet)
- **Date range:** 1964 to 2026
- **Full-row duplicates:** 4,247
- **Sex:** M 2,937,063 / F 1,142,179 / Mx 202
- **Event:** SBD 2,946,222 (full power), B 808,216, D 221,516, BD 76,599, S 20,173, SB 4,190, SD 2,528
- **Equipment:** Raw 1.96M, Single-ply 1.42M, Unlimited 325k, Wraps 244k, Multi-ply 132k, Straps 119
- **Tested:** "Yes" 3.11M, blank 969k (blank = not tested)
- **Federations:** 483 distinct, **countries:** 199 distinct (USA 2.1M, Russia 418k)
- **Place:** 163 distinct values, mixes numbers with codes such as DQ (247,793)

Missing values (% of rows), selected:
- Age 35.9, AgeClass 26.8, BodyweightKg 1.1, Tested 23.7, State 78.6, ParentFederation 39.3
- Attempt columns (Squat1Kg etc.) 52 to 68; fourth attempts about 99; TotalKg 6.7

Candidate target check (SBD rows only):
- Deadlift3Kg present on 1,252,300 of 2,946,222 SBD rows (about 43%)
- Negative value = failed attempt: third deadlift made 746,171, failed 506,129 (about 40% fail)

## Notes / caveats
- Attempt-level columns are missing on most rows, so any attempt-based target shrinks the usable data a lot.
- Using `Best3*`, `TotalKg`, `Dots`, `Wilks`, `Goodlift` or `Place` as features for an attempt-level target would leak.
- Raw files are in `data_raw/` and should not be edited. Do cleaning in the notebook.
