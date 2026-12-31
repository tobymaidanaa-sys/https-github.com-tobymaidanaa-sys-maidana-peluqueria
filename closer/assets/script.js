/* ============================================================
   CLOSER PELUQUERÍA — lo poco que se mueve.

   Pone el año en el pie, le da fondo al encabezado al bajar, cierra el
   menú y hace aparecer cada bloque con un fundido corto, sin moverlo.

   La clase "js" es la que permite ocultar los bloques antes de que
   aparezcan. Sin JavaScript no se agrega, y todo se ve completo.
   ============================================================ */
(function () {
  "use strict";

  var anio = document.getElementById("anio");
  if (anio) anio.textContent = new Date().getFullYear();

  /* El menú se cierra al elegir una sección, con Escape o tocando afuera */
  var menu = document.getElementById("menu");
  if (menu) {
    menu.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () { menu.open = false; });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.open) {
        menu.open = false;
        var boton = menu.querySelector("summary");
        if (boton) boton.focus();
      }
    });
    document.addEventListener("click", function (e) {
      if (menu.open && !menu.contains(e.target)) menu.open = false;
    });
  }

  if (!("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js");

  var barra = document.getElementById("barra");
  if (barra) {
    var encabezado = function () {
      barra.classList.toggle("solida", window.scrollY > 40);
    };
    window.addEventListener("scroll", encabezado, { passive: true });
    encabezado();
  }

  /* Cada bloque aparece una sola vez */
  var ver = new IntersectionObserver(function (entradas) {
    entradas.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add("visible");
        ver.unobserve(e.target);
      }
    });
  }, { rootMargin: "0px 0px -8% 0px" });
  document.querySelectorAll(".aparece").forEach(function (el) { ver.observe(el); });
})();
