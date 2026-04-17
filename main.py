"""
Paautin Proxy — FastAPI
Actúa como proxy CORS entre el dashboard (browser) y la API de Paautin.
Cachea respuestas 5 min para no saturar la API de origen.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import time
import hashlib
import json
import os

app = FastAPI(title="Paautin Proxy", version="1.0.0")

# ── CORS ── permite cualquier origen (ajusta en producción si quieres restringir)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ── Config ──────────────────────────────────────────────────────────────────
PAAUTIN_BASE = "http://api-ext-paautin.haintech.cl/nr/claro/stats"
PAAUTIN_TOKEN = os.getenv("PAAUTIN_TOKEN", "tNix3AFJd7pYc5bNRvQ28kKKes6mfpwS")
CACHE_TTL = int(os.getenv("CACHE_TTL_SECONDS", "300"))   # 5 min por defecto

# ── Cache en memoria (simple, single-process) ────────────────────────────────
_cache: dict[str, tuple[float, any]] = {}

def cache_key(fecha_inicio: str, fecha_fin: str) -> str:
    raw = f"{fecha_inicio}|{fecha_fin}"
    return hashlib.md5(raw.encode()).hexdigest()

def cache_get(key: str):
    if key in _cache:
        ts, data = _cache[key]
        if time.time() - ts < CACHE_TTL:
            return data
        del _cache[key]
    return None

def cache_set(key: str, data):
    _cache[key] = (time.time(), data)

# ── Rutas ────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "ok", "service": "Paautin Proxy", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy", "cache_entries": len(_cache)}


@app.get("/stats")
async def get_stats(
    fechaInicio: str = Query(..., description="Fecha inicio YYYY-MM-DD"),
    fechaFin: str = Query(..., description="Fecha fin YYYY-MM-DD"),
):
    """
    Proxy hacia la API de Paautin con caché de 5 minutos.
    Ejemplo: GET /stats?fechaInicio=2026-04-14&fechaFin=2026-04-17
    """
    key = cache_key(fechaInicio, fechaFin)
    cached = cache_get(key)
    if cached is not None:
        return JSONResponse(content=cached, headers={"X-Cache": "HIT"})

    url = PAAUTIN_BASE
    params = {
        "token": PAAUTIN_TOKEN,
        "fechaInicio": fechaInicio,
        "fechaFin": fechaFin,
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Timeout al conectar con la API de Paautin")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code,
                            detail=f"Error de la API de Paautin: {e.response.text[:200]}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error de conexión: {str(e)}")

    try:
        data = resp.json()
    except Exception:
        # Si no es JSON, devolver texto plano envuelto
        data = {"raw": resp.text}

    cache_set(key, data)
    return JSONResponse(content=data, headers={"X-Cache": "MISS"})


@app.delete("/cache")
def clear_cache():
    """Limpia el caché en memoria (útil para forzar actualización)."""
    count = len(_cache)
    _cache.clear()
    return {"cleared": count}
