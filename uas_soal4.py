"""UAS Matematika Diskrit Terapan - Soal 4: baterai + PV + rantai Markov.
Membandingkan aturan staf ("isi penuh hanya jika hari ini Hujan") dengan
kebijakan optimal hasil dynamic programming. Butuh: numpy.
"""
import numpy as np

P = np.array([[.7, .2, .1],      # Cerah
              [.3, .4, .3],      # Berawan
              [.2, .3, .5]])     # Hujan
PV = np.array([400, 250, 100])
NAMA = ["Cerah", "Berawan", "Hujan"]
D, KAP, H_SIANG, H_MALAM = 350, 200, 1600, 1000
S = range(0, KAP + 1, 50)
T, N, SEED = 30, 10_000, 2026


def transisi(s, u, w2):
    """Mengembalikan (isi baterai besok, beli siang, PV terbuang)."""
    x = s + u + PV[w2] - D
    return min(KAP, max(0, x)), max(0, -x), max(0, x - KAP)


def bellman(T):
    """Induksi mundur. V[t][s,w] = biaya minimum dari malam t sampai T."""
    V = np.zeros((T + 1, len(S), 3))
    pi = np.zeros((T, len(S), 3), int)
    for t in range(T - 1, -1, -1):
        for i, s in enumerate(S):
            for w in range(3):
                q = {}
                for u in range(0, KAP - s + 1, 50):
                    q[u] = H_MALAM * u
                    for w2 in range(3):
                        s2, beli, _ = transisi(s, u, w2)
                        q[u] += P[w, w2] * (H_SIANG * beli + V[t + 1, s2 // 50, w2])
                pi[t, i, w] = min(q, key=q.get)
                V[t, i, w] = q[pi[t, i, w]]
    return V, pi


def staf(t, s, w):
    return KAP - s if w == 2 else 0


def nilai_kebijakan(aturan, T):
    """Biaya harapan eksak suatu aturan (pembanding hasil simulasi)."""
    V = np.zeros((len(S), 3))
    for t in range(T - 1, -1, -1):
        B = np.zeros_like(V)
        for i, s in enumerate(S):
            for w in range(3):
                u = aturan(t, s, w)
                B[i, w] = H_MALAM * u
                for w2 in range(3):
                    s2, beli, _ = transisi(s, u, w2)
                    B[i, w] += P[w, w2] * (H_SIANG * beli + V[s2 // 50, w2])
        V = B
    return V


def simulasi(aturan, cuaca):
    """cuaca: array (N, T+1). Hasil: biaya, beli siang, PV terbuang per ulangan."""
    hasil = np.zeros((len(cuaca), 3))
    for n, c in enumerate(cuaca):
        s = 0
        for t in range(T):
            u = aturan(t, s, c[t])
            s, beli, buang = transisi(s, u, c[t + 1])
            hasil[n] += (H_MALAM * u + H_SIANG * beli, beli, buang)
    return hasil


def buat_cuaca(rng, pi0):
    c = np.zeros((N, T + 1), int)
    c[:, 0] = rng.choice(3, N, p=pi0)
    kum = P.cumsum(1)
    for t in range(T):
        c[:, t + 1] = (rng.random(N)[:, None] > kum[c[:, t]]).sum(1).clip(max=2)
    return c


if __name__ == "__main__":
    A = np.vstack([P.T - np.eye(3), np.ones(3)])
    pi0 = np.linalg.lstsq(A, [0, 0, 0, 1], rcond=None)[0]
    print("P^2 =\n", P @ P)
    print("stasioner =", pi0.round(4), " rata-rata PV =", round(pi0 @ PV, 4))

    V, pi = bellman(T)
    print("\nKebijakan DP malam ke-1 (kolom: Cerah, Berawan, Hujan)")
    for i, s in enumerate(S):
        print(f"  s={s:3d}", pi[0, i])
    beda = [t + 1 for t in range(T) if (pi[t] != pi[0]).any()]
    print("Malam dengan kebijakan berbeda:", beda)
    for t in beda:
        print(f"  malam {t}:", pi[t - 1].tolist())

    cuaca = buat_cuaca(np.random.default_rng(SEED), pi0)
    a = simulasi(staf, cuaca)                                 # cuaca yang sama
    b = simulasi(lambda t, s, w: pi[t, s // 50, w], cuaca)    # untuk keduanya
    for nama, h in (("Staf", a), ("DP", b)):
        print(f"{nama:5s} biaya={h[:,0].mean():.0f} (sd {h[:,0].std(ddof=1):.0f}) "
              f"beli siang={h[:,1].mean():.2f} PV terbuang={h[:,2].mean():.2f} "
              f"P95 biaya={np.percentile(h[:,0],95):.0f}")
    d = a[:, 0] - b[:, 0]
    se = d.std(ddof=1) / N ** .5
    print(f"Selisih={d.mean():.0f} sd={d.std(ddof=1):.0f} "
          f"IK95%=[{d.mean()-1.96*se:.0f}; {d.mean()+1.96*se:.0f}] "
          f"DP lebih murah/sama: {(d>=0).mean():.4f}")
    print("Eksak: staf", round(pi0 @ nilai_kebijakan(staf, T)[0]),
          " DP", round(pi0 @ V[0, 0]))
