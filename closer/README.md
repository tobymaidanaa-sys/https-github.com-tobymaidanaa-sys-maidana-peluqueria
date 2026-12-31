# Closer Peluquería — la página

Una sola página, en HTML, CSS y JavaScript escritos a mano. No usa ningún
programa raro ni necesita internet para funcionar: son unos pocos archivos,
una carpeta de fotos y otra con las tipografías.

```
closer/
  index.html        la página entera (textos, secciones, links)
  assets/
    styles.css      cómo se ve
    script.js       lo poco que se mueve
    fuentes.css     declara las tipografías
    fuentes/        los .woff2 de Instrument Serif y Manrope, y sus licencias
    img/            las fotos, el logo y el favicon
  robots.txt        le dice a Google que puede leer la página
  sitemap.xml       le pasa a Google la dirección de la página
  README.md         esto
```

## Cómo verla

Doble clic en `index.html` y se abre en el navegador. No hace falta nada más.
Para publicarla, subí la carpeta `closer/` entera a donde la tengas alojada.

> El **mapa** es lo único que necesita internet: es un `iframe` de Google Maps.
> Abriendo el archivo sin conexión vas a ver un recuadro vacío en su lugar, y
> está bien: online carga.

## Los datos del negocio

Todo está escrito a mano en `index.html`. Si cambia alguno, buscalo con
`Ctrl+F` y reemplazalo **en todos los lugares donde aparece**:

| Dato | Cómo buscarlo | Veces |
|---|---|---|
| WhatsApp (link) | `wa.me/5491127149770` | 8 |
| Agenda online (link) | `calendly.com/marita07-dta` | 1 |
| Teléfono (link para llamar) | `tel:+5491127149770` | 2 |
| Teléfono (datos para Google) | `"telephone"` | 1 |
| Teléfono (texto visible) | `11 2714-9770` | 3 |
| Instagram | `closer_peluqueria` | 8 |
| Dirección | `Gorriti 4735` | 8 |
| Horario largo | `10:00 a 19:30` | 2 |
| Horario corto | `10:00 a 17:00` | 2 |

Si cambia la **dirección**, buscar `Gorriti 4735` no alcanza. Revisá también:

- El mapa: lleva la dirección escrita adentro del `src` del `iframe`, en la
  sección "Turnos".
- El link "Verlas en Google", en la sección "Reseñas": la lleva escrita como
  `Gorriti+4735`.
