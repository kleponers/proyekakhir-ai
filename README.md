# Proyek Akhir KOM1327 - Penjadwalan Otomatis Menggunakan CSP

**Mata Kuliah:** Kecerdasan Buatan (KOM1327) - Ilmu Komputer, IPB University (2026/2027)  
**Kelompok 11** - Topik 2: Penjadwalan Otomatis Menggunakan *Constraint Satisfaction Problem* (CSP)

## Anggota Kelompok

| Nama | NIM | Peran Utama |
|---|---|---|
| Micko Fahraezi | M0403241033 | Formulasi masalah, tinjauan metode, perancangan eksperimen |
| Kevin Neisa Aulia Iskandar | M0403241101 | Persiapan data sintetis & representasi input CSP |
| Naura Girlastin Bachri | M0403241124 | Implementasi solver CSP, pengujian, & visualisasi interaktif |
| Rafiqi Zaldi Riyatno | M0403241116 | Evaluasi, analisis hasil, visualisasi, & integrasi dokumentasi |

## Struktur Repositori

```text
proyekakhir-ai/
├── generate_data.py                   # Pembangkit dataset sintetis 4 skenario (random_seed = 42)
├── csp_input.py                       # Loader, validator, & representasi formal CSP (X, D, C)
├── Kelompok 11_Proyek Akhir_CSP.ipynb # Notebook utama implementasi 5 solver CSP & eksperimen
├── index.html                         # Visualizer interaktif penjadwalan CSP (deployed di Vercel)
├── data/
│   ├── manifest.json
│   ├── scenario_mudah.json
│   ├── scenario_padat.json
│   ├── scenario_konflik_tinggi.json
│   ├── scenario_tanpa_solusi.json
│   └── csv/                           # Ekspor CSV (courses, rooms, conflicts) per skenario
└── README.md
```

## Ringkasan 4 Skenario Dataset (`RANDOM_SEED = 42`)

| Skenario | Mata Kuliah | Ruang | Slot Waktu | Konflik Peserta | Status |
|---|---:|---:|---:|---:|---|
| `mudah` | 5 | 3 | 6 | 2 | Solvable (0 konflik) |
| `padat` | 8 | 3 | 4 | 7 | Solvable (0 konflik) |
| `konflik_tinggi` | 8 | 3 | 5 | 19 | Solvable (0 konflik) |
| `tanpa_solusi` | 6 | 3 | 4 | 11 *(clique K5)* | Unsatisfiable |

## Metode Solver & Ringkasan Evaluasi

Eksperimen membandingkan 5 konfigurasi *Backtracking Search*: **Standard**, **MRV**, **Forward Checking (FC)**, **MRV + FC**, dan **MRV + LCV + FC**. Seluruh konfigurasi menghasilkan **0 *hard conflict*** pada 3 skenario *solvable* dan mendeteksi ketiadaan solusi pada `tanpa_solusi`.

| Metode | `konflik_tinggi` (Nodes / Backtracks) | `tanpa_solusi` (Nodes / Backtracks) |
|---|---:|---:|
| Standard | 77 / 68 | 6.169 / 6.168 |
| MRV | 9 / 0 | 317 / 316 |
| Forward Checking (FC) | 42 / 59 | 2.425 / 5.880 |
| MRV + FC | 9 / 0 | 125 / 316 |
| MRV + LCV + FC | 9 / 0 | 125 / 316 |

## Cara Menjalankan

1. **Jalankan Notebook Eksperimen (Google Colab / Jupyter):**
   Buka `Kelompok 11_Proyek Akhir_CSP.ipynb` di Jupyter atau [Google Colab](https://colab.research.google.com/drive/1_KDlIcAkmgHQIaQpziLU21uDH05jG07C?usp=sharing), lalu jalankan seluruh cell secara berurutan.
2. **Buka Visualizer Interaktif:**
   Akses versi *live* di [https://demo-csp-jadwal.vercel.app](https://demo-csp-jadwal.vercel.app) atau buka langsung `index.html` di browser lokal.
3. **Generate ulang dataset / cek representasi input CSP (opsional):**
   ```bash
   python generate_data.py
   python csp_input.py
   ```
4. **Contoh pemakaian modul `csp_input.py`:**
   ```python
   from csp_input import load_all_scenarios

   scenarios = load_all_scenarios("data")
   csp = scenarios["konflik_tinggi"]

   # Komponen formal CSP:
   # csp.variables  -> list ID mata kuliah (["MK1", ...])
   # csp.domains    -> dict {mk: [(room_id, slot_id), ...]} (sudah unary-pruned)
   # csp.neighbors  -> adjacency list constraint graph
   # csp.is_consistent_pair(var_a, val_a, var_b, val_b) -> cek binary hard constraints
   # csp.count_hard_conflicts(assignment) -> validator 0 konflik
   # csp.evaluate_soft_preferences(assignment) -> evaluasi preferensi dosen & pemerataan hari
   ```
