# API Kalender Pendidikan Aceh

API JSON statis (di-host di GitHub Pages) untuk Kalender Pendidikan Sekolah/Madrasah Provinsi Aceh. Dibuat agar web/aplikasi presensi guru, tendik, dan siswa bisa mengetahui hari masuk, libur, dan jadwal asesmen tanpa memasukkan tanggal secara manual.

Sumber: Keputusan Bersama Kepala Dinas Pendidikan Aceh dan Kakanwil Kemenag Provinsi Aceh Nomor 100.3/800/2026 dan 210 Tahun 2026, ditetapkan 22 Juni 2026 (Tahun Pelajaran 2026/2027).

> Data ini bukan dokumen resmi. Rujukan utama tetap SK asli. Lihat bagian "Catatan data".

## Cara menerbitkan

1. Buat repositori baru di GitHub, lalu unggah seluruh isi folder ini ke branch `main`.
2. Buka **Settings > Pages**, pada **Source** pilih **GitHub Actions**.
3. Buka tab **Actions** dan tunggu workflow "Bangun dan terbitkan API" selesai (sekitar 1 menit).
4. API aktif di `https://USERNAME.github.io/REPO/`. Alamat dasar endpoint: `https://USERNAME.github.io/REPO/api/v1/`.

GitHub Pages mengirim header CORS terbuka, sehingga bisa dipanggil langsung dari browser di domain mana pun.

## Endpoint

Semua relatif terhadap `.../api/v1/`.

| Path | Isi |
|---|---|
| `index.json` | Daftar tahun ajaran dan penunjuk `terbaru` |
| `2026-2027/kalender.json` | Semua data, catatan sumber, ringkasan |
| `2026-2027/semester.json` | Awal dan akhir tahun pelajaran dan semester |
| `2026-2027/libur.json` | Libur umum, cuti bersama, libur semester, libur Ramadan |
| `2026-2027/acara.json` | MPLS, asesmen, TKA, rapor, SPMB, hari peringatan |
| `2026-2027/hari.json` | Status setiap tanggal (13 Jul 2026 - 11 Jul 2027) |
| `2026-2027/bulan/2026-07.json` | Status tiap tanggal dalam satu bulan |
| `2026-2027/tanggal/2026-07-13.json` | Status satu tanggal (404 jika di luar cakupan) |

Contoh respons `tanggal/2027-03-10.json`:

```json
{"tanggal":"2027-03-10","hari":"Rabu","semester":2,"status":"libur_umum",
 "masuk_6_hari":false,"masuk_5_hari":false,
 "libur":[{"nama":"Hari Raya Idul Fitri 1 Syawal 1448 H","jenis":"libur_umum","perkiraan":true}],"acara":[]}
```

`status`: `hari_masuk`, `libur_minggu`, `libur_umum`, `cuti_bersama`, `libur_semester`, `libur_ramadan`.

`masuk_6_hari` (Senin-Sabtu, sesuai SK) dan `masuk_5_hari` (Senin-Jumat) disediakan dua-duanya karena sebagian sekolah memakai 5 hari. Pilih sesuai kebijakan sekolah Anda.

## Contoh pemakaian

### JavaScript (browser atau Node 18+)

```html
<script src="https://USERNAME.github.io/REPO/kalender-aceh.js"></script>
<script>
  const kal = new KalenderAceh({
    baseUrl: "https://USERNAME.github.io/REPO/api/v1/",
    hariSekolah: 6, // atau 5
  });
  kal.muat().then(() => {
    if (kal.apakahHariMasuk(new Date())) { /* tampilkan tombol presensi */ }
    console.log(kal.daftarLibur("2027-01-01", "2027-03-31"));
    console.log(kal.hitungHariMasuk("2026-07-13", "2026-12-19"));
  });
</script>
```

Tanggal "hari ini" dihitung memakai zona WIB, bukan UTC.

### PHP

```php
$base = "https://USERNAME.github.io/REPO/api/v1/2026-2027";
$tgl  = (new DateTime("now", new DateTimeZone("Asia/Jakarta")))->format("Y-m-d");
$json = @file_get_contents("$base/tanggal/$tgl.json");
$h    = $json ? json_decode($json, true) : null;
if ($h && $h["masuk_6_hari"]) { /* hari masuk */ }
```

### Python

```python
import requests
base = "https://USERNAME.github.io/REPO/api/v1/2026-2027"
r = requests.get(f"{base}/tanggal/2026-08-17.json", timeout=10)
h = r.json() if r.ok else None
print(h["status"], [l["nama"] for l in h["libur"]])
```

### Saran untuk aplikasi presensi

- Unduh `hari.json` sekali, simpan di basis data atau cache aplikasi, dan perbarui paling sering sekali sehari. GitHub Pages menyimpan cache sekitar 10 menit.
- Jangan memanggil API pada setiap presensi; cukup baca dari cache lokal.
- Libur khusus sekolah atau kabupaten/kota (misalnya libur daerah) tidak ada di SK ini. Simpan di aplikasi Anda sendiri dan gabungkan dengan hasil API.

## Memperbarui atau menambah tahun ajaran

1. Edit `data/kalender-2026-2027.json`, atau salin menjadi `data/kalender-2027-2028.json` dan ubah isinya.
2. `git push` ke `main`. Workflow membangun ulang semua endpoint secara otomatis.
3. Untuk mencoba lokal: `python scripts/build.py`, hasilnya di folder `dist/`.

Tanggal Ramadan dan Idul Fitri berstatus `perkiraan: true`. Jika pemerintah menetapkan tanggal berbeda, ubah di file data lalu push.

## Catatan data

SK dan lampirannya memiliki beberapa perbedaan. API mengutamakan isi Pasal kecuali dinyatakan lain di kolom `catatan` tiap entri:

- Maulid Nabi: Pasal 14 = 25 Agustus 2026 (dipakai sebagai libur umum); lampiran = 5 September 2026 (dicatat sebagai peringatan).
- Imlek: Pasal 14 = 16 Februari 2027; lampiran = 6 Februari 2027 (dipakai).
- Isra' Mi'raj: Pasal 14 = 3 Januari 2027; lampiran = 5 Januari 2027 (dipakai; tidak berdampak pada hari belajar).
- Libur semester ganjil: Pasal 12 sampai 5 Januari 2027 (dipakai); lampiran sampai 4 Januari 2027.
- Asesmen sumatif genap: Pasal 5 sampai 12 Juni 2027 (dipakai); lampiran sampai 13 Juni 2027.
- UKK SMK: Pasal 7 sampai 5 Februari 2027 (dipakai); lampiran sampai 13 Februari 2027.
- Angka Hari Belajar Efektif pada SK (132 + 109) berbeda dengan jumlah `hari_masuk` hitungan API (136 + 115 untuk pola 6 hari), karena lampiran tidak menghitung pekan 14-19 Desember dan 14-19 Juni, dan tidak mengurangi 17 dan 25 Agustus.

Daftar lengkap ada di `data/kalender-2026-2027.json` pada `catatan_sumber`.
