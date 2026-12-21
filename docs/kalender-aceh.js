/*! kalender-aceh.js - klien ringan untuk API Kalender Pendidikan Aceh.
 *  Dipakai di browser (tag <script>) maupun Node 18+ / bundler (module.exports).
 *
 *  const kal = new KalenderAceh({ baseUrl: "https://USERNAME.github.io/REPO/api/v1/", hariSekolah: 6 });
 *  await kal.muat();
 *  kal.apakahHariMasuk("2026-08-17");   // false (libur umum)
 *  kal.hariIni();                        // { tanggal, status, libur, acara, ... }
 */
(function (global) {
  "use strict";

  var SCRIPT_BASE = "";
  try { SCRIPT_BASE = new URL(".", document.currentScript.src).href; } catch (e) { /* bukan browser */ }

  // Tanggal "hari ini" menurut WIB (Aceh) agar presensi tidak meleset di sekitar tengah malam UTC.
  function tanggalWIB(d) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Jakarta", year: "numeric", month: "2-digit", day: "2-digit" })
      .format(d || new Date());
  }

  function normal(t) {
    if (t instanceof Date) return tanggalWIB(t);
    return String(t).slice(0, 10);
  }

  function ambil(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error("Gagal memuat " + url + " (HTTP " + r.status + ")");
      return r.json();
    });
  }

  function KalenderAceh(opsi) {
    opsi = opsi || {};
    this.baseUrl = (opsi.baseUrl || SCRIPT_BASE + "api/v1/").replace(/\/?$/, "/");
    this.tahunAjaran = opsi.tahunAjaran || null;          // null = terbaru
    this.hariSekolah = opsi.hariSekolah === 5 ? 5 : 6;   // 5 = Senin-Jumat, 6 = Senin-Sabtu
    this._peta = null;
    this._janji = null;
  }

  KalenderAceh.prototype.muat = function () {
    var self = this;
    if (self._janji) return self._janji;
    self._janji = Promise.resolve(self.tahunAjaran || ambil(self.baseUrl + "index.json").then(function (i) { return i.terbaru; }))
      .then(function (id) {
        self.tahunAjaran = id;
        return ambil(self.baseUrl + id + "/hari.json");
      })
      .then(function (data) {
        self._peta = {};
        data.hari.forEach(function (h) { self._peta[h.tanggal] = h; });
        self.meta = { tahunAjaran: data.tahun_ajaran, jumlah: data.jumlah };
        return self;
      })
      .catch(function (e) { self._janji = null; throw e; });
    return self._janji;
  };

  KalenderAceh.prototype._pastikan = function () {
    if (!this._peta) throw new Error("Panggil `await kalender.muat()` terlebih dahulu.");
  };

  /** Data lengkap satu tanggal, atau null jika di luar cakupan kalender. */
  KalenderAceh.prototype.hari = function (tanggal) {
    this._pastikan();
    return this._peta[normal(tanggal)] || null;
  };

  KalenderAceh.prototype.hariIni = function () { return this.hari(new Date()); };

  /** true jika sekolah masuk (sesuai pilihan 5 atau 6 hari sekolah). */
  KalenderAceh.prototype.apakahHariMasuk = function (tanggal) {
    var h = this.hari(tanggal);
    if (!h) return false;
    return this.hariSekolah === 5 ? h.masuk_5_hari : h.masuk_6_hari;
  };

  /** Daftar tanggal libur (selain hari Minggu) pada rentang tertentu. */
  KalenderAceh.prototype.daftarLibur = function (dari, sampai) {
    this._pastikan();
    var a = normal(dari), b = normal(sampai);
    var self = this;
    return Object.keys(this._peta).sort().filter(function (t) {
      var h = self._peta[t];
      return t >= a && t <= b && h.status !== "hari_masuk" && h.status !== "libur_minggu";
    }).map(function (t) { return self._peta[t]; });
  };

  /** Jumlah hari masuk pada rentang tanggal (inklusif). */
  KalenderAceh.prototype.hitungHariMasuk = function (dari, sampai) {
    this._pastikan();
    var a = normal(dari), b = normal(sampai), n = 0, self = this;
    Object.keys(this._peta).forEach(function (t) {
      if (t >= a && t <= b && self.apakahHariMasuk(t)) n++;
    });
    return n;
  };

  KalenderAceh.tanggalWIB = tanggalWIB;

  if (typeof module !== "undefined" && module.exports) module.exports = KalenderAceh;
  else global.KalenderAceh = KalenderAceh;
})(typeof window !== "undefined" ? window : globalThis);
