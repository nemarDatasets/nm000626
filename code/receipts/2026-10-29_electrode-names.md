# Receipt: electrodes.tsv names from the release `contact_name` column

**Claim**: the 826 electrodes.tsv rows were named by the release CSV's row index ("0", "1", ...), so no channel had a
position. Naming each row by the same CSV row's `contact_name` gives every one of the 717 channels in channels.tsv a row.
Coordinates and all other columns are unchanged.

**PR**: nemarDatasets/nm000626, data commit 30bfb4f92ad252181872f03e68c29955b5485282 (this receipt is the next commit).

## Source

- NEMAR nm000626 `origin/main` 7388dadad7fc2a5dee039046e34d824bd715e84b: the 6 `sub-P0n/ieeg/sub-P0n_electrodes.tsv`
  and `*_channels.tsv` (git blobs) and the 6 `*_ieeg.vhdr`. Each `.vhdr` sha256 equals its git-annex key and each tsv
  equals its git blob (column `files == main`).
- Upstream: OSF project pex8r (https://osf.io/pex8r/; Gimple et al., bioRxiv doi:10.1101/2025.11.12.688013), the 6
  `P0n/P0ncontact_coordinates_MNI_and_native_space.csv` and `P0n/channels_P0n.npy`, downloaded from osfstorage on
  2026-10-28 (sha256 of the CSVs below). Every main electrodes.tsv row equals the same-position row of these CSVs
  (column `rows = source`), so they are the files the converter read.
- Converter at main, `code/convert_herff.py`: it reads the CSV whose name contains `contact_coordinates` (l. 174-177),
  takes the name from `keys[0]` (l. 179) and x/y/z from the `*native*` columns (l. 180-184). `keys[0]` is the CSV's
  unnamed first column, which holds the row index 0..n-1. The label is in the `contact_name` column, written as a
  one-element list, e.g. `['LA1']`.

## Method

Per subject, with Python `csv` (strings compared exactly) and numpy for `channels_P0n.npy`:
- each main electrodes.tsv row against the CSV row at the same position: `name` == unnamed index column and x/y/z ==
  `x_cord_native_space`/`y_coord_native_space`/`z_coord_native_space` (column names as released);
- `contact_name` parsed with `\['([^']+)'\]`; the captured label is the derived name (the converter at the PR head
  strips `[]'`, which gives the same label for these one-element lists);
- PR head: electrodes.tsv names == derived names, x/y/z/size == main, channels.tsv == main;
- channels.tsv names present in electrodes.tsv at main and at the head; channel names of the `.vhdr` and of the release
  `channels_P0n.npy` against channels.tsv.

## Result

| subject | rows | rows = source (index, native x/y/z) | contact_name ['X'] | unique names | channels | vhdr == channels.tsv | npy == channels.tsv | files == main | channels with a row: main | channels with a row: head | head names = contact_name | head other columns == main |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-P01 | 149 | 149 | 149 | True | 127 | True | True | True | 0 | 127 | True | True |
| sub-P02 | 124 | 124 | 124 | True | 122 | True | True | True | 0 | 122 | True | True |
| sub-P03 | 159 | 159 | 159 | True | 157 | True | True | True | 0 | 157 | True | True |
| sub-P04 | 155 | 155 | 155 | True | 127 | True | True | True | 0 | 127 | True | True |
| sub-P05 | 59 | 59 | 59 | True | 57 | True | True | True | 0 | 57 | True | True |
| sub-P06 | 180 | 180 | 180 | True | 127 | True | True | True | 0 | 127 | True | True |

Total: 826 electrodes.tsv rows, 717 channels; channels with an electrodes.tsv row: 0 at main, 717 at head. The other
109 rows are contacts listed in the CSV without a recorded channel; they stay in electrodes.tsv.

Source CSV sha256:
- P01contact_coordinates_MNI_and_native_space.csv c04605ba041dfdd2a3e8fd71a6d56bed1e76e265765457d1bad65d4066ce2168
- P02contact_coordinates_MNI_and_native_space.csv 8e9025a1331a9d7585dda296ee5d3a05006ba9d25cf8491247b288df3b9c1f35
- P03contact_coordinates_MNI_and_native_space.csv 769ba5c826258526e0bfd227f62570bec2be90d249973f43bc24e470d865cb3e
- P04contact_coordinates_MNI_and_native_space.csv f9b20881c83fcc848106e98ce9fea204ea88721195da2b0907daef44946e70e0
- P05contact_coordinates_MNI_and_native_space.csv f307d8d7df1900c488d2863c9e61f544841e4060b52eec1fe3c00602976e0ff0
- P06contact_coordinates_MNI_and_native_space.csv aa3ae6ae480a3c8883c84cf6ecd81986c2c9cec8a62d94dc77196b8facdacc9b

**Coverage**: 6 of 6 subjects, 826 of 826 electrodes.tsv rows, 717 of 717 channels.

Reproduce: `python code/receipts/2026-10-29_electrode-names.py <nm000626 root> <nm000626 git clone> <OSF pex8r dir>`
(Slurm job 14027392, Python 3.12.15, numpy 2.5.4).
