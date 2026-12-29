# Conversion code

## Shipped helpers and provenance (close-out, 3 Nov 2026)

Conversion scripts: `code/convert_herff.py`.

Helper file copied byte-identically from the conversion workspace (`P` is `projects/ieeg-nemar-handoff` in that workspace):

| file | origin | sha256 | why |
|---|---|---|---|
| `code/bv.py` | `P/harness/unlock400/bv.py` | `40ee433c415267d39a69f4a99f032431d5c40d9c5c24fe06791de55144ef515b` | imported by `code/convert_herff.py` |

The helper copies are the harness versions as of 3 Nov 2026. A helper may have been edited after this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `numpy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

The scripts are not byte-identical to the versions that were run. In `convert_herff.py` and `fc_lsl626.py` the absolute paths of the conversion environment were replaced by the placeholders `<WORK>` and `<SCRATCH>` (listed in `PATHS.md`), and mentions of that environment in comments were made generic. In `sampling_nominal_fs.py` the text on the origin of the 1024 Hz value was corrected and its file names were made neutral. The processing steps were not changed.
