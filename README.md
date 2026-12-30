# SLER — Sistema de Lectura y Escritura Recíproca

> **Lectura rápida, ergonomía visual y procesamiento fonético del español:** Especificación abierta y API REST para transformar texto lineal tradicional al formato **SLER** (*bustrofedón alterno con división silábica estricta*).

- **Conversor web en vivo:** [https://vercel.app](https://vercel.app)
- **Guía directa para modelos de IA (`llms.txt`):** [https://vercel.app](https://vercel.app)

---

## ¿Qué problema resuelve el formato SLER?

En la lectura tradicional, al terminar cada renglón en el margen derecho, el ojo humano debe realizar un salto largo de retorno (*barrido sacádico*) hasta el margen izquierdo de la línea siguiente. Este movimiento repetitivo provoca pérdida de renglón, fatiga ocular y frena la velocidad de lectura.

El modelo **SLER** elimina esos saltos bruscos mediante un **recorrido continuo en zigzag (bustrofedón)** que mantiene la vista en el mismo margen al cambiar de línea, respetando en todo momento la **unidad fonética y silábica** del idioma español.

---

## Principios Lingüísticos y de Legibilidad

1. **Flujo bidireccional alterno (Bustrofedón):**
   - **Líneas impares (1, 3, 5...):** Lectura estándar de izquierda a derecha.
   - **Líneas pares (2, 4, 6...):** Orden de palabras invertido (derecha a izquierda) alineado al margen derecho, conservando la orientación normal de las letras dentro de cada palabra para un reconocimiento léxico inmediato.
2. **División silábica estricta en español:**
   - Cuando una palabra excede el ancho de columna, el motor fonético aplica reglas de silabeo del español (respetando diptongos, hiatos y grupos consonánticos inseparables como `tr`, `pl`, `rr`) para cortar únicamente en fronteras silábicas válidas con guion (`-`), evitando mutilar letras aisladas.
3. **Puntuación direccional coherente:**
   - En las líneas de retorno, los signos de puntuación preceden a la palabra en el sentido del recorrido visual y los signos dobles de apertura y cierre (`¡!`, `¿?`, `()`, `«»`) se invierten en espejo para mantener la continuidad sintáctica.

---

## Uso de la API REST

La API está abierta mediante CORS para integrarse en lectores digitales, aplicaciones educativas, herramientas de accesibilidad o flujos automatizados de IA.

### Convertir texto a SLER
- **Endpoint:** `POST https://vercel.app`
- **Headers:** `Content-Type: application/json`

**Ejemplo de petición (JSON):**
```json
{
  "texto": "La lectura recíproca elimina los saltos oculares de retorno y preserva la unidad silábica en cada renglón.",
  "ancho_linea": 58
}
```

**Ejemplo de respuesta (JSON):**
```json
{
  "formato": "SLER-Silabico-v1",
  "ancho_linea": 58,
  "total_lineas": 2,
  "resultado_texto": "La lectura recíproca elimina los saltos oculares de re-\n      .renglón cada en silábica unidad la preserva y -torno",
  "lineas": [
    "La lectura recíproca elimina los saltos oculares de re-",
    "      .renglón cada en silábica unidad la preserva y -torno"
  ]
}
```

---

## Integración para Agentes y Modelos de Lenguaje (IA)

Este repositorio y su servidor en producción exponen la especificación del modelo en texto plano a través de [`/llms.txt`](https://vercel.app), permitiendo que cualquier asistente o rastreador de IA comprenda las reglas fonéticas de SLER y consuma el servicio directamente.
