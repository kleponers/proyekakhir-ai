# Proyek Akhir KOM1327 - Penjadwalan Otomatis Menggunakan CSP

**Mata Kuliah:** Kecerdasan Buatan (KOM1327) - Ilmu Komputer, IPB University (2026/2027)  
**Topik 2:** Penjadwalan Otomatis Menggunakan *Constraint Satisfaction Problem* (CSP)

## Struktur Repositori

```text
proyek_akhir_csp/
├── generate_data.py        # Pembangkit dataset sintetis 4 skenario (random_seed = 42)
├── csp_input.py            # Loader, validator, & representasi formal CSP (X, D, C)
├── data/
│   ├── manifest.json
│   ├── scenario_mudah.json
│   ├── scenario_padat.json
│   ├── scenario_konflik_tinggi.json
│   ├── scenario_tanpa_solusi.json
│   └── csv/                # Ekspor CSV (courses, rooms, conflicts) per skenario
└── README.md
```

## Ringkasan 4 Skenario Dataset (`RANDOM_SEED = 42`)

| Skenario | Mata Kuliah | Ruang | Slot Waktu | Konflik Peserta | Status |
|---|---:|---:|---:|---:|---|
| `mudah` | 5 | 3 | 6 | 2 | Solvable |
| `padat` | 8 | 3 | 4 | 7 | Solvable |
| `konflik_tinggi` | 8 | 3 | 5 | 19 | Solvable |
| `tanpa_solusi` | 6 | 3 | 4 | 11 *(clique K5)* | Unsatisfiable |

## Cara Menjalankan

1. **Generate ulang dataset (opsional, file sudah tersedia di `data/`):**
   ```bash
   python generate_data.py
   ```
2. **Cek ringkasan representasi input CSP:**
   ```bash
   python csp_input.py
   ```
3. **Contoh pemakaian oleh Solver (Anggota C - di Python / Jupyter / Google Colab):**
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
