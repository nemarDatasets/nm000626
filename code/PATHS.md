# Path placeholders in `code/` (close-out, 3 Nov 2026)

The conversion scripts were run on a computing cluster inside Kubernetes Jobs. The absolute paths of that environment were replaced by the placeholders `<WORK>` and `<SCRATCH>` after the run, so the scripts here differ from the ones that were run in those paths. To re-run a script, replace each placeholder path with the location named in the last column.

| file | line | path in this copy | what it is / what to use |
|---|---|---|---|
| `code/convert_herff.py` | 21 | `<WORK>` | earlier campaign root on the cluster (no longer exists); read it as your working directory |
| `code/convert_herff.py` | 31 | `<SCRATCH>/find9/lit/` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/fc_lsl626.py` | 7 | `<WORK><SCRATCH>/find9/lit/herff-uninformedchoice/files` | campaign work directory on the cluster (source download / build output); replace with your own working directory |
| `code/fc_lsl626.py` | 40 | `<WORK><SCRATCH>/fixrun/fixall-C/lsl626.json` | campaign work directory on the cluster (source download / build output); replace with your own working directory |
