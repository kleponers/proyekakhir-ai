"""
Generator Dataset Sintetis — Proyek Akhir KOM1327 (Topik 2: Penjadwalan Otomatis CSP)
Peran: Anggota B (Pengumpulan/Persiapan Data dan Representasi Input)

Menghasilkan 4 skenario dataset (mudah, padat, konflik_tinggi, tanpa_solusi)
dalam format JSON dan CSV dengan random seed tetap agar 100% reproducible.

Selaras dengan:
- Panduan Topik 2: 5-8 mata kuliah, 3 ruang, 4-6 slot waktu, kapasitas ruang,
  dan konflik peserta.
- Formulasi Anggota A: dosen pengampu, ketersediaan dosen/ruang, hari & slot
  waktu, serta preferensi waktu (soft constraints).
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from typing import Any

RANDOM_SEED = 42
OUTPUT_DIR = Path(__file__).parent / "data"


ALL_TIME_SLOTS = [
    {"id": "S1", "hari": "Senin", "jam": "08:00-10:00"},
    {"id": "S2", "hari": "Senin", "jam": "10:00-12:00"},
    {"id": "S3", "hari": "Selasa", "jam": "08:00-10:00"},
    {"id": "S4", "hari": "Selasa", "jam": "10:00-12:00"},
    {"id": "S5", "hari": "Rabu", "jam": "08:00-10:00"},
    {"id": "S6", "hari": "Rabu", "jam": "10:00-12:00"},
]


def _pick_preferred(rng: random.Random, available: list[str], k: int = 2) -> list[str]:
    k = min(k, len(available))
    return sorted(rng.sample(available, k))


def build_scenario_mudah(rng: random.Random) -> dict[str, Any]:
    """Skenario 1 (Mudah): 5 mata kuliah, 3 ruang, 6 slot waktu, konflik longgar."""
    slots = ALL_TIME_SLOTS[:6]
    slot_ids = [s["id"] for s in slots]

    rooms = [
        {"id": "R1", "nama": "Ruang Kuliah A", "kapasitas": 60, "available_slots": slot_ids},
        {"id": "R2", "nama": "Ruang Kuliah B", "kapasitas": 45, "available_slots": slot_ids},
        {"id": "R3", "nama": "Ruang Kuliah C", "kapasitas": 30, "available_slots": slot_ids},
    ]

    lecturers = [
        {"id": "D1", "nama": "Dr. Andi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D2", "nama": "Dr. Budi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D3", "nama": "Dr. Citra", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D4", "nama": "Dr. Dewi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
    ]

    courses = [
        {"id": "MK1", "nama": "Kecerdasan Buatan", "dosen_id": "D1", "jumlah_peserta": 50},
        {"id": "MK2", "nama": "Struktur Data", "dosen_id": "D2", "jumlah_peserta": 40},
        {"id": "MK3", "nama": "Basis Data", "dosen_id": "D3", "jumlah_peserta": 35},
        {"id": "MK4", "nama": "Jaringan Komputer", "dosen_id": "D4", "jumlah_peserta": 28},
        {"id": "MK5", "nama": "Etika Profesi", "dosen_id": "D1", "jumlah_peserta": 25},
    ]

    # Konflik peserta sedikit (hanya 2 pasangan)
    student_conflicts = [
        ["MK1", "MK2"],
        ["MK3", "MK4"],
    ]

    return {
        "scenario": "mudah",
        "deskripsi": "Skenario mudah: 5 mata kuliah, 3 ruang, 6 slot waktu, kapasitas longgar, dan konflik peserta minimal.",
        "expected_solvable": True,
        "random_seed": RANDOM_SEED,
        "rooms": rooms,
        "time_slots": slots,
        "lecturers": lecturers,
        "courses": courses,
        "student_conflicts": student_conflicts,
    }


def build_scenario_padat(rng: random.Random) -> dict[str, Any]:
    """Skenario 2 (Padat): 8 mata kuliah, 3 ruang, 4 slot waktu, ruang besar ketat."""
    slots = ALL_TIME_SLOTS[:4]
    slot_ids = [s["id"] for s in slots]

    rooms = [
        {"id": "R1", "nama": "Auditorium Mini", "kapasitas": 60, "available_slots": slot_ids},
        {"id": "R2", "nama": "Ruang Kuliah B", "kapasitas": 40, "available_slots": slot_ids},
        {"id": "R3", "nama": "Lab Komputer C", "kapasitas": 25, "available_slots": ["S1", "S2", "S3"]},  # S4 maintenance
    ]

    lecturers = [
        {"id": "D1", "nama": "Dr. Andi", "available_slots": ["S1", "S2", "S3", "S4"], "preferred_slots": _pick_preferred(rng, ["S1", "S2", "S3", "S4"], 2)},
        {"id": "D2", "nama": "Dr. Budi", "available_slots": ["S1", "S2", "S3"], "preferred_slots": _pick_preferred(rng, ["S1", "S2", "S3"], 2)},
        {"id": "D3", "nama": "Dr. Citra", "available_slots": ["S2", "S3", "S4"], "preferred_slots": _pick_preferred(rng, ["S2", "S3", "S4"], 2)},
        {"id": "D4", "nama": "Dr. Dewi", "available_slots": ["S1", "S3", "S4"], "preferred_slots": _pick_preferred(rng, ["S1", "S3", "S4"], 2)},
        {"id": "D5", "nama": "Dr. Eko", "available_slots": ["S1", "S2", "S4"], "preferred_slots": _pick_preferred(rng, ["S1", "S2", "S4"], 2)},
    ]

    # 3 kelas besar (>40) hanya muat di R1, 3 kelas sedang (26-40) muat di R1/R2, 2 kelas kecil muat di semua ruang
    courses = [
        {"id": "MK1", "nama": "Kecerdasan Buatan", "dosen_id": "D1", "jumlah_peserta": 58},
        {"id": "MK2", "nama": "Algoritma & Pemrograman", "dosen_id": "D2", "jumlah_peserta": 55},
        {"id": "MK3", "nama": "Basis Data", "dosen_id": "D3", "jumlah_peserta": 48},
        {"id": "MK4", "nama": "Sistem Operasi", "dosen_id": "D4", "jumlah_peserta": 38},
        {"id": "MK5", "nama": "Rekayasa Perangkat Lunak", "dosen_id": "D5", "jumlah_peserta": 35},
        {"id": "MK6", "nama": "Jaringan Komputer", "dosen_id": "D1", "jumlah_peserta": 30},
        {"id": "MK7", "nama": "Grafika Komputer", "dosen_id": "D2", "jumlah_peserta": 22},
        {"id": "MK8", "nama": "Keamanan Siber", "dosen_id": "D3", "jumlah_peserta": 20},
    ]

    student_conflicts = [
        ["MK1", "MK4"],
        ["MK1", "MK5"],
        ["MK2", "MK4"],
        ["MK3", "MK6"],
        ["MK4", "MK7"],
        ["MK5", "MK8"],
        ["MK6", "MK7"],
    ]

    return {
        "scenario": "padat",
        "deskripsi": "Skenario padat: 8 mata kuliah pada 3 ruang (1 ruang tidak tersedia di S4) dan 4 slot waktu dengan kapasitas ketat.",
        "expected_solvable": True,
        "random_seed": RANDOM_SEED,
        "rooms": rooms,
        "time_slots": slots,
        "lecturers": lecturers,
        "courses": courses,
        "student_conflicts": student_conflicts,
    }


def build_scenario_konflik_tinggi(rng: random.Random) -> dict[str, Any]:
    """Skenario 3 (Konflik Tinggi): 8 mata kuliah, 3 ruang, 5 slot waktu, graf konflik sangat rapat tapi solvable."""
    slots = ALL_TIME_SLOTS[:5]
    slot_ids = [s["id"] for s in slots]

    rooms = [
        {"id": "R1", "nama": "Auditorium Mini", "kapasitas": 60, "available_slots": slot_ids},
        {"id": "R2", "nama": "Ruang Kuliah B", "kapasitas": 45, "available_slots": ["S1", "S2", "S3", "S4"]},
        {"id": "R3", "nama": "Ruang Seminar C", "kapasitas": 30, "available_slots": ["S2", "S3", "S4", "S5"]},
    ]

    lecturers = [
        {"id": "D1", "nama": "Dr. Andi", "available_slots": ["S1", "S2", "S3", "S4"], "preferred_slots": _pick_preferred(rng, ["S1", "S2", "S3", "S4"], 2)},
        {"id": "D2", "nama": "Dr. Budi", "available_slots": ["S2", "S3", "S4", "S5"], "preferred_slots": _pick_preferred(rng, ["S2", "S3", "S4", "S5"], 2)},
        {"id": "D3", "nama": "Dr. Citra", "available_slots": ["S1", "S3", "S4", "S5"], "preferred_slots": _pick_preferred(rng, ["S1", "S3", "S4", "S5"], 2)},
        {"id": "D4", "nama": "Dr. Dewi", "available_slots": ["S1", "S2", "S4", "S5"], "preferred_slots": _pick_preferred(rng, ["S1", "S2", "S4", "S5"], 2)},
    ]

    # Sengaja urutkan variabel bebas dulu lalu variabel terkekang di akhir
    # agar perbedaan Plain Backtracking vs MRV terlihat jelas!
    courses = [
        {"id": "MK1", "nama": "Pengantar Sains Data", "dosen_id": "D1", "jumlah_peserta": 28},
        {"id": "MK2", "nama": "Interaksi Manusia Komputer", "dosen_id": "D2", "jumlah_peserta": 25},
        {"id": "MK3", "nama": "Sistem Informasi", "dosen_id": "D3", "jumlah_peserta": 40},
        {"id": "MK4", "nama": "Jaringan Komputer", "dosen_id": "D4", "jumlah_peserta": 42},
        {"id": "MK5", "nama": "Pembelajaran Mesin", "dosen_id": "D1", "jumlah_peserta": 52},
        {"id": "MK6", "nama": "Kecerdasan Buatan", "dosen_id": "D2", "jumlah_peserta": 55},
        {"id": "MK7", "nama": "Struktur Data Lanjut", "dosen_id": "D3", "jumlah_peserta": 56},
        {"id": "MK8", "nama": "Analisis Algoritma", "dosen_id": "D4", "jumlah_peserta": 58},
    ]

    # Graf konflik padat: clique 4 pada {MK5, MK6, MK7, MK8} (semua butuh R1!)
    # plus banyak konflik silang dengan MK1..MK4
    student_conflicts = [
        ["MK5", "MK6"], ["MK5", "MK7"], ["MK5", "MK8"],
        ["MK6", "MK7"], ["MK6", "MK8"], ["MK7", "MK8"],
        ["MK1", "MK2"], ["MK1", "MK3"], ["MK1", "MK5"], ["MK1", "MK6"],
        ["MK2", "MK4"], ["MK2", "MK6"], ["MK2", "MK7"],
        ["MK3", "MK4"], ["MK3", "MK5"], ["MK3", "MK7"], ["MK3", "MK8"],
        ["MK4", "MK5"], ["MK4", "MK8"],
    ]

    return {
        "scenario": "konflik_tinggi",
        "deskripsi": "Skenario konflik tinggi: 8 mata kuliah, 3 ruang, 5 slot waktu, 19 konflik peserta dan 4 mata kuliah besar yang hanya muat di R1 (masih solvable).",
        "expected_solvable": True,
        "random_seed": RANDOM_SEED,
        "rooms": rooms,
        "time_slots": slots,
        "lecturers": lecturers,
        "courses": courses,
        "student_conflicts": student_conflicts,
    }


def build_scenario_tanpa_solusi(rng: random.Random) -> dict[str, Any]:
    """Skenario 4 (Tanpa Solusi / Unsatisfiable): 6 mata kuliah, 3 ruang, 4 slot waktu, clique 5 konflik peserta."""
    slots = ALL_TIME_SLOTS[:4]
    slot_ids = [s["id"] for s in slots]

    rooms = [
        {"id": "R1", "nama": "Auditorium Mini", "kapasitas": 60, "available_slots": slot_ids},
        {"id": "R2", "nama": "Ruang Kuliah B", "kapasitas": 45, "available_slots": slot_ids},
        {"id": "R3", "nama": "Ruang Kuliah C", "kapasitas": 30, "available_slots": slot_ids},
    ]

    lecturers = [
        {"id": "D1", "nama": "Dr. Andi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D2", "nama": "Dr. Budi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D3", "nama": "Dr. Citra", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
        {"id": "D4", "nama": "Dr. Dewi", "available_slots": slot_ids, "preferred_slots": _pick_preferred(rng, slot_ids, 2)},
    ]

    courses = [
        {"id": "MK1", "nama": "Etika Profesi", "dosen_id": "D4", "jumlah_peserta": 25},
        {"id": "MK2", "nama": "Jaringan Komputer", "dosen_id": "D1", "jumlah_peserta": 28},
        {"id": "MK3", "nama": "Sistem Operasi", "dosen_id": "D2", "jumlah_peserta": 35},
        {"id": "MK4", "nama": "Basis Data", "dosen_id": "D3", "jumlah_peserta": 38},
        {"id": "MK5", "nama": "Struktur Data", "dosen_id": "D2", "jumlah_peserta": 42},
        {"id": "MK6", "nama": "Kecerdasan Buatan", "dosen_id": "D1", "jumlah_peserta": 50},
    ]

    # Clique K5 pada {MK2, MK3, MK4, MK5, MK6}: 5 matkul saling konflik peserta
    # sehingga butuh minimal 5 slot waktu berbeda, padahal hanya tersedia 4 slot (Pigeonhole Principle).
    clique_5 = ["MK2", "MK3", "MK4", "MK5", "MK6"]
    student_conflicts = [
        [clique_5[i], clique_5[j]]
        for i in range(len(clique_5))
        for j in range(i + 1, len(clique_5))
    ]
    student_conflicts.append(["MK1", "MK2"])

    return {
        "scenario": "tanpa_solusi",
        "deskripsi": "Skenario tanpa solusi (unsatisfiable): 6 mata kuliah dan 4 slot waktu, tetapi 5 mata kuliah (MK2-MK6) saling berkonflik peserta (clique K5) sehingga mustahil dijadwalkan dalam 4 slot.",
        "expected_solvable": False,
        "random_seed": RANDOM_SEED,
        "rooms": rooms,
        "time_slots": slots,
        "lecturers": lecturers,
        "courses": courses,
        "student_conflicts": student_conflicts,
    }


def export_csv_bundle(scenario_data: dict[str, Any], csv_dir: Path) -> None:
    """Simpan juga representasi CSV (courses, rooms, conflicts) per skenario."""
    csv_dir.mkdir(parents=True, exist_ok=True)
    name = scenario_data["scenario"]

    # 1. Courses CSV
    with (csv_dir / f"{name}_courses.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "nama", "dosen_id", "jumlah_peserta"])
        writer.writeheader()
        writer.writerows(scenario_data["courses"])

    # 2. Rooms CSV
    with (csv_dir / f"{name}_rooms.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "nama", "kapasitas", "available_slots"])
        writer.writeheader()
        for r in scenario_data["rooms"]:
            writer.writerow({
                "id": r["id"],
                "nama": r["nama"],
                "kapasitas": r["kapasitas"],
                "available_slots": ";".join(r["available_slots"]),
            })

    # 3. Conflicts CSV
    with (csv_dir / f"{name}_conflicts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["course_a", "course_b"])
        writer.writerows(scenario_data["student_conflicts"])


def main() -> None:
    rng = random.Random(RANDOM_SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_dir = OUTPUT_DIR / "csv"

    builders = [
        build_scenario_mudah,
        build_scenario_padat,
        build_scenario_konflik_tinggi,
        build_scenario_tanpa_solusi,
    ]

    manifest = []
    for builder in builders:
        data = builder(rng)
        json_path = OUTPUT_DIR / f"scenario_{data['scenario']}.json"
        with json_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        export_csv_bundle(data, csv_dir)

        manifest.append({
            "scenario": data["scenario"],
            "file": json_path.name,
            "n_courses": len(data["courses"]),
            "n_rooms": len(data["rooms"]),
            "n_slots": len(data["time_slots"]),
            "n_student_conflicts": len(data["student_conflicts"]),
            "expected_solvable": data["expected_solvable"],
            "random_seed": data["random_seed"],
        })

    with (OUTPUT_DIR / "manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"Berhasil menghasilkan {len(manifest)} skenario di {OUTPUT_DIR} (seed={RANDOM_SEED}):")
    for item in manifest:
        print(
            f"  - {item['scenario']:15s} | MK={item['n_courses']} | Ruang={item['n_rooms']} "
            f"| Slot={item['n_slots']} | Konflik={item['n_student_conflicts']:2d} "
            f"| Solvable={item['expected_solvable']}"
        )


if __name__ == "__main__":
    main()
