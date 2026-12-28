---
titulo: "LLM Wiki, de Andrej Karpathy"
origen: "https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f"
capturado: 2026-12-28
nota: "Resumen en español, NO es el texto original. Para el original, abrir el link o guardarlo con Obsidian Web Clipper."
---

- **Idea:** en vez de que la IA vuelva a buscar en los documentos con cada pregunta (RAG), arma y mantiene una wiki de archivos markdown enlazados. El conocimiento se acumula.
- **Tres capas:** fuentes crudas (la IA las lee, nunca las modifica), wiki (la escribe y mantiene la IA) y esquema (`CLAUDE.md` o `AGENTS.md`, con las reglas; evoluciona entre los dos).
- **Ingerir:** leer una fuente, conversar lo importante, escribir su resumen, actualizar el índice, las páginas relacionadas y el registro. Una fuente puede tocar 10 a 15 páginas. Él prefiere ir de a una y supervisando.
- **Consultar:** buscar en la wiki y contestar con citas. Las buenas respuestas se guardan como páginas nuevas.
- **Revisar (lint):** buscar contradicciones, datos viejos, páginas huérfanas, conceptos sin página, enlaces que faltan y huecos de información.
- **index.md:** catálogo por categorías, con link y una línea por página. Alcanza hasta unas 100 fuentes y cientos de páginas.
- **log.md:** registro cronológico al que solo se agrega, con un prefijo fijo: `## [2026-04-02] ingest | Título`.
- **Herramientas:** Obsidian como visor, Web Clipper, imágenes descargadas en una carpeta fija, vista de grafo, y opcionales Marp, Dataview y el buscador qmd.
- **Por qué funciona:** la gente abandona las wikis por el mantenimiento, y ese trabajo lo hace la IA. La persona elige fuentes, pregunta y decide qué significa.
- **Alcance:** es una idea, no una implementación. Todo es opcional y se adapta.
