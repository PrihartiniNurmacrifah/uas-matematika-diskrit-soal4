# Soal 4: Panel Surya, Baterai, dan Cuaca

Kode untuk UAS Matematika Diskrit Terapan, S2 Teknik Elektro, Universitas Negeri Surabaya.

Kode ini menghitung kebijakan pengisian baterai terbaik dengan dynamic programming (persamaan Bellman), lalu membandingkannya dengan aturan staf ("isi baterai penuh hanya jika hari ini Hujan") lewat simulasi Monte Carlo.

## Cara menjalankan

```
pip install numpy
python uas_soal4.py
```

## Isi kode

- `transisi`: isi baterai besok, pembelian siang, dan PV yang terbuang
- `bellman`: tabel biaya minimum dan kebijakan terbaik
- `staf`: aturan sederhana dari staf
- `nilai_kebijakan`: biaya harapan suatu aturan, dihitung tanpa simulasi
- `buat_cuaca` dan `simulasi`: simulasi Monte Carlo

## Hasil (30 hari, 50.000 pengulangan, seed 2045)

| Ukuran rata-rata | Aturan staf | Kebijakan DP |
|---|---|---|
| Total biaya (Rp) | 3.203.164 | 3.050.628 |
| Listrik dibeli siang (kWh) | 1.026,71 | 684,41 |
| PV terbuang (kWh) | 380,60 | 434,81 |

Kebijakan DP lebih hemat rata-rata Rp152.536 per 30 hari.

## Deklarasi penggunaan AI

Kode dan README ini dibuat dengan bantuan Claude (Anthropic).
