"""
Loader & Representasi Input CSP — Proyek Akhir KOM1327 (Topik 2)
Peran: Anggota B (Pengumpulan/Persiapan Data dan Representasi Input)

Mengubah berkas JSON skenario menjadi representasi formal CSP (X, D, C) yang
siap langsung digunakan oleh solver Backtracking / MRV / Forward Checking
(Anggota C) maupun evaluasi/visualisasi (Anggota D).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Value = tuple[str, str]  # (room_id, slot_id)


@dataclass
class CSPInput:
    """Representasi formal CSP (X, D, C) untuk penjadwalan perkuliahan."""

    scenario: str
    deskripsi: str
    expected_solvable: bool
    random_seed: int

    # Metadata entitas
    rooms: dict[str, dict[str, Any]]
    time_slots: dict[str, dict[str, Any]]
    lecturers: dict[str, dict[str, Any]]
    courses: dict[str, dict[str, Any]]

    # Komponen formal CSP: (X, D, C)
    variables: list[str]
    domains: dict[str, list[Value]]
    neighbors: dict[str, set[str]]

    # Rincian pasangan konflik (untuk analisis & constraint check)
    student_conflicts: set[tuple[str, str]]
    lecturer_conflicts: set[tuple[str, str]]

    def is_consistent_pair(self, var_a: str, val_a: Value, var_b: str, val_b: Value) -> bool:
        """
        Cek binary hard constraints antara dua mata kuliah var_a dan var_b:
        1. Bentrok ruang-waktu: tidak boleh menempati (ruang, slot) yang sama.
        2. Konflik peserta: jika beririsan mahasiswa, tidak boleh di slot yang sama.
        3. Konflik dosen: jika dosen pengampu sama, tidak boleh di slot yang sama.
        """
        if var_a == var_b:
            return True

        room_a, slot_a = val_a
        room_b, slot_b = val_b

        # Hard constraint 1: bentrok ruang pada slot yang sama
        if room_a == room_b and slot_a == slot_b:
            return False

        # Hard constraint 2 & 3: konflik peserta atau dosen pada slot yang sama
        pair = (var_a, var_b) if var_a < var_b else (var_b, var_a)
        if slot_a == slot_b and (pair in self.student_conflicts or pair in self.lecturer_conflicts):
            return False

        return True

    def count_hard_conflicts(self, assignment: dict[str, Value]) -> dict[str, int]:
        """
        Validator independen untuk memeriksa seluruh hard constraints (unary & binary).
        Target untuk solusi valid: total == 0.
        """
        counts = {
            "kapasitas_ruang": 0,
            "ketersediaan_ruang": 0,
            "ketersediaan_dosen": 0,
            "bentrok_ruang_waktu": 0,
            "konflik_peserta": 0,
            "konflik_dosen": 0,
        }

        # Cek unary constraints
        for mk, (room_id, slot_id) in assignment.items():
            course = self.courses[mk]
            room = self.rooms[room_id]
            lecturer = self.lecturers[course["dosen_id"]]

            if course["jumlah_peserta"] > room["kapasitas"]:
                counts["kapasitas_ruang"] += 1
            if slot_id not in room["available_slots"]:
                counts["ketersediaan_ruang"] += 1
            if slot_id not in lecturer["available_slots"]:
                counts["ketersediaan_dosen"] += 1

        # Cek binary constraints (setiap pasangan unik)
        assigned_vars = list(assignment.keys())
        for i in range(len(assigned_vars)):
            for j in range(i + 1, len(assigned_vars)):
                v1, v2 = assigned_vars[i], assigned_vars[j]
                r1, s1 = assignment[v1]
                r2, s2 = assignment[v2]
                pair = (v1, v2) if v1 < v2 else (v2, v1)

                if r1 == r2 and s1 == s2:
                    counts["bentrok_ruang_waktu"] += 1
                if s1 == s2 and pair in self.student_conflicts:
                    counts["konflik_peserta"] += 1
                if s1 == s2 and pair in self.lecturer_conflicts:
                    counts["konflik_dosen"] += 1

        counts["total"] = sum(counts.values())
        return counts

    def evaluate_soft_preferences(self, assignment: dict[str, Value]) -> dict[str, Any]:
        """
        Menilai soft constraints (preferensi) tanpa memengaruhi validitas hard constraints:
        - Jumlah mata kuliah yang ditempatkan pada slot preferensi dosen.
        - Pemerataan distribusi mata kuliah antar hari.
        """
        matched_pref = 0
        day_distribution: dict[str, int] = {}

        for mk, (_, slot_id) in assignment.items():
            lecturer = self.lecturers[self.courses[mk]["dosen_id"]]
            if slot_id in lecturer.get("preferred_slots", []):
                matched_pref += 1
            hari = self.time_slots[slot_id]["hari"]
            day_distribution[hari] = day_distribution.get(hari, 0) + 1

        total = len(assignment)
        return {
            "preferensi_dosen_terpenuhi": matched_pref,
            "total_matkul": total,
            "persentase_preferensi": round((matched_pref / total * 100.0), 2) if total else 0.0,
            "distribusi_hari": day_distribution,
        }

    def summary_text(self) -> str:
        """Ringkasan representasi input CSP untuk dokumentasi/notebook."""
        lines = [
            f"=== Skenario: {self.scenario} (seed={self.random_seed}) ===",
            f"Deskripsi : {self.deskripsi}",
            f"Entitas   : {len(self.courses)} matkul | {len(self.rooms)} ruang | {len(self.time_slots)} slot | {len(self.lecturers)} dosen",
            f"Konflik   : {len(self.student_conflicts)} konflik peserta | {len(self.lecturer_conflicts)} konflik dosen",
            "Ukuran Domain Setelah Unary Pruning (kapasitas ruang, ketersediaan ruang & dosen):",
        ]
        for mk in self.variables:
            c = self.courses[mk]
            deg_peserta = sum(1 for a, b in self.student_conflicts if mk in (a, b))
            lines.append(
                f"  - {mk} ({c['nama']}, {c['jumlah_peserta']} mhs, {c['dosen_id']}): "
                f"|D| = {len(self.domains[mk]):2d} | konflik peserta = {deg_peserta}"
            )
        return "\n".join(lines)


def validate_raw_scenario(data: dict[str, Any]) -> None:
    """Memastikan berkas skenario valid dan mematuhi batasan Panduan Topik 2."""
    required_keys = {"scenario", "rooms", "time_slots", "lecturers", "courses", "student_conflicts"}
    missing = required_keys - set(data.keys())
    if missing:
        raise ValueError(f"Field wajib tidak ditemukan pada skenario: {sorted(missing)}")

    n_courses = len(data["courses"])
    n_rooms = len(data["rooms"])
    n_slots = len(data["time_slots"])

    if not (5 <= n_courses <= 8):
        raise ValueError(f"Jumlah mata kuliah harus 5-8 (ditemukan {n_courses}).")
    if n_rooms != 3:
        raise ValueError(f"Jumlah ruang harus 3 (ditemukan {n_rooms}).")
    if not (4 <= n_slots <= 6):
        raise ValueError(f"Jumlah slot waktu harus 4-6 (ditemukan {n_slots}).")

    slot_ids = {s["id"] for s in data["time_slots"]}
    lecturer_ids = {l["id"] for l in data["lecturers"]}
    course_ids = {c["id"] for c in data["courses"]}

    for r in data["rooms"]:
        if not set(r["available_slots"]).issubset(slot_ids):
            raise ValueError(f"Ruang {r['id']} merujuk slot tidak dikenal.")
    for l in data["lecturers"]:
        if not set(l["available_slots"]).issubset(slot_ids):
            raise ValueError(f"Dosen {l['id']} merujuk slot tidak dikenal.")
    for c in data["courses"]:
        if c["dosen_id"] not in lecturer_ids:
            raise ValueError(f"Mata kuliah {c['id']} merujuk dosen tidak dikenal: {c['dosen_id']}.")
    for a, b in data["student_conflicts"]:
        if a not in course_ids or b not in course_ids or a == b:
            raise ValueError(f"Pasangan konflik peserta tidak valid: ({a}, {b}).")


def load_scenario(path: str | Path) -> CSPInput:
    """Membaca file JSON skenario dan membangun objek CSPInput."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    validate_raw_scenario(data)

    rooms = {r["id"]: r for r in data["rooms"]}
    time_slots = {s["id"]: s for s in data["time_slots"]}
    lecturers = {l["id"]: l for l in data["lecturers"]}
    courses = {c["id"]: c for c in data["courses"]}

    variables = [c["id"] for c in data["courses"]]

    # Bangun domain D_i = {(room_id, slot_id)} yang memenuhi seluruh unary constraints:
    # 1. jumlah_peserta <= kapasitas ruang
    # 2. slot_id tersedia di ruang
    # 3. slot_id tersedia untuk dosen pengampu
    domains: dict[str, list[Value]] = {}
    for mk in variables:
        course = courses[mk]
        lecturer = lecturers[course["dosen_id"]]
        valid_values: list[Value] = []
        for s_id in time_slots:
            if s_id not in lecturer["available_slots"]:
                continue
            for r_id, room in rooms.items():
                if course["jumlah_peserta"] <= room["kapasitas"] and s_id in room["available_slots"]:
                    valid_values.append((r_id, s_id))
        domains[mk] = valid_values

    # Pasangan konflik peserta (kanonikal: a < b)
    student_conflicts: set[tuple[str, str]] = {
        (a, b) if a < b else (b, a) for a, b in data["student_conflicts"]
    }

    # Pasangan konflik dosen otomatis dari dosen_id yang sama
    lecturer_conflicts: set[tuple[str, str]] = set()
    for i in range(len(variables)):
        for j in range(i + 1, len(variables)):
            v1, v2 = variables[i], variables[j]
            if courses[v1]["dosen_id"] == courses[v2]["dosen_id"]:
                pair = (v1, v2) if v1 < v2 else (v2, v1)
                lecturer_conflicts.add(pair)

    # Semua variabel berbeda terhubung di constraint graph karena bentrok ruang-waktu
    neighbors: dict[str, set[str]] = {
        v: {other for other in variables if other != v} for v in variables
    }

    return CSPInput(
        scenario=data["scenario"],
        deskripsi=data.get("deskripsi", ""),
        expected_solvable=bool(data.get("expected_solvable", True)),
        random_seed=int(data.get("random_seed", 0)),
        rooms=rooms,
        time_slots=time_slots,
        lecturers=lecturers,
        courses=courses,
        variables=variables,
        domains=domains,
        neighbors=neighbors,
        student_conflicts=student_conflicts,
        lecturer_conflicts=lecturer_conflicts,
    )


def load_all_scenarios(data_dir: str | Path | None = None) -> dict[str, CSPInput]:
    """Memuat seluruh 4 skenario standar dari folder data/."""
    base = Path(data_dir) if data_dir is not None else Path(__file__).parent / "data"
    order = ["mudah", "padat", "konflik_tinggi", "tanpa_solusi"]
    return {name: load_scenario(base / f"scenario_{name}.json") for name in order}


if __name__ == "__main__":
    scenarios = load_all_scenarios()
    for csp in scenarios.values():
        print(csp.summary_text())
        print()
