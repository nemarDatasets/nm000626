# Absolute paths in `code/` (close-out, 3 Nov 2026)

The conversion scripts were run on a computing cluster inside Kubernetes Jobs and keep the paths of that environment. They are listed here instead of being edited, so the scripts stay exactly as run. To re-run a script, replace each path with the location named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/convert_herff.py` | 21 | `<WORK>/ieeg-nemar-20261001` | earlier campaign root on the cluster (no longer exists); read it as your working directory |
| `code/convert_herff.py` | 31 | `/work/find9/lit/` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/fc_lsl626.py` | 7 | `<WORK>/ieeg-nemar-20261005/work/find9/lit/herff-uninformedchoice/files` | campaign work directory on the cluster (source download / build output); replace with your own working directory |
| `code/fc_lsl626.py` | 40 | `<WORK>/ieeg-nemar-20261005/work/jfb1030/fixall-C/lsl626.json` | campaign work directory on the cluster (source download / build output); replace with your own working directory |
