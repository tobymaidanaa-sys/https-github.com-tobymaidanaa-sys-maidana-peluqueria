"""Crea las copias WebP de las fotos de Closer: una entera y otra de 600 px.

Uso, desde la raíz del repositorio:  python3 .claude/scripts/fotos_webp.py
Necesita Pillow (pip install pillow). Sólo convierte las fotos que usa la página.
"""
import re
from pathlib import Path
from PIL import Image

sitio = Path(__file__).resolve().parents[2] / "closer"
html = (sitio / "index.html").read_text(encoding="utf-8")

for nombre in sorted(set(re.findall(r'src="assets/img/([\w-]+)\.jpg"', html))):
    foto = Image.open(sitio / "assets/img" / f"{nombre}.jpg").convert("RGB")
    chica = foto.resize((600, round(foto.height * 600 / foto.width)), Image.LANCZOS)
    foto.save(sitio / "assets/img" / f"{nombre}.webp", quality=80, method=6)
    chica.save(sitio / "assets/img" / f"{nombre}-600.webp", quality=80, method=6)
    print(nombre)
