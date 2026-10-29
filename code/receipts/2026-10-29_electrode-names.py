"""Receipt: electrodes.tsv names from the release contact_name column (nm000626).

Usage: python 2026-10-29_electrode-names.py <nm000626 root> <nm000626 git clone> <OSF pex8r dir>

<nm000626 root> holds origin/main with the annexed .vhdr fetched, <nm000626 git clone> has origin/main and the
PR branch checked out, <OSF pex8r dir> holds P##/P##contact_coordinates_MNI_and_native_space.csv and
P##/channels_P##.npy of the OSF project pex8r.
"""

import csv
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

REF = "origin/main"
NATIVE = ("x_cord_native_space", "y_coord_native_space", "z_coord_native_space")  # column names as released
CONTACT = re.compile(r"\['([^']+)'\]")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    return h.hexdigest()


def git(clone: Path, *args: str) -> bytes:
    out = subprocess.run(["git", "-C", clone, *args], capture_output=True)
    assert out.returncode == 0, out.stderr.decode()
    return out.stdout


def same_as_main(root: Path, clone: Path, rel: str) -> bool:
    """File equals origin/main: sha256 = git-annex key, or bytes = git blob."""
    blob = git(clone, "show", f"{REF}:{rel}")
    if blob.startswith(b"/annex/objects/SHA256E-"):
        return blob.decode().split("--")[1].split(".")[0] == digest(root / rel)
    return blob == (root / rel).read_bytes()


def tsv(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text), delimiter="\t"))


def vhdr_names(path: Path) -> list[str]:
    names, section = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            section = line.strip()
        elif section == "[Channel Infos]" and re.match(r"Ch\d+=", line):
            names.append(line.split("=", 1)[1].split(",")[0])
    return names


def main() -> None:
    root, clone, osf = map(Path, sys.argv[1:4])
    main_sha = git(clone, "rev-parse", REF).decode().strip()
    head_sha = git(clone, "rev-parse", "HEAD").decode().strip()
    print(f"origin/main {main_sha}, PR head {head_sha}\n")
    cols = ["subject", "rows", "rows = source (index, native x/y/z)", "contact_name ['X']", "unique names",
            "channels", "vhdr == channels.tsv", "npy == channels.tsv", "files == main",
            "channels with a row: main", "channels with a row: head", "head names = contact_name",
            "head other columns == main"]
    print("| " + " | ".join(cols) + " |")
    print("|---" * len(cols) + "|")
    totals = np.zeros(4, dtype=int)
    sums = []
    for sub_dir in sorted(root.glob("sub-P*")):
        sub = sub_dir.name
        p = sub[4:]
        rel_el = f"{sub}/ieeg/{sub}_electrodes.tsv"
        rel_ch = f"{sub}/ieeg/{sub}_task-uninformedchoice_channels.tsv"
        rel_vh = f"{sub}/ieeg/{sub}_task-uninformedchoice_ieeg.vhdr"
        main_el = tsv(git(clone, "show", f"{REF}:{rel_el}").decode())
        head_el = tsv(git(clone, "show", f"HEAD:{rel_el}").decode())
        channels = [r[0] for r in tsv(git(clone, "show", f"{REF}:{rel_ch}").decode())[1:]]
        assert git(clone, "show", f"HEAD:{rel_ch}") == git(clone, "show", f"{REF}:{rel_ch}")
        src_path = osf / p / f"{p}contact_coordinates_MNI_and_native_space.csv"
        src = list(csv.DictReader(src_path.open(newline="")))
        sums.append((src_path.name, digest(src_path)))
        assert main_el[0] == head_el[0] == ["name", "x", "y", "z", "size"], (main_el[0], head_el[0])
        body_main, body_head = main_el[1:], head_el[1:]
        identical = sum(
            row[:4] == [s[""], *(s[c] for c in NATIVE)] for row, s in zip(body_main, src)
        ) if len(src) == len(body_main) else 0
        parsed = [CONTACT.fullmatch(s["contact_name"]) for s in src]
        derived = [m[1] for m in parsed if m]
        main_names = {row[0] for row in body_main}
        head_names = [row[0] for row in body_head]
        npy = [str(c).strip() for c in np.load(osf / p / f"channels_{p}.npy").ravel()]
        files_main = all(same_as_main(root, clone, rel) for rel in (rel_el, rel_ch, rel_vh))
        row = [
            sub, len(body_main), identical, sum(m is not None for m in parsed), len(set(derived)) == len(derived),
            len(channels), vhdr_names(root / rel_vh) == channels, npy == channels, files_main,
            sum(c in main_names for c in channels), sum(c in set(head_names) for c in channels),
            head_names == derived, [r[1:] for r in body_head] == [r[1:] for r in body_main],
        ]
        totals += [len(body_main), len(channels), row[9], row[10]]
        print("| " + " | ".join(map(str, row)) + " |")
    print(f"\nTotal: {totals[0]} electrodes.tsv rows, {totals[1]} channels; channels with an electrodes.tsv row: "
          f"{totals[2]} at main, {totals[3]} at head\n")
    print("Source CSV sha256:")
    for name, sha in sums:
        print(f"- {name} {sha}")
    print(f"\nPython {sys.version.split()[0]}, numpy {np.__version__}")


if __name__ == "__main__":
    main()
