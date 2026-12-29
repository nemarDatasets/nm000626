#!/usr/bin/env python3
"""fixrun fix-all (Oct 2026), nm000626 (Julien Gadonneix report #2): SamplingFrequency = nominal 1024 Hz (Micromed amplifier,
as set in the authors' analysis code, eeg_sr=1024; not stated in the paper) instead of the rate derived from the release's LSL timestamps (1023.998-1024.123 Hz).
Evidence (fc_lsl626.py, cluster job ieeg-jfbc-lsl626-1030201355, lsl626.json): the released timestamps are NOT monotonic
(90-3,964 backward steps per run, down to -36 ms; linear-fit residuals 2-46 ms), i.e. they are jittered receive times of the
recording computer, and the rates derived from them scatter around 1024 Hz (4 of 6 runs within 7 ppm, at most +120 ppm) without
a common offset: they measure the computer clock against the amplifier, not a different amplifier rate. The samples are
contiguous in the release. Header, sidecars and event times are changed TOGETHER; sample positions are unchanged.
Per run: .vhdr SamplingInterval = 976.5625 us (deposited header verified against its annex key, rewritten as a plain git file);
_ieeg.json SamplingFrequency 1024, RecordingDuration = N/1024, the timestamp rate kept in SubjectArtefactDescription;
channels.tsv sampling_frequency 1024; events.tsv onset = sample/1024 and duration = n_samples/1024 (n_samples = old duration x
old rate, checked integral); participants.tsv duration_s = N/1024.
Usage: sampling_nominal_fs.py <clone> <deposit tree> [--write]"""
import csv, glob, hashlib, json, os, re, sys
C, T = sys.argv[1], sys.argv[2]
WRITE = "--write" in sys.argv
FS = 1024.0


def key_of(p):
    if os.path.islink(p):
        return os.path.basename(os.readlink(p))
    h = open(p, "rb").read(300)
    assert h.startswith(b"/annex/objects/"), p
    return os.path.basename(h.decode().strip())


def rtsv(p):
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))


def wtsv(p, rows, cols):
    if not WRITE:
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])


def fmt(x):
    return repr(round(x, 6))


rep = []
dur = {}
for js in sorted(glob.glob(f"{C}/sub-*/ieeg/*_ieeg.json")):
    stem = js[: -len("_ieeg.json")]; rel = os.path.relpath(stem, C); sub = rel.split("/")[0]
    sc = json.load(open(js, encoding="utf-8")); fs0 = float(sc["SamplingFrequency"])
    ch = rtsv(stem + "_channels.tsv"); nch = len(ch)
    k = key_of(stem + "_ieeg.eeg"); size = int(re.match(r"SHA256E-s(\d+)--", k).group(1))
    assert size % (4 * nch) == 0, (rel, size, nch); N = size // (4 * nch)
    assert abs(sc["RecordingDuration"] * fs0 - N) < 1.0, (rel, sc["RecordingDuration"] * fs0, N)
    # header
    kv = key_of(stem + "_ieeg.vhdr"); m = re.match(r"SHA256E-s(\d+)--([0-9a-f]{64})", kv)
    b = open(f"{T}/{rel}_ieeg.vhdr", "rb").read()
    assert len(b) == int(m.group(1)) and hashlib.sha256(b).hexdigest() == m.group(2), ("tree header != key", rel)
    s = b.decode("utf-8"); s2, nsub = re.subn(r"^SamplingInterval=[0-9.]+$", "SamplingInterval=976.5625", s, flags=re.M)
    assert nsub == 1 and s2 != s, rel
    assert re.search(r"^NumberOfChannels=%d$" % nch, s, flags=re.M), rel
    # events
    ev = rtsv(stem + "_events.tsv"); cols = list(ev[0].keys()) if ev else []
    nbad = 0
    for r in ev:
        smp = int(r["sample"])
        if round(float(r["onset"]) * fs0) != smp:
            nbad += 1
        r["onset"] = fmt(smp / FS)
        if r["duration"] not in ("n/a",):
            nd = float(r["duration"]) * fs0
            assert abs(nd - round(nd)) < 0.01, (rel, r["duration"], nd)
            r["duration"] = fmt(round(nd) / FS)
    assert nbad == 0, (rel, "onset/sample mismatch", nbad)
    last_end = max((int(r["sample"]) + round(float(r["duration"]) * FS) for r in ev), default=0)
    assert last_end <= N, (rel, last_end, N)
    for r in ch:
        r["sampling_frequency"] = "1024.0"
    sc["SamplingFrequency"] = FS; sc["RecordingDuration"] = N / FS
    sad = sc.get("SubjectArtefactDescription", "")
    add = (f" Rate derived from the release's LSL timestamps: {fs0} Hz (computer receive times, jittered); SamplingFrequency is "
           f"1024 Hz, as set in the authors' analysis code (eeg_sr=1024); the paper does not state a rate.")
    if "nominal amplifier rate 1024 Hz" not in sad:
        sc["SubjectArtefactDescription"] = (sad + add).strip()
    dur[sub] = N / FS
    rep.append(dict(run=rel, fs_old=fs0, n_samples=N, n_channels=nch, duration_old=round(N / fs0, 3), duration_new=round(N / FS, 3), n_events=len(ev),
                    max_onset_shift_ms=round(max((int(r["sample"]) / fs0 - int(r["sample"]) / FS for r in ev), default=0, key=abs) * 1e3, 3)))
    print("RUN", json.dumps(rep[-1]))
    if WRITE:
        p = stem + "_ieeg.vhdr"; os.remove(p); open(p, "w", encoding="utf-8", newline="").write(s2)
        json.dump(sc, open(js, "w", encoding="utf-8"), indent=2, ensure_ascii=False); open(js, "a").write("\n")
        wtsv(stem + "_events.tsv", ev, cols)
        wtsv(stem + "_channels.tsv", ch, list(ch[0].keys()))
pp = f"{C}/participants.tsv"; P = rtsv(pp)
for r in P:
    if r["participant_id"] in dur:
        r["duration_s"] = str(round(dur[r["participant_id"]], 2))
wtsv(pp, P, list(P[0].keys()))
json.dump(rep, open(f"{C}/code/sampling_nominal_fs_report.json" if WRITE else "/dev/null", "w"), indent=1)
print("NOMINAL_FS_DONE runs", len(rep), "write" if WRITE else "dry")
