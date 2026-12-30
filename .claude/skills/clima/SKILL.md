---
name: clima
description: Consulta el clima actual y el pronóstico de los próximos días para la ubicación local del usuario (detectada por IP) o para cualquier ciudad o coordenadas. Usar cuando el usuario pregunte por el clima, el tiempo, la temperatura, si va a llover, el pronóstico, o invoque /clima.
---

# Clima

Obtiene el clima con la API pública de [Open-Meteo](https://open-meteo.com/) (gratis, sin API key) mediante el script `scripts/clima.py` (solo usa la biblioteca estándar de Python 3).

## Cómo usarla

1. Determina la ubicación:
   - Si el usuario nombra una ciudad o lugar, pásala como argumento.
   - Si da coordenadas, usa `--lat` y `--lon`.
   - Si no indica nada ("¿qué clima hace?"), ejecuta sin argumentos: se detecta la ubicación por IP.
2. Ejecuta el script (ruta relativa a la raíz del proyecto):

   ```bash
   python3 .claude/skills/clima/scripts/clima.py                    # ubicación local por IP
   python3 .claude/skills/clima/scripts/clima.py "Medellín"         # por nombre
   python3 .claude/skills/clima/scripts/clima.py "Madrid" --dias 7  # pronóstico de 7 días (1-16)
   python3 .claude/skills/clima/scripts/clima.py --lat 4.61 --lon -74.08
   python3 .claude/skills/clima/scripts/clima.py "Lima" --json      # datos crudos para análisis
   ```

3. Responde en español con un resumen breve: condición actual, temperatura y sensación térmica, y lo relevante del pronóstico (lluvia, máximas/mínimas, UV alto). Si la pregunta es concreta ("¿llevo paraguas mañana?"), contesta eso directamente usando los datos.

## Notas

- La detección por IP (ipinfo.io) es aproximada, sobre todo con VPN; menciona la ubicación detectada para que el usuario pueda corregirla.
- El geocodificador devuelve el primer resultado para el nombre. Si es ambiguo (p. ej. "Córdoba") y la ubicación mostrada no es la esperada, usa coordenadas con `--lat`/`--lon`.
- Unidades: °C, km/h, mm. Para otras unidades usa `--json` y convierte.
