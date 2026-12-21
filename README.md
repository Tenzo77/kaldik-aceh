# API Kalender Pendidikan Aceh

API JSON terbuka untuk **Kalender Pendidikan Sekolah/Madrasah Provinsi Aceh**. Satu permintaan HTTP cukup untuk tahu apakah suatu tanggal hari masuk atau libur, kapan asesmen dan penyerahan rapor, serta apa saja kegiatan pada tanggal itu. Cocok untuk aplikasi presensi guru, tendik, dan siswa, juga untuk website sekolah, jadwal, atau pengingat.

- Gratis, tanpa kunci API dan tanpa pendaftaran
- Bisa dipanggil langsung dari browser di domain mana pun (CORS terbuka)
- Format JSON, berbahasa Indonesia
- Tahun pelajaran saat ini: **2026/2027** (13 Juli 2026 sampai 19 Juni 2027)

**Alamat dasar (base URL)**

```
https://tenzo77.github.io/kaldik-aceh/api/v1/
```

**Halaman demo dan pencoba tanggal:** https://tenzo77.github.io/kaldik-aceh/

> Data ini bukan dokumen resmi. Untuk keperluan administratif, rujuk SK asli. Lihat [Catatan data](#catatan-data).

## Daftar isi

- [Mulai cepat](#mulai-cepat)
- [Endpoint](#endpoint)
- [Contoh respons](#contoh-respons)
- [Referensi field](#referensi-field)
- [Contoh pemakaian](#contoh-pemakaian)
- [Panduan untuk aplikasi presensi](#panduan-untuk-aplikasi-presensi)
- [Penanganan error](#penanganan-error)
- [Cache, batas pemakaian, dan stabilitas](#cache-batas-pemakaian-dan-stabilitas)
- [Catatan data](#catatan-data)
- [Untuk pengelola repositori](#untuk-pengelola-repositori)

## Mulai cepat

Cek satu tanggal:

```bash
curl https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027/tanggal/2026-08-17.json
```

Dari JavaScript tanpa pustaka apa pun:

```js
const BASE = "https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027";
const h = await fetch(`${BASE}/tanggal/2026-08-17.json`).then(r => r.json());
console.log(h.status, h.masuk_6_hari); // "libur_umum" false
```

## Endpoint

Semua path relatif terhadap alamat dasar di atas. Semua endpoint memakai metode `GET`.

| Path | Isi | Kapan dipakai |
|---|---|---|
| `index.json` | Daftar tahun ajaran yang tersedia dan penunjuk `terbaru` | Mencari tahun ajaran yang aktif |
| `2026-2027/hari.json` | Status setiap tanggal, 13 Jul 2026 sampai 11 Jul 2027 (364 hari) | **Direkomendasikan untuk aplikasi presensi**: unduh sekali, simpan |
| `2026-2027/tanggal/YYYY-MM-DD.json` | Status satu tanggal | Cek cepat satu hari, ringan (sekitar 0,3 KB) |
| `2026-2027/bulan/YYYY-MM.json` | Status semua tanggal dalam satu bulan | Menampilkan kalender bulanan |
| `2026-2027/libur.json` | Daftar libur umum, cuti bersama, libur semester, libur Ramadan | Menampilkan daftar libur |
| `2026-2027/acara.json` | MPLS, asesmen, TKA, rapor, SPMB, hari peringatan | Menampilkan agenda |
| `2026-2027/semester.json` | Awal dan akhir tahun pelajaran dan tiap semester | Menentukan semester berjalan |
| `2026-2027/kalender.json` | Semua data di atas, ditambah sumber, catatan, dan ringkasan jumlah hari | Butuh seluruh data sekaligus |

Contoh: `.../2026-2027/bulan/2027-03.json` dan `.../2026-2027/tanggal/2027-03-10.json`.

Cakupan tanggal: **2026-07-13 sampai 2027-07-11**. Di luar rentang itu, endpoint `tanggal/` dan `bulan/` mengembalikan HTTP 404.

## Contoh respons

### `tanggal/2027-03-10.json` (libur)

```json
{
  "tanggal": "2027-03-10",
  "hari": "Rabu",
  "semester": 2,
  "status": "libur_umum",
  "masuk_6_hari": false,
  "masuk_5_hari": false,
  "libur": [
    { "nama": "Hari Raya Idul Fitri 1 Syawal 1448 H", "jenis": "libur_umum", "perkiraan": true }
  ],
  "acara": []
}
```

### `tanggal/2026-12-19.json` (hari masuk dengan acara)

Hari Sabtu: masuk pada pola 6 hari, tidak masuk pada pola 5 hari.

```json
{
  "tanggal": "2026-12-19",
  "hari": "Sabtu",
  "semester": 1,
  "status": "hari_masuk",
  "masuk_6_hari": true,
  "masuk_5_hari": false,
  "libur": [],
  "acara": [
    { "nama": "Penyerahan Rapor Semester I (Ganjil)", "jenis": "rapor" }
  ]
}
```

### `index.json`

```json
{
  "nama": "API Kalender Pendidikan Aceh",
  "versi": "v1",
  "dibuat": "2026-12-18T14:41:49+00:00",
  "terbaru": "2026-2027",
  "tahun_ajaran": [
    {
      "id": "2026-2027",
      "label": "2026/2027",
      "wilayah": "Provinsi Aceh",
      "mulai": "2026-07-13",
      "selesai": "2027-06-19",
      "kalender": "2026-2027/kalender.json",
      "hari": "2026-2027/hari.json",
      "bulan": "2026-2027/bulan/{YYYY-MM}.json",
      "tanggal": "2026-2027/tanggal/{YYYY-MM-DD}.json"
    }
  ]
}
```

(Sebagian field dipersingkat di contoh ini.)

### `hari.json`

```json
{
  "tahun_ajaran": "2026/2027",
  "hari_sekolah_default": 6,
  "jumlah": 364,
  "hari": [ { "tanggal": "2026-07-13", "hari": "Senin", "...": "..." } ]
}
```

Isi `hari` sama dengan respons `tanggal/`, satu objek per tanggal.

## Referensi field

### Objek hari (`tanggal/`, `bulan/`, `hari.json`)

| Field | Tipe | Arti |
|---|---|---|
| `tanggal` | string | Format `YYYY-MM-DD` |
| `hari` | string | `Senin` sampai `Minggu` |
| `semester` | 1, 2, atau `null` | `null` pada libur semester dan di luar tahun pelajaran |
| `status` | string | Status utama tanggal, lihat tabel di bawah |
| `masuk_6_hari` | boolean | `true` jika sekolah masuk pada pola Senin-Sabtu (sesuai SK) |
| `masuk_5_hari` | boolean | `true` jika sekolah masuk pada pola Senin-Jumat |
| `libur` | array | Libur yang jatuh pada tanggal itu (`nama`, `jenis`, opsional `perkiraan`) |
| `acara` | array | Kegiatan pada tanggal itu (`nama`, `jenis`, opsional `jenjang`, `perkiraan`) |

### Nilai `status`

| Nilai | Arti | Masuk? |
|---|---|---|
| `hari_masuk` | Hari belajar biasa | Ya (Sabtu hanya pada pola 6 hari) |
| `libur_minggu` | Hari Minggu | Tidak |
| `libur_umum` | Libur nasional atau keagamaan | Tidak |
| `cuti_bersama` | Cuti bersama | Tidak |
| `libur_semester` | Libur semester ganjil atau genap | Tidak |
| `libur_ramadan` | Libur awal Ramadan, akhir Ramadan, dan sekitar Idul Fitri | Tidak |
| `di_luar_tahun_pelajaran` | Di luar tahun pelajaran dan di luar libur yang diatur | Tidak |

Jika satu tanggal memiliki beberapa jenis libur, `status` mengikuti urutan: `libur_umum`, `cuti_bersama`, `libur_semester`, `libur_ramadan`, lalu `libur_minggu`. Semua libur tetap tercantum di array `libur`.

### Nilai `jenis` pada `acara`

`orientasi` (MPLS), `asesmen`, `tka`, `tryout`, `rapor`, `spmb`, `ukk`, `pelatihan`, `pembelajaran_ramadan`, `peringatan`.

Acara **tidak** meniadakan hari masuk. Hari asesmen, try out, dan rapor tetap berstatus `hari_masuk`.

### `perkiraan`

Jika `true`, tanggal masih berupa perkiraan dan bisa berubah. Ini berlaku untuk tanggal Ramadan dan Idul Fitri (SK menyatakan akan disesuaikan dengan keputusan pemerintah), serta sebagian jadwal TKA dan asesmen akhir.

### Objek libur dan acara (`libur.json`, `acara.json`)

| Field | Arti |
|---|---|
| `id` | Pengenal unik, stabil |
| `jenis` | Jenis libur atau acara |
| `nama` | Nama dalam bahasa Indonesia |
| `mulai`, `selesai` | Rentang tanggal; jika `selesai` tidak ada, berarti satu hari |
| `jenjang` | (acara) Jenjang yang terlibat, jika khusus |
| `perkiraan` | `true` jika masih perkiraan |
| `catatan` | Catatan jika SK dan lampirannya berbeda |

### `kalender.json`

Berisi `sumber` (nomor dan tanggal SK), `tahun_pelajaran`, `semester`, `libur`, `acara`, `catatan_sumber`, dan `ringkasan` (jumlah hari masuk per semester dan per bulan untuk pola 5 dan 6 hari).

## Contoh pemakaian

### Pustaka JavaScript `kalender-aceh.js`

Pembungkus kecil (tanpa dependensi) yang mengunduh `hari.json` sekali lalu menjawab pertanyaan secara lokal.

```html
<script src="https://tenzo77.github.io/kaldik-aceh/kalender-aceh.js"></script>
<script>
  const kal = new KalenderAceh({
    baseUrl: "https://tenzo77.github.io/kaldik-aceh/api/v1/",
    hariSekolah: 6, // atau 5
  });

  kal.muat().then(() => {
    kal.apakahHariMasuk(new Date());                    // true / false
    kal.hari("2026-08-17");                             // objek hari, atau null
    kal.hariIni();                                      // objek hari untuk hari ini (WIB)
    kal.daftarLibur("2027-01-01", "2027-03-31");        // array objek hari libur
    kal.hitungHariMasuk("2026-07-13", "2026-12-19");    // jumlah hari masuk
  });
</script>
```

| Method | Hasil |
|---|---|
| `muat()` | Promise; wajib dipanggil sekali sebelum method lain |
| `hari(tanggal)` | Objek hari atau `null` jika di luar cakupan. `tanggal` berupa `"YYYY-MM-DD"` atau `Date` |
| `hariIni()` | Objek hari untuk hari ini menurut WIB |
| `apakahHariMasuk(tanggal)` | `true` jika masuk, sesuai opsi `hariSekolah` |
| `daftarLibur(dari, sampai)` | Hari libur (selain Minggu) dalam rentang |
| `hitungHariMasuk(dari, sampai)` | Jumlah hari masuk dalam rentang (inklusif) |

Tanggal "hari ini" dihitung memakai zona **Asia/Jakarta (WIB)**, bukan UTC, supaya tidak meleset di sekitar tengah malam.

Di Node.js 18 ke atas: `const KalenderAceh = require("./kalender-aceh.js")` setelah file diunduh.

### Tanpa pustaka (fetch)

```js
const BASE = "https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027";

async function cekHari(tgl) {
  const r = await fetch(`${BASE}/tanggal/${tgl}.json`);
  if (r.status === 404) return null;            // di luar cakupan kalender
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

const h = await cekHari("2027-05-18");
console.log(h.status, h.libur.map(l => l.nama)); // "cuti_bersama" [...]
```

### PHP

```php
<?php
$base = "https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027";
$tgl  = (new DateTime("now", new DateTimeZone("Asia/Jakarta")))->format("Y-m-d");

$json = @file_get_contents("$base/tanggal/$tgl.json");
$h    = $json ? json_decode($json, true) : null;

if ($h === null) {
    // 404 atau gagal terhubung: anggap di luar cakupan, atau pakai cache
} elseif ($h["masuk_6_hari"]) {
    // hari masuk (pola Senin-Sabtu)
} else {
    echo $h["status"]; // mis. libur_umum
}
```

Untuk aplikasi dengan banyak pengguna, lebih baik unduh `hari.json` sekali sehari dan simpan ke basis data atau file cache.

### Python

```python
import requests

BASE = "https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027"

def cek_hari(tanggal: str):
    r = requests.get(f"{BASE}/tanggal/{tanggal}.json", timeout=10)
    if r.status_code == 404:
        return None          # di luar cakupan kalender
    r.raise_for_status()
    return r.json()

h = cek_hari("2026-08-17")
print(h["status"], [l["nama"] for l in h["libur"]])
```

### Mengambil seluruh daftar libur

```bash
curl -s https://tenzo77.github.io/kaldik-aceh/api/v1/2026-2027/libur.json
```

## Panduan untuk aplikasi presensi

**Pilih pola hari sekolah.** SK menetapkan 6 hari (Senin-Sabtu). Jika sekolah Anda memakai 5 hari, gunakan `masuk_5_hari`. Simpan pilihan ini sebagai pengaturan per sekolah.

**Logika dasar:**

```text
data  = hari.json (di-cache lokal)
h     = data[tanggal]
jika h tidak ada        -> di luar cakupan kalender; jangan blokir presensi, minta admin periksa
jika h.masuk_N_hari     -> hari wajib presensi
selain itu              -> libur; tampilkan alasan: h.libur[0].nama atau h.status
```

**Saran:**

1. Unduh `hari.json` sekali per hari, simpan di basis data atau cache aplikasi, dan baca dari situ saat presensi. Jangan memanggil API pada setiap presensi.
2. Jadikan `status` sebagai alasan yang ditampilkan ke pengguna, misalnya "Libur: Tahun Baru Hijriah 1449 H".
3. Libur khusus sekolah atau kabupaten/kota (libur daerah, kegiatan sekolah) tidak ada di SK ini. Simpan di aplikasi Anda dan gabungkan dengan hasil API.
4. Beri admin cara menimpa status satu tanggal. Tanggal Ramadan dan Idul Fitri berstatus `perkiraan: true` dan bisa bergeser mengikuti keputusan pemerintah.
5. Ingat bahwa hari asesmen, try out, MPLS, dan rapor tetap hari masuk bagi guru dan tendik; periksa array `acara` jika siswa kelas tertentu libur pada hari itu.
6. Gunakan zona waktu **WIB** saat menentukan tanggal hari ini di server maupun klien.

## Penanganan error

Semua file adalah berkas statis, sehingga hanya ada dua hasil yang perlu ditangani.

| Kode | Arti | Tindakan |
|---|---|---|
| `200` | Berhasil, isi JSON | Proses seperti biasa |
| `404` | Tanggal atau bulan di luar cakupan, atau path salah | Perlakukan sebagai "tidak ada data"; periksa format `YYYY-MM-DD` (dengan angka nol di depan) |

Jika GitHub Pages sedang tidak dapat dijangkau, pakai cache terakhir.

## Cache, batas pemakaian, dan stabilitas

- GitHub Pages menyimpan cache sekitar **10 menit**; perubahan data muncul setelah itu.
- Tidak ada kunci API atau batas per-pengguna, tetapi GitHub Pages memiliki batas lunak lalu lintas (sekitar 100 GB per bulan) dan tidak memberi jaminan ketersediaan (SLA). Untuk aplikasi yang bergantung penuh pada data ini, simpan salinan lokal.
- **Versi `v1` stabil:** field yang sudah ada tidak akan dihapus atau diubah artinya. Penambahan field baru dapat terjadi, jadi abaikan field yang tidak dikenal. Perubahan yang tidak kompatibel akan dirilis sebagai `v2`.
- Tahun ajaran berikutnya akan ditambahkan sebagai path baru (misalnya `2027-2028/`); `index.json` selalu menunjuk yang `terbaru`.

## Catatan data

Sumber: Keputusan Bersama Kepala Dinas Pendidikan Aceh dan Kepala Kantor Wilayah Kementerian Agama Provinsi Aceh Nomor 100.3/800/2026 dan 210 Tahun 2026, ditetapkan di Banda Aceh pada 22 Juni 2026.

SK dan lampirannya memiliki beberapa perbedaan. API mengutamakan isi Pasal kecuali dinyatakan lain di kolom `catatan` tiap entri:

| Hal | Pasal | Lampiran | Dipakai API |
|---|---|---|---|
| Maulid Nabi | 25 Agustus 2026 | 5 September 2026 | 25 Agustus sebagai libur umum; 5 September sebagai peringatan |
| Tahun Baru Imlek | 16 Februari 2027 | 6 Februari 2027 | 6 Februari 2027 |
| Isra' Mi'raj | 3 Januari 2027 | 5 Januari 2027 | 5 Januari 2027 (tidak berdampak pada hari belajar) |
| Akhir libur semester ganjil | 5 Januari 2027 | 4 Januari 2027 | 5 Januari 2027 |
| Asesmen sumatif genap | sampai 12 Juni 2027 | sampai 13 Juni 2027 | 12 Juni 2027 |
| UKK SMK | sampai 5 Februari 2027 | sampai 13 Februari 2027 | 5 Februari 2027 |

Hal lain yang perlu diketahui:

- **Hari belajar efektif (HBE) SK berbeda dengan `hari_masuk` API.** SK menyebut 132 hari (semester I) dan 109 hari (semester II). API menghitung semua hari sekolah buka: 136 dan 115 untuk pola 6 hari, 113 dan 96 untuk pola 5 hari. Selisihnya karena lampiran tidak menghitung pekan 14-19 Desember dan 14-19 Juni, dan tidak mengurangi 17 dan 25 Agustus. API tetap menandai 17 dan 25 Agustus 2026 sebagai libur umum sesuai Pasal 14.
- Libur Ramadan dan Idul Fitri: Pasal 13 (1-8 Maret dan 9-13 Maret 2027) dan lampiran (1-9 Maret dan 12-13 Maret) menghasilkan rentang akhir yang sama, yaitu 1-13 Maret 2027 tanpa kegiatan belajar. Pasal 13 ayat 1 menulis "tahun 2026" untuk libur Ramadan, tetapi tanggalnya jatuh pada 2027; API memakai tanggal 2027.
- Sebagian jadwal TKA berasal dari lampiran dan berstatus perkiraan.

Daftar lengkap ada di `data/kalender-2026-2027.json`, pada `catatan_sumber`.

Menemukan data yang tidak cocok dengan SK? Buka *issue* di repositori ini dengan menyebut tanggal dan pasal yang dirujuk.

## Untuk pengelola repositori

Struktur:

```text
data/        sumber data (kalender-2026-2027.json)
scripts/     build.py, pembangun API
site/        halaman demo (index.html) dan kalender-aceh.js
docs/        HASIL BUILD yang diterbitkan GitHub Pages (jangan diedit manual)
.github/     workflow yang membangun ulang docs/ otomatis
```

**Pengaturan GitHub Pages:** Settings > Pages > Source: *Deploy from a branch* > Branch: `main`, folder: **`/docs`**. Folder `docs/` sudah berisi hasil build, jadi API langsung aktif setelah pengaturan ini disimpan.

**Memperbarui data:**

1. Edit `data/kalender-2026-2027.json` (atau salin menjadi `data/kalender-2027-2028.json` untuk tahun ajaran baru).
2. `git push` ke `main`. Workflow "Bangun ulang folder docs" menjalankan `scripts/build.py` dan meng-commit hasilnya ke `docs/`.
3. Untuk mencoba lokal: `python scripts/build.py` (butuh Python 3.9 ke atas), lalu buka `docs/index.html` lewat server lokal, misalnya `python -m http.server -d docs`.

Skrip build memeriksa data (id ganda, tanggal tidak valid, rentang terbalik, tanggal di luar periode) dan berhenti dengan pesan error jika ada yang salah.
