"""Fix-all lane C (Oct 2026): nm000626 evidence for the sampling rate. Reads the release's LSL timestamps (sEEG_timestamps_P##.npy)
and data (sEEG_data_P##.npy) of OSF pex8r and reports per participant: N, span, (N-1)/span, dt quantiles, gaps (> 1.5/1024 s)
and the time they add, the rate of a linear fit of timestamp vs sample index, the rate over gap-free stretches, and the 50 Hz mains
peak position (whole-run spectrum, nominal 1024 Hz vs timestamp rate). Output JSON lines."""
import json, os, re, sys
import numpy as np
F = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/find9/lit/herff-uninformedchoice/files"
out = []
for P in sorted(d for d in os.listdir(F) if re.fullmatch(r"P\d\d", d)):
    ts = np.load(f"{F}/{P}/sEEG_timestamps_{P}.npy").ravel().astype(np.float64)
    n = ts.size; span = ts[-1] - ts[0]; dt = np.diff(ts)
    gap = dt > 1.5 / 1024
    idx = np.arange(n)
    a, b = np.polyfit(idx, ts, 1); res = ts - (a * idx + b)
    # gap-free stretches: rate from samples that are in runs without gaps (weighted)
    seg_starts = np.r_[0, np.where(gap)[0] + 1]; seg_ends = np.r_[np.where(gap)[0], n - 1]
    num = sum(e - s for s, e in zip(seg_starts, seg_ends)); den = sum(ts[e] - ts[s] for s, e in zip(seg_starts, seg_ends))
    rate_nogap = num / den if den > 0 else float("nan")
    q = np.quantile(dt, [0, 0.01, 0.25, 0.5, 0.75, 0.99, 1])
    # mains peak: median across channels of the 45-55 Hz peak, from a zero-padded spectrum of the first channel-mean-removed data
    x = np.load(f"{F}/{P}/sEEG_data_{P}.npy", mmap_mode="r")
    if x.shape[0] != n:
        x = x.T
    sel = np.linspace(0, x.shape[1] - 1, min(16, x.shape[1])).astype(int)
    pk = []
    for c in sel:
        s = np.asarray(x[:, c], dtype=np.float64); s = s - s.mean()
        nfft = 1 << int(np.ceil(np.log2(len(s) * 8)))
        S = np.abs(np.fft.rfft(s * np.hanning(len(s)), nfft)); f = np.fft.rfftfreq(nfft, 1 / 1024.0)
        m = (f > 45) & (f < 55); k = np.argmax(S[m]); fk = f[m][k]
        if S[m][k] > 5 * np.median(S[m]):
            pk.append(fk)
    pkn = float(np.median(pk)) if pk else None
    r = dict(P=P, n=int(n), span_s=float(span), rate_N_over_span=float((n - 1) / span), rate_linfit=float(1 / a), rate_gapfree=float(rate_nogap),
             n_gaps=int(gap.sum()), gap_excess_s=float((dt[gap] - 1 / 1024).sum()), dt_quantiles_ms=[float(v * 1e3) for v in q],
             n_dt_le0=int((dt <= 0).sum()), linfit_resid_ms_maxabs=float(np.max(np.abs(res)) * 1e3),
             mains_peak_hz_at_1024=pkn, mains_peak_hz_at_ts_rate=(pkn * ((n - 1) / span) / 1024 if pkn else None), n_ch_with_peak=len(pk),
             expected_duration_at_1024_s=float(n / 1024))
    print(json.dumps(r), flush=True); out.append(r)
json.dump(out, open("/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/jfb1030/fixall-C/lsl626.json", "w"), indent=1)
print("LSL626_DONE")