- El texto de "El salón", que nombra la calle sin número ("Un local a la calle
  en Gorriti").
- La imagen para compartir, `og.jpg`, que la lleva dibujada.

El mensaje que ya viene escrito cuando alguien abre el WhatsApp es
*"Hola Closer, quiero pedir un turno"*. Está en la parte `?text=` de 6 de los
8 links: si lo cambiás, cambialo en los 6. Los otros dos llevan a propósito un
mensaje distinto, para saber de dónde viene la consulta: "Consultar" (en
"Servicios") y "Mandanos una foto" (en "Color").

### Los horarios que están publicados

| Día | Horario |
|---|---|
| Lunes, martes, miércoles y viernes | 10:00 a 19:30 |
| Jueves | Cerrado |
| Sábado | 10:00 a 17:00 |
| Domingo | Cerrado |

Aparecen en tres lugares: la sección "El salón", el pie y los datos para Google
(`openingHoursSpecification`, en el `<head>`). Cambialos en los tres.

## Los precios

Están en la sección "Servicios" del `index.html` y se editan ahí. Los de
**raíz y mechas** se repiten en la sección "Color": si cambian, van en los dos. Son cinco bloques: Corte y lavado, Color,
Alisados, Máscaras y ampollas, y Peinados.

Cada renglón es así:

```html
<li>Brushing · <span class="precio">$&nbsp;28.900*</span></li>
```

El asterisco es *"a partir de ese valor"* y remite a la nota del final. La línea
chica al pie de un bloque ("Los tres, sin formol") es `bloque__nota`.

Para agregar o sacar un servicio, se copia o se borra un `<li>` entero.

Al pie de la sección dice *"Precios vigentes a diciembre de 2026"*. **Cada vez
que se confirma o cambia la lista hay que actualizar ese mes**: una fecha vieja
hace dudar de todos los precios.

## Cómo cambiar las fotos

Están todas las fotos reales del salón. Para cambiar alguna, guardá la nueva
**con el mismo nombre de archivo** y no hay que tocar el HTML. Después corré,
desde la raíz del repositorio, `python3 .claude/scripts/fotos_webp.py`.

Ese paso no se puede saltear: la página muestra una copia más liviana de cada
foto, en WebP y en dos tamaños (`trabajo-1.webp` y `trabajo-1-600.webp`), y el
JPEG queda de respaldo para navegadores viejos. Sin correrlo, casi todos
seguirían viendo la foto anterior.

### El nombre del archivo no dice dónde aparece

Guiate por esta tabla, no por el nombre. Ninguna se repite.

| Archivo | Dónde aparece | Qué muestra hoy |
|---|---|---|
| `hero.jpg` | Portada | Peinado de cola alta, de perfil |
| `trabajo-1.jpg` | Trabajos, rubios (1) | Balayage rubio, de espaldas |
| `trabajo-10.jpg` | Trabajos, rubios (2) | Balayage rubio dorado, de frente |
| `trabajo-11.jpg` | Trabajos, rubios (3) | Iluminación con contorno claro |
| `trabajo-5.jpg` | Trabajos, rubios (4) | Iluminación con contorno, rubio claro |
| `trabajo-12.jpg` | Trabajos, castaños (1) | Mechas castañas con contorno |
| `trabajo-8.jpg` | Trabajos, castaños (2) | Pelo largo castaño, de espaldas |
| `trabajo-13.jpg` | Trabajos, castaños (3) | Castaño con puntas iluminadas, al aire libre |
| `trabajo-14.jpg` | Trabajos, castaños (4) | Cobrizo sobre rulos |
| `trabajo-7.jpg` | Trabajos, cortes (1) | Corte largo en capas con reflejos |
| `trabajo-9.jpg` | Trabajos, cortes (2) | Corte en media melena con rulos |
| `trabajo-6.jpg` | Trabajos, cortes (3) | Corte mullet corto |
| `nosotros.jpg` | Trabajos, cortes (4) | Corte largo en capas, castaño oscuro |
| `salon.jpg` | Sección "El salón" | El local |
| `trabajo-2.jpg`, `trabajo-3.jpg`, `trabajo-4.jpg` | No se usan por ahora | |

Van todas **verticales**, en proporción 3:4: 900 × 1200 px, salvo `hero.jpg` y
`nosotros.jpg`, de 1000 × 1333. La
página las encuadra sola con `object-fit`.

Si cambiás una foto, cambiá también su texto alternativo (el `alt=` en el
`index.html`), que describe lo que se ve para quien no puede verla. **Un `alt`
que no coincide con la foto es peor que no tenerlo**, porque engaña.

La de Mary, `mary.jpg`, es la excepción: cuadrada, de 1000 × 1000, porque se
recorta en círculo. La cara tiene que quedar al centro.

Las demás son todas verticales porque el material real de una peluquería es el retrato:
una foto apaisada corta el pelo justo donde se ve el trabajo. La del salón
también, porque muestra el local a lo largo.

### La imagen para compartir

`assets/img/og.jpg` es la que aparece cuando alguien manda el link por WhatsApp
o redes. Mide 1200 × 630 px y lleva el logo, la frase del inicio, la dirección
y la foto `trabajo-3.jpg`. **Es una imagen armada, no se actualiza sola**: si
cambia la dirección del salón o la frase, hay que rehacerla.

En el `<head>` va con la dirección web completa. **Si cambia el dominio, hay que
cambiarla ahí**, o la imagen deja de aparecer.

### Si cambia el dominio

Buscá `closer-peluqeiravercelapp.vercel.app` y reemplazalo en los tres archivos:
`index.html` (la imagen para compartir, el `canonical` y los datos para Google),
`robots.txt` y `sitemap.xml`.

### Si las fotos vienen del iPhone

Las fotos del iPhone salen en **HEIC**, y **ningún navegador las muestra**. Hay
que convertirlas a JPEG antes de subirlas. Además vienen enormes (4284 × 5712
px, 3 MB cada una): conviene bajarlas a los tamaños de la tabla y guardarlas
con calidad 82, que es donde dejan de pesar sin que se note.

### El logo

`assets/img/logo.svg` es el logo (la C con la tijera) **redibujado en vectores
a ojo, a partir de la imagen que mandó el cliente**. No es el archivo original:
es una reconstrucción. Si aparece el original del diseñador —un `.ai`, `.eps` o
`.svg`—, reemplazá ese archivo con el mismo nombre y no hay que tocar nada más.

Lo que sí tiene que cumplir el archivo: **SVG, fondo transparente y el dibujo
en negro**. Aparece en el pie, donde el CSS lo invierte para que se lea claro
sobre el negro. En el encabezado va sólo el nombre, que es texto.

`assets/img/favicon.svg` es el iconito de la pestaña y lleva **sólo la C**, sin
la tijera: a 32 píxeles la tijera se convierte en una mancha.

## Qué quedó pendiente

- [ ] **El logo original**, si existe: hoy está la reconstrucción vectorial.

## Las reseñas

Son reales, copiadas de Google palabra por palabra, y están escritas a mano en
la sección "Reseñas" del `index.html`. Para agregar una, se copia un
`<li class="resena">` entero y se cambian el texto y el nombre. No llevan
fecha: un "hace 2 meses" escrito a mano queda viejo.

**No se inventan ni se retocan.** Los errores de tipeo son de quien las
escribió y se dejan como están: la propia sección dice que van sin retoques, y
corregirlas sería desmentirla. Si alguna vez hay que sacar una, se borra el
`<li>` y listo.

Las estrellas son cinco caracteres `★` con un `aria-label` al lado que dice la
puntuación en palabras, para quien navega con lector de pantalla: los símbolos
solos no se leen bien.

## Las decisiones de diseño, por si alguien retoca esto más adelante

La primera mitad (portada, misión, pilares, Mary y servicios) sigue la maqueta
que grabó el cliente en video. El resto conserva la disposición anterior con las
mismas tipografías y colores.

**Color.** Están en `styles.css` como variables, arriba de todo. Las secciones
son bandas planas que alternan `--arena`, `--claro`, `--cafe` y `--negro`. El
rosa es acento: WhatsApp en "Turnos", la frase del cierre y los botones al pasar
el mouse. El oro es para los rótulos: `--oro` sobre oscuro y `--oro-hondo` sobre
claro, donde el otro no cumple el contraste mínimo.

**Tipografías.** *Instrument Serif* en los títulos, con la segunda parte en
itálica, y *Manrope* en el resto. Están **guardadas en el proyecto**, no traídas
de Google Fonts: carga más rápido, no le pasa datos de las visitas a un tercero
y funciona sin internet.

**Transiciones.** Nada se desplaza al bajar: lo que lleva la clase `aparece` se
funde una sola vez al entrar en pantalla. Lo maneja `script.js`; sin JavaScript
se ve todo completo.

**Menú y pilares.** Son `<details>`: abren y cierran aunque no haya JavaScript.

**El botón de contacto.** "Reservar" está en el encabezado, que queda fijo en
computadora y en celular, y se repite en la portada, Mary, "El salón", "Turnos" y
el cierre. "Turnos" suma la agenda online.

**Accesibilidad.** La página se recorre con el teclado (el foco se ve), todas las
fotos tienen texto alternativo y, si alguien tiene activada la opción de "reducir
movimiento", no se mueve nada.
