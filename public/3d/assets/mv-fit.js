/* SPS: 3D model tor (telefon, tik) ekranda chetidan kesilmasin.
 * model-viewer `camera-orbit="25deg 62deg 72%"` keng ekran uchun tanlangan: tor ekranda uzun mahsulot
 * (karniz, pilyastra, yevrozabor) ikki chetidan kesilib qolardi. Bu skript model yuklangach kamera
 * masofasini model aylanishining istalgan burchagida kadrga sig'adigan qilib oshiradi.
 * Keng ekranda ham ishlaydi: baland «terilgan» devor (fasad dekor, yevrozabor) tepa-pastdan kesilardi.
 * Kadrga 90% dan kam joy egallaydigan model uchun hech narsa o'zgarmaydi (masofa faqat oshiriladi). */
(function () {
  var TH = 25 * Math.PI / 180, PH = 62 * Math.PI / 180, BASE = '25deg 62deg 72%', M = 0.9;
  var d = [Math.sin(PH) * Math.sin(TH), Math.cos(PH), Math.sin(PH) * Math.cos(TH)];
  var r = [Math.cos(TH), 0, -Math.sin(TH)];
  var u = [-Math.cos(PH) * Math.sin(TH), Math.sin(PH), -Math.cos(PH) * Math.cos(TH)];
  function fit(mv) {
    try {
      var b = mv.getBoundingClientRect();
      if (!b.width || !b.height || !mv.loaded || !mv.getDimensions) return;
      mv.cameraOrbit = BASE;
      mv.jumpCameraToGoal();
      var a = b.width / b.height;
      var R0 = mv.getCameraOrbit().radius, s = mv.getDimensions(), c = mv.getBoundingBoxCenter(), t = mv.getCameraTarget();
      var tv = Math.tan(mv.getFieldOfView() * Math.PI / 360), th = tv * a, R = R0;
      var o = [c.x - t.x, c.y - t.y, c.z - t.z];
      for (var k = 0; k < 36; k++) {
        var y = k * Math.PI / 18, cy = Math.cos(y), sy = Math.sin(y);
        for (var i = 0; i < 8; i++) {
          var x0 = o[0] + (i & 1 ? 0.5 : -0.5) * s.x, y0 = o[1] + (i & 2 ? 0.5 : -0.5) * s.y, z0 = o[2] + (i & 4 ? 0.5 : -0.5) * s.z;
          var p = [x0 * cy + z0 * sy, y0, -x0 * sy + z0 * cy];
          var pd = p[0] * d[0] + p[1] * d[1] + p[2] * d[2];
          var px = Math.abs(p[0] * r[0] + p[2] * r[2]), pv = Math.abs(p[0] * u[0] + p[1] * u[1] + p[2] * u[2]);
          R = Math.max(R, pd + px / (th * M), pd + pv / (tv * M));
        }
      }
      if (R > R0 * 1.01) {
        mv.cameraOrbit = '25deg 62deg ' + R.toFixed(4) + 'm';
        mv.jumpCameraToGoal();
      }
    } catch (e) { /* eski brauzer: avvalgi ko'rinish qoladi */ }
  }
  function hook(mv) {
    if (!mv || mv.__spsFit) return;
    mv.__spsFit = 1;
    mv.addEventListener('load', function () { fit(mv); });
    if (mv.loaded) fit(mv);
    var tm;
    window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(function () { fit(mv); }, 150); });
  }
  window.spsFit = hook;
  function all() { var l = document.querySelectorAll('model-viewer'); for (var i = 0; i < l.length; i++) hook(l[i]); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
})();
