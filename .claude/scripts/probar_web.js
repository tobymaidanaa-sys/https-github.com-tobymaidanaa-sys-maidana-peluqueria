// Prueba una landing en un navegador real. Lo usa el agente probador-web.
//
//   node .claude/scripts/probar_web.js closer    (Closer)
//   node .claude/scripts/probar_web.js .         (Maidana)
//
// Sale con código 1 si encuentra fallas y con 2 si no pudo hacer la prueba.
// No modifica el sitio: las capturas van a una carpeta temporal.

const fs = require("fs");
const os = require("os");
const path = require("path");
const { pathToFileURL } = require("url");

const ANCHOS = [320, 390, 768, 1280];

let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  console.error("No se pudo probar: falta Playwright (npm i -g playwright && npx playwright install chromium).");
  process.exit(2);
}

const pagina = path.resolve(process.argv[2] || "", "index.html");
if (!process.argv[2] || !fs.existsSync(pagina)) {
  console.error("Uso: node .claude/scripts/probar_web.js closer | .");
  process.exit(2);
}

// Corre dentro de la página: devuelve lo que está mal en el tamaño actual.
function revisarPagina() {
  const fallas = [];
  const sobra = document.documentElement.scrollWidth - window.innerWidth;
  if (sobra > 0) fallas.push(`la página se sale ${sobra}px de ancho`);

  for (const img of document.images) {
    const src = img.getAttribute("src");
    if (!img.complete || !img.naturalWidth) fallas.push(`foto que no carga: ${src}`);
    if (!img.hasAttribute("alt")) fallas.push(`foto sin alt: ${src}`);
  }

  const unicos = { WhatsApp: new Set(), "teléfono": new Set(), Instagram: new Set() };
  for (const a of document.querySelectorAll("a[href]")) {
    const href = a.getAttribute("href");
    let m;
    if (href.startsWith("#") && href.length > 1 && !document.getElementById(href.slice(1)))
      fallas.push(`enlace a una sección que no existe: ${href}`);
    if (href === "#" || href === "") fallas.push(`enlace vacío: "${a.textContent.trim()}"`);
    if ((m = href.match(/wa\.me\/([^?]*)/))) {
      unicos.WhatsApp.add(m[1]);
      if (!/^549\d{10}$/.test(m[1])) fallas.push(`WhatsApp mal escrito: ${m[1]}`);
    }
    if ((m = href.match(/^tel:\+?(.*)/))) unicos["teléfono"].add(m[1]);
    if ((m = href.match(/instagram\.com\/([^/?]+)/))) unicos.Instagram.add(m[1]);
  }
  for (const [dato, valores] of Object.entries(unicos))
    if (valores.size > 1) fallas.push(`${dato} distinto según el enlace: ${[...valores].join(", ")}`);
  if (!unicos.WhatsApp.size) fallas.push("no hay ningún enlace de WhatsApp");
  return fallas;
}

(async () => {
  const carpeta = fs.mkdtempSync(path.join(os.tmpdir(), "probar-web-"));
  const navegador = await chromium.launch();
  const fallas = new Set();
  const externos = new Set();

  await Promise.all(ANCHOS.map(async (ancho) => {
    // Con el movimiento reducido las capturas no salen a mitad de una animación.
    const page = await navegador.newPage({
      viewport: { width: ancho, height: ancho < 700 ? 800 : 900 },
      reducedMotion: "reduce",
    });
    page.on("pageerror", (e) => fallas.add(`error de JavaScript: ${e.message}`));
    page.on("requestfailed", (r) => {
      if (r.url().startsWith("file:")) fallas.add(`archivo que no carga: ${path.relative(process.cwd(), decodeURI(new URL(r.url()).pathname))}`);
      else externos.add(new URL(r.url()).host);
    });

    await page.goto(pathToFileURL(pagina).href, { waitUntil: "domcontentloaded" });
    // Recorre la página para que carguen las fotos diferidas.
    await page.evaluate(async () => {
      document.documentElement.style.scrollBehavior = "auto";
      for (const img of document.images) img.loading = "eager";
      for (let y = 0; y < document.body.scrollHeight; y += 400) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 40));
      }
    });
    await page
      .waitForFunction(() => [...document.images].every((i) => i.complete), null, { timeout: 10000 })
      .catch(() => {});

    for (const falla of await page.evaluate(revisarPagina)) fallas.add(`[${ancho}px] ${falla}`);
    await page.screenshot({ path: path.join(carpeta, `${ancho}-abajo.png`) });
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(carpeta, `${ancho}-inicio.png`) });
    await page.screenshot({ path: path.join(carpeta, `${ancho}-entera.png`), fullPage: true });
    await page.close();
  }));
  await navegador.close();

  console.log(`Página: ${path.relative(process.cwd(), pagina)}`);
  console.log(`Capturas: ${carpeta}`);
  if (externos.size) console.log(`Aviso, externos sin cargar (¿hay internet?): ${[...externos].join(", ")}`);
  if (fallas.size) {
    console.log(`FALLAS (${fallas.size}):`);
    for (const falla of fallas) console.log(`- ${falla}`);
    process.exit(1);
  }
  console.log(`Sin fallas en ${ANCHOS.join(", ")} px.`);
})().catch((e) => {
  console.error(`No se pudo probar: ${e.message}`);
  process.exit(2);
});
