#!/usr/bin/env python3
"""Bangun API statis (JSON) dari data/kalender-*.json ke folder dist/.

Jalankan:  python scripts/build.py
Hasil:     docs/api/v1/...  dan  docs/index.html + docs/kalender-aceh.js
"""
import json
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE = ROOT / "site"
DIST = ROOT / "docs"
API = DIST / "api" / "v1"

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
# Jika satu tanggal punya beberapa jenis libur, status utama mengikuti urutan ini.
PRIORITAS = ["libur_umum", "cuti_bersama", "libur_semester", "libur_ramadan"]


def tgl(s):
    return date.fromisoformat(s)


def rentang(mulai, selesai=None):
    cur, end = tgl(mulai), tgl(selesai or mulai)
    while cur <= end:
        yield cur
        cur += timedelta(days=1)


def tulis(path, obj, indent=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
        f.write("\n")


def validasi(data):
    galat = []
    ids = set()
    tp = data["tahun_pelajaran"]
    pd_ = data["periode_data"]
    if not (tgl(pd_["mulai"]) <= tgl(tp["mulai"]) <= tgl(tp["selesai"]) <= tgl(pd_["selesai"])):
        galat.append("periode_data harus mencakup tahun_pelajaran")
    for kelompok in ("libur", "acara"):
        for e in data[kelompok]:
            if e["id"] in ids:
                galat.append(f"id ganda: {e['id']}")
            ids.add(e["id"])
            try:
                a, b = tgl(e["mulai"]), tgl(e.get("selesai") or e["mulai"])
            except ValueError:
                galat.append(f"tanggal tidak valid: {e['id']}")
                continue
            if a > b:
                galat.append(f"mulai > selesai: {e['id']}")
            if not (tgl(pd_["mulai"]) <= a and b <= tgl(pd_["selesai"])):
                galat.append(f"di luar periode_data: {e['id']}")
    if galat:
        sys.exit("Validasi gagal:\n - " + "\n - ".join(galat))


def bangun_hari(data):
    pd_ = data["periode_data"]
    tp = data["tahun_pelajaran"]
    peta_libur, peta_acara = {}, {}
    for l in data["libur"]:
        for t in rentang(l["mulai"], l.get("selesai")):
            peta_libur.setdefault(t, []).append(l)
    for a in data["acara"]:
        for t in rentang(a["mulai"], a.get("selesai")):
            peta_acara.setdefault(t, []).append(a)

    hasil = []
    for t in rentang(pd_["mulai"], pd_["selesai"]):
        libur = peta_libur.get(t, [])
        status = next((j for j in PRIORITAS if any(l["jenis"] == j for l in libur)), None)
        if status is None:
            if t.weekday() == 6:
                status = "libur_minggu"
            elif not (tgl(tp["mulai"]) <= t <= tgl(tp["selesai"])):
                status = "di_luar_tahun_pelajaran"
            else:
                status = "hari_masuk"
        masuk6 = status == "hari_masuk"
        masuk5 = masuk6 and t.weekday() != 5
        semester = next((s["kode"] for s in data["semester"] if tgl(s["mulai"]) <= t <= tgl(s["selesai"])), None)
        hasil.append({
            "tanggal": t.isoformat(),
            "hari": NAMA_HARI[t.weekday()],
            "semester": semester,
            "status": status,
            "masuk_6_hari": masuk6,
            "masuk_5_hari": masuk5,
            "libur": [{"nama": l["nama"], "jenis": l["jenis"], **({"perkiraan": True} if l.get("perkiraan") else {})} for l in libur],
            "acara": [
                {"nama": a["nama"], "jenis": a["jenis"], **({"jenjang": a["jenjang"]} if a.get("jenjang") else {}),
                 **({"perkiraan": True} if a.get("perkiraan") else {})}
                for a in peta_acara.get(t, [])
            ],
        })
    return hasil


def ringkasan(data, hari):
    out = {"semester": [], "per_bulan": {}}
    for s in data["semester"]:
        rentang_s = [h for h in hari if h["semester"] == s["kode"]]
        out["semester"].append({
            "kode": s["kode"], "nama": s["nama"],
            "hari_masuk_6_hari": sum(h["masuk_6_hari"] for h in rentang_s),
            "hari_masuk_5_hari": sum(h["masuk_5_hari"] for h in rentang_s),
            "hari_efektif_sk": s["hari_efektif_sk"],
            "catatan": "hari_efektif_sk adalah angka HBE pada SK/lampiran. Angka hari_masuk dihitung API dari tanggal kalender (semua hari sekolah buka), jadi bisa berbeda.",
        })
    for h in hari:
        b = out["per_bulan"].setdefault(h["tanggal"][:7], {"hari_masuk_6_hari": 0, "hari_masuk_5_hari": 0})
        b["hari_masuk_6_hari"] += h["masuk_6_hari"]
        b["hari_masuk_5_hari"] += h["masuk_5_hari"]
    out["total_hari_masuk_6_hari"] = sum(s["hari_masuk_6_hari"] for s in out["semester"])
    out["total_hari_masuk_5_hari"] = sum(s["hari_masuk_5_hari"] for s in out["semester"])
    return out


def main():
    berkas = sorted(DATA.glob("kalender-*.json"))
    if not berkas:
        sys.exit("Tidak ada data/kalender-*.json")
    if DIST.exists():
        shutil.rmtree(DIST)
    API.mkdir(parents=True)

    daftar = []
    for b in berkas:
        data = json.loads(b.read_text(encoding="utf-8"))
        validasi(data)
        kid = data["id"]
        hari = bangun_hari(data)
        ring = ringkasan(data, hari)
        base = API / kid

        tulis(base / "kalender.json", {**data, "ringkasan": ring}, indent=2)
        tulis(base / "semester.json", {"tahun_ajaran": data["tahun_ajaran"], "tahun_pelajaran": data["tahun_pelajaran"], "semester": data["semester"]}, indent=2)
        tulis(base / "libur.json", {"tahun_ajaran": data["tahun_ajaran"], "libur": data["libur"]}, indent=2)
        tulis(base / "acara.json", {"tahun_ajaran": data["tahun_ajaran"], "acara": data["acara"]}, indent=2)
        tulis(base / "hari.json", {
            "tahun_ajaran": data["tahun_ajaran"], "hari_sekolah_default": data["hari_sekolah_default"],
            "jumlah": len(hari), "hari": hari})
        per_bulan = {}
        for h in hari:
            per_bulan.setdefault(h["tanggal"][:7], []).append(h)
            tulis(base / "tanggal" / f"{h['tanggal']}.json", h)
        for bulan, isi in per_bulan.items():
            tulis(base / "bulan" / f"{bulan}.json", {"bulan": bulan, "hari": isi})

        daftar.append({
            "id": kid, "label": data["tahun_ajaran"], "wilayah": data["wilayah"],
            "mulai": data["tahun_pelajaran"]["mulai"], "selesai": data["tahun_pelajaran"]["selesai"],
            "kalender": f"{kid}/kalender.json", "semester": f"{kid}/semester.json",
            "libur": f"{kid}/libur.json", "acara": f"{kid}/acara.json", "hari": f"{kid}/hari.json",
            "bulan": f"{kid}/bulan/{{YYYY-MM}}.json", "tanggal": f"{kid}/tanggal/{{YYYY-MM-DD}}.json",
        })
        print(f"{kid}: {len(hari)} hari | efektif 6 hari={ring['total_hari_masuk_6_hari']} | 5 hari={ring['total_hari_masuk_5_hari']}")
        for s in ring["semester"]:
            print(f"  {s['nama']}: 6 hari={s['hari_masuk_6_hari']} 5 hari={s['hari_masuk_5_hari']} (HBE SK: {s['hari_efektif_sk']})")

    tulis(API / "index.json", {
        "nama": "API Kalender Pendidikan Aceh",
        "versi": "v1",
        "dibuat": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "terbaru": daftar[-1]["id"],
        "tahun_ajaran": daftar,
        "catatan": "Path pada daftar ini relatif terhadap folder api/v1/. Data ini bukan dokumen resmi; rujukan utama tetap SK asli.",
    }, indent=2)

    for f in SITE.iterdir():
        shutil.copy2(f, DIST / f.name)
    (DIST / ".nojekyll").write_text("")
    print("Selesai ->", DIST)


if __name__ == "__main__":
    main()
