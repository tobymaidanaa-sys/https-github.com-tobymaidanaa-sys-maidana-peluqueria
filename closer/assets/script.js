/* ============================================================
   CLOSER PELUQUERÍA — lo poco que se mueve.

   Hace tres cosas: vuelve crema el encabezado al bajar, hace aparecer
   cada bloque cuando entra en pantalla y pone el año en el pie.

   La clase "js" es la que permite ocultar los bloques antes de que
   aparezcan. Sin JavaScript no se agrega, y todo se ve fijo y completo.
   ============================================================ */
(function () {
  "use strict";

  var anio = document.getElementById("anio");
  if (anio) anio.textContent = new Date().getFullYear();

  if (!("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js");

  var barra = document.getElementById("barra");
  function encabezado() {
    barra.classList.toggle("solida", window.scrollY > 80);
  }
  window.addEventListener("scroll", encabezado, { passive: true });
  encabezado();

  /* Cada bloque aparece una sola vez */
  var ver = new IntersectionObserver(function (entradas) {
    entradas.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add("visible");
        ver.unobserve(e.target);
      }
    });
  }, { rootMargin: "0px 0px -15% 0px" });
  document.querySelectorAll(".aparece").forEach(function (el) { ver.observe(el); });
})();
