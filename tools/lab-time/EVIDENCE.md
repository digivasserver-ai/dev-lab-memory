# Interval evidence — where the 1242 s went

Generated read-only from `timeline.jsonl` (the rows below are the file's own,
unmodified; the `re-read` column applies the DEFECT-8 rule at read time).

| # | t0 | t1 | width s | recorded | re-read |
|---|---|---|---|---|---|
| 1 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 2 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 3 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 4 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 5 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 6 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 7 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 8 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 9 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 10 | 09:03:39 | 09:03:39 | 0 | attended | attended |
| 11 | 09:03:39 | 09:03:40 | 1 | attended | attended |
| 12 | 09:03:40 | 09:03:40 | 0 | attended | attended |
| 13 | 09:03:40 | 09:03:40 | 0 | attended | attended |
| 14 | 09:03:40 | 09:03:40 | 0 | attended | attended |
| 15 | 09:03:40 | 09:03:40 | 0 | attended | attended |
| 16 | 09:03:40 | 09:03:41 | 1 | attended | attended |
| 17 | 09:03:41 | 09:03:41 | 0 | attended | attended |
| 18 | 09:03:41 | 09:03:41 | 0 | attended | attended |
| 19 | 09:03:41 | 09:03:41 | 0 | attended | attended |
| 20 | 09:03:41 | 09:03:42 | 1 | attended | attended |
| 21 | 09:03:42 | 09:03:42 | 0 | attended | attended |
| 22 | 09:03:42 | 09:03:42 | 0 | attended | attended |
| 23 | 09:03:42 | 09:03:42 | 0 | attended | attended |
| 24 | 09:03:42 | 09:04:00 | 18 | attended | attended |
| 25 | 09:04:00 | 09:04:00 | 0 | attended | attended |
| 26 | 09:04:00 | 09:04:01 | 1 | attended | attended |
| 27 | 09:04:01 | 09:04:01 | 0 | attended | attended |
| 28 | 09:04:01 | 09:04:01 | 0 | attended | attended |
| 29 | 09:04:01 | 09:05:21 | 80 | attended | attended |
| 30 | 09:05:21 | 09:05:39 | 18 | attended | attended |
| 31 | 09:05:39 | 09:26:21 | 1242 | attended | unobserved |

## Totals

- intervals recorded: 31
- intervals with non-zero width: 8
- **as recorded**: aware 120s blind 0s -> awareness 1.000
- **re-read by gap**: aware 120s blind 0s unobserved 1242s -> awareness 0.088

The single 1242 s interval is a stop between two runs, not a sample.
It alone moved awareness from 0.088 to 1.000.
