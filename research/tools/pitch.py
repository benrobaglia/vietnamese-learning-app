"""Pitch tracking helpers (numpy only). Autocorrelation method with window correction
(after Boersma 1993) and a Viterbi pass to avoid octave jumps."""
import numpy as np

def track(x, sr, fmin=70.0, fmax=420.0, hop=0.01, win=0.04, voicing=0.45, silence_db=-45.0):
    """Return (times, f0) with f0 = nan where unvoiced."""
    n = int(win * sr); h = int(hop * sr)
    if len(x) < n + h: return np.array([]), np.array([])
    w = np.hanning(n)
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    rw = np.fft.irfft(np.abs(np.fft.rfft(w, nfft)) ** 2)[:n]; rw /= rw[0]
    lo, hi = int(sr / fmax), min(int(sr / fmin), n // 2)
    gmax = np.abs(x).max() + 1e-9
    T, cands = [], []
    for st in range(0, len(x) - n, h):
        fr = x[st:st + n]; fr = fr - fr.mean()
        T.append((st + n / 2) / sr)
        rms = np.sqrt((fr ** 2).mean())
        if 20 * np.log10(rms / gmax + 1e-9) < silence_db + 20 or rms < 1e-4:
            cands.append([]); continue
        ac = np.fft.irfft(np.abs(np.fft.rfft(fr * w, nfft)) ** 2)[:n]
        ac = ac / (ac[0] + 1e-12) / np.maximum(rw, 1e-3)
        seg = ac[lo:hi]
        pk = np.where((seg[1:-1] > seg[:-2]) & (seg[1:-1] >= seg[2:]) & (seg[1:-1] > voicing))[0] + 1
        c = []
        for p in pk[np.argsort(seg[pk])[::-1][:4]]:
            a, b, d = seg[p - 1], seg[p], seg[p + 1]
            off = 0.5 * (a - d) / (a - 2 * b + d + 1e-12)
            c.append((sr / (lo + p + off), float(min(b, 1.0))))
        cands.append(c)
    # Viterbi over candidates (+ unvoiced state)
    N = len(cands); UV = (0.0, voicing)
    states = [c + [UV] for c in cands]
    cost = [np.array([1.0 - s[1] for s in st]) for st in states]
    back = []
    for i in range(1, N):
        prev, cur = states[i - 1], states[i]
        tr = np.zeros((len(cur), len(prev)))
        for a, (fa, _) in enumerate(cur):
            for b, (fb, _) in enumerate(prev):
                if fa == 0 and fb == 0: tr[a, b] = 0
                elif fa == 0 or fb == 0: tr[a, b] = 0.25
                else: tr[a, b] = 1.2 * abs(np.log2(fa / fb))
        tot = tr + cost[i - 1][None, :]
        back.append(tot.argmin(axis=1))
        cost[i] = cost[i] + tot.min(axis=1)
    f0 = np.full(N, np.nan)
    if N:
        k = int(cost[-1].argmin())
        for i in range(N - 1, -1, -1):
            f = states[i][k][0]
            f0[i] = f if f > 0 else np.nan
            if i > 0: k = int(back[i - 1][k])
    return np.array(T), f0

def contour(x, sr, points=12, **kw):
    """Longest voiced stretch resampled to `points` values in Hz. None if too little voicing."""
    t, f0 = track(x, sr, **kw)
    v = ~np.isnan(f0)
    if v.sum() < 6: return None
    # bridge unvoiced gaps of up to 3 frames, then keep the longest run
    idx = np.where(v)[0]
    runs = np.split(idx, np.where(np.diff(idx) > 4)[0] + 1)
    run = max(runs, key=len)
    if len(run) < 6: return None
    tt, ff = t[run], f0[run]
    g = np.linspace(tt[0], tt[-1], points)
    return dict(hz=np.interp(g, tt, ff), start=float(tt[0]), end=float(tt[-1]), voiced_s=float(tt[-1] - tt[0]))
