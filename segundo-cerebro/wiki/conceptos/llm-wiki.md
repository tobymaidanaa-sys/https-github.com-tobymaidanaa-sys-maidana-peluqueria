---
tipo: concepto
tags: [ia, metodo]
fuentes: 1
creada: 2026-12-28
actualizada: 2026-12-28
---

# LLM Wiki

El método de este segundo cerebro ([[fuente-llm-wiki-karpathy]]): la IA mantiene una wiki que crece con cada fuente, en vez de empezar de cero con cada pregunta.

## Tres capas
1. **Fuentes** (`raw/`): intocables.
2. **Wiki** (`wiki/`): la escribe la IA.
3. **Reglas** (`CLAUDE.md`): se ajustan entre los dos.

## Tres operaciones
- **Ingerir:** sumar una fuente y actualizar todo lo que toca.
- **Consultar:** preguntar y guardar las buenas respuestas.
- **Revisar:** buscar contradicciones, datos viejos y páginas sueltas.

## Ejemplo en este vault
[[closer-y-maidana|Closer y Maidana]] cruza dos fuentes que por separado no se comparan.
