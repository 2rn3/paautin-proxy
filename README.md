# Paautin Proxy

Proxy CORS para el dashboard Paautin. Sirve como intermediario entre el navegador y la API de Paautin, añadiendo caché de 5 minutos.

## Arquitectura

```
Browser (Dashboard) → Proxy (Railway) → API Paautin
```

## Deploy en Railway (recomendado, gratis)

### 1. Crear cuenta
Ir a [railway.app](https://railway.app) y registrarse con GitHub.

### 2. Crear proyecto desde GitHub

```bash
# Sube este código a un repositorio GitHub
git init
git add .
git commit -m "Paautin proxy inicial"
git remote add origin https://github.com/TU_USUARIO/paautin-proxy.git
git push -u origin main
```

### 3. Conectar Railway
1. En Railway → **New Project** → **Deploy from GitHub repo**
2. Seleccionar el repositorio `paautin-proxy`
3. Railway detecta automáticamente el `Procfile`

### 4. Variables de entorno en Railway
En el panel del proyecto → **Variables** → agregar:

| Variable | Valor |
|----------|-------|
| `PAAUTIN_TOKEN` | `tNix3AFJd7pYc5bNRvQ28kKKes6mfpwS` |
| `CACHE_TTL_SECONDS` | `300` |

### 5. Obtener la URL pública
Railway asigna una URL tipo:
```
https://paautin-proxy-production-xxxx.up.railway.app
```

---

## Uso del proxy

### Endpoint principal
```
GET /stats?fechaInicio=2026-04-14&fechaFin=2026-04-17
```

### Health check
```
GET /health
```

### Limpiar caché manualmente
```
DELETE /cache
```

### Documentación automática (Swagger)
```
GET /docs
```

---

## Desarrollo local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Copiar variables de entorno
cp .env.example .env

# Iniciar servidor
uvicorn main:app --reload --port 8000
```

Accede a `http://localhost:8000/docs` para ver la API interactiva.

---

## Alternativas de deploy gratuito

| Plataforma | Límite free | Tiempo de arranque |
|------------|-------------|-------------------|
| **Railway** | 500 hs/mes | ~1s (siempre activo) |
| **Render** | 750 hs/mes | ~30s (spin-up en frío) |
| **Fly.io** | 3 VMs shared | ~1s |

Railway es la más cómoda para este caso.
