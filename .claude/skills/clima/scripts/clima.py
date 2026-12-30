#!/usr/bin/env python3
"""Consulta el clima actual y el pronóstico usando Open-Meteo (sin API key).

Uso:
  python3 clima.py                 # detecta la ubicación por IP
  python3 clima.py "Bogotá"        # busca la ciudad por nombre
  python3 clima.py "Madrid" --dias 5
  python3 clima.py --lat 4.61 --lon -74.08
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "clima-skill/1.0"}

WMO = {
    0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nublado", 3: "Nublado",
    45: "Niebla", 48: "Niebla con escarcha",
    51: "Llovizna ligera", 53: "Llovizna moderada", 55: "Llovizna intensa",
    56: "Llovizna helada ligera", 57: "Llovizna helada intensa",
    61: "Lluvia ligera", 63: "Lluvia moderada", 65: "Lluvia intensa",
    66: "Lluvia helada ligera", 67: "Lluvia helada intensa",
    71: "Nevada ligera", 73: "Nevada moderada", 75: "Nevada intensa", 77: "Granizo fino",
    80: "Chubascos ligeros", 81: "Chubascos moderados", 82: "Chubascos violentos",
    85: "Chubascos de nieve ligeros", 86: "Chubascos de nieve intensos",
    95: "Tormenta", 96: "Tormenta con granizo ligero", 99: "Tormenta con granizo fuerte",
}


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def geocodificar(nombre):
    q = urllib.parse.urlencode({"name": nombre, "count": 1, "language": "es", "format": "json"})
    data = get_json(f"https://geocoding-api.open-meteo.com/v1/search?{q}")
    res = (data.get("results") or [None])[0]
    if not res:
        sys.exit(f"No se encontró la ubicación: {nombre}")
    etiqueta = ", ".join(x for x in (res.get("name"), res.get("admin1"), res.get("country")) if x)
    return res["latitude"], res["longitude"], etiqueta


def ubicacion_por_ip():
    data = get_json("https://ipinfo.io/json")
    lat, lon = (float(v) for v in data["loc"].split(","))
    etiqueta = ", ".join(x for x in (data.get("city"), data.get("region"), data.get("country")) if x)
    return lat, lon, etiqueta + " (detectada por IP)"


def main():
    p = argparse.ArgumentParser(description="Clima actual y pronóstico (Open-Meteo)")
    p.add_argument("lugar", nargs="?", help="Ciudad o lugar (opcional)")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--dias", type=int, default=3, help="Días de pronóstico (1-16, por defecto 3)")
    p.add_argument("--json", action="store_true", help="Imprimir la respuesta cruda en JSON")
    a = p.parse_args()

    if a.lat is not None and a.lon is not None:
        lat, lon, etiqueta = a.lat, a.lon, f"{a.lat}, {a.lon}"
    elif a.lugar:
        lat, lon, etiqueta = geocodificar(a.lugar)
    else:
        lat, lon, etiqueta = ubicacion_por_ip()

    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "timezone": "auto",
        "forecast_days": max(1, min(a.dias, 16)),
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                   "precipitation,weather_code,wind_speed_10m,wind_direction_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_probability_max,precipitation_sum,uv_index_max",
    })
    data = get_json(f"https://api.open-meteo.com/v1/forecast?{q}")

    if a.json:
        print(json.dumps({"ubicacion": etiqueta, **data}, ensure_ascii=False, indent=2))
        return

    c = data["current"]
    print(f"📍 {etiqueta}  (zona horaria: {data.get('timezone')})")
    print(f"🕒 {c['time']}")
    print(f"Ahora: {WMO.get(c['weather_code'], c['weather_code'])}, "
          f"{c['temperature_2m']} °C (sensación {c['apparent_temperature']} °C)")
    print(f"Humedad {c['relative_humidity_2m']} % · Viento {c['wind_speed_10m']} km/h "
          f"({c['wind_direction_10m']}°) · Precipitación {c['precipitation']} mm")
    print("\nPronóstico:")
    d = data["daily"]
    for i, fecha in enumerate(d["time"]):
        print(f"  {fecha}: {WMO.get(d['weather_code'][i], d['weather_code'][i])}, "
              f"{d['temperature_2m_min'][i]}–{d['temperature_2m_max'][i]} °C, "
              f"lluvia {d['precipitation_probability_max'][i]} % ({d['precipitation_sum'][i]} mm), "
              f"UV {d['uv_index_max'][i]}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as e:
        sys.exit(f"Error de red al consultar el clima: {e}")
