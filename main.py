from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import httpx
import json
import uvicorn
import os
import sqlite3
import asyncio
import time
from contextlib import asynccontextmanager

# Database setup
DB_NAME = "metrics.db"

from pydantic import BaseModel

class Settings(BaseModel):
    url: str
    key: str

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Tabla para métricas
    c.execute('''CREATE TABLE IF NOT EXISTS system_metrics
                 (timestamp REAL, cpu REAL, memory_percent REAL, disk_percent REAL, net_in_total REAL, net_out_total REAL)''')
    # Tabla para configuración
    c.execute('''CREATE TABLE IF NOT EXISTS settings
                 (id INTEGER PRIMARY KEY CHECK (id = 1), url TEXT, key TEXT)''')
    conn.commit()
    conn.close()

def get_creds():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT url, key FROM settings WHERE id = 1")
    row = c.fetchone()
    conn.close()
    if row:
        return {'EASYPANEL_URL': row[0], 'EASYPANEL_API_KEY': row[1]}
    return None

def save_metric(cpu, mem, disk, net_in, net_out):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO system_metrics VALUES (?, ?, ?, ?, ?, ?)", 
              (time.time(), cpu, mem, disk, net_in, net_out))
    conn.commit()
    conn.close()

# Helper para obtener datos (refactorizado)
async def fetch_easypanel_data():
    creds = get_creds()
    if not creds:
        raise Exception("Configuration missing")
        
    base_url = creds['EASYPANEL_URL'].rstrip('/')
    api_key = creds['EASYPANEL_API_KEY']
    
    url = f"{base_url}/api/trpc/monitor.getSystemStats?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
    headers = {"Authorization": api_key}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=5.0)
            if response.status_code != 200:
                raise Exception(f"API Error: {response.status_code}")
            return response.json()[0]['result']['data']['json']
        except Exception as e:
            raise e

# Background Task
async def record_metrics_loop():
    print("🚀 Iniciando grabación de historial en base de datos...")
    while True:
        try:
            raw = await fetch_easypanel_data()
            
            cpu = raw['cpuInfo']['usedPercentage']
            mem = raw['memInfo']['usedMemPercentage']
            disk = float(raw['diskInfo']['usedPercentage'])
            net_in = raw['network']['inputMb']
            net_out = raw['network']['outputMb']
            
            save_metric(cpu, mem, disk, net_in, net_out)
        except Exception as e:
            print(f"⚠️ Error guardando métricas (reintentando en 60s): {e}")
        
        await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Iniciar tarea en background
    task = asyncio.create_task(record_metrics_loop())
    yield
    # Al cerrar
    task.cancel()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    with open('dashboard.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.post("/api/settings")
async def save_settings(settings: Settings):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO settings (id, url, key) VALUES (1, ?, ?)", (settings.url, settings.key))
    conn.commit()
    conn.close()
    return {"status": "saved"}

@app.get("/api/settings")
async def get_settings_status():
    creds = get_creds()
    return {"configured": creds is not None, "url": creds['EASYPANEL_URL'] if creds else ""}

@app.delete("/api/settings")
async def clear_settings():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM settings WHERE id = 1")
    conn.commit()
    conn.close()
    return {"status": "cleared"}

@app.get("/api/history")
async def get_history(minutes: int = 60):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Filter by time window
    cutoff = time.time() - (minutes * 60)
    c.execute("SELECT timestamp, cpu, memory_percent, net_in_total, net_out_total FROM system_metrics WHERE timestamp > ? ORDER BY timestamp DESC", (cutoff,))
    data = c.fetchall()
    conn.close()
    
    # Formatear para frontend
    return {
        "history": [{
            "timestamp": row[0],
            "cpu": row[1],
            "memory": row[2],
            "net_in": row[3],
            "net_out": row[4]
        } for row in reversed(data)]
    }

@app.get("/api/stats")
async def get_stats():
    try:
        raw_stats = await fetch_easypanel_data()
            
        # Formateamos los datos para el frontend
        stats = {
            "cpu": {
                "usage": raw_stats['cpuInfo']['usedPercentage'],
                "load": raw_stats['cpuInfo']['loadavg'],
                "cores": raw_stats['cpuInfo']['count']
            },
            "memory": {
                "total": raw_stats['memInfo']['totalMemMb'],
                "used": raw_stats['memInfo']['usedMemMb'],
                "percentage": raw_stats['memInfo']['usedMemPercentage']
            },
            "disk": {
                "total": raw_stats['diskInfo']['totalGb'],
                "used": raw_stats['diskInfo']['usedGb'],
                "percentage": float(raw_stats['diskInfo']['usedPercentage'])
            },
            "network": {
                "input": raw_stats['network']['inputMb'],
                "output": raw_stats['network']['outputMb']
            },
            "uptime": raw_stats['uptime']
        }
        return stats
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/services")
async def get_services():
    try:
        creds = get_creds()
        base_url = creds['EASYPANEL_URL'].rstrip('/')
        api_key = creds['EASYPANEL_API_KEY']
        
        url = f"{base_url}/api/trpc/monitor.getMonitorTableData?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
        headers = {"Authorization": api_key}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            if response.status_code != 200:
                return []
            
            data = response.json()
            raw_services = data[0]['result']['data']['json']
            
            services = []
            for s in raw_services:
                stats = s.get('stats', {})
                cpu = stats.get('cpu', {}).get('percent', 0)
                mem_usage = stats.get('memory', {}).get('usage', 0) / (1024 * 1024) # MB
                mem_percent = stats.get('memory', {}).get('percent', 0)
                net_in = stats.get('network', {}).get('in', 0) / (1024 * 1024) # MB
                net_out = stats.get('network', {}).get('out', 0) / (1024 * 1024) # MB
                
                # Intentamos derivar un nombre de servicio más preciso desde el containerName
                # Formato típico: projectName_serviceName.1.xyz o similar
                container_name = s.get('containerName', '')
                project_name = s.get('projectName', '')
                service_name = s.get('serviceName', '')

                # Lógica especial para limpiar nombres extraños
                # Si el serviceName es igual al projectName (o variantes), intentamos extraer algo mejor del containerName
                # Ejemplo: project="ia", service="odontologia", container="ia_odontologia_n8n.1..."
                # Queremos que service sea "n8n" y project sea "ia_odontologia" (o al menos que se vea mejor)

                real_service_name = service_name

                if container_name:
                    # Dividimos por puntos para quitar sufijos de docker (.1.xyz)
                    base_parts = container_name.split('.')[0]
                    # Si el container name incluye el project name + servicio
                    # Ejemplo: ia_odontologia_n8n
                    
                    # Caso específico detectado por el usuario: ia_odontologia
                    if project_name == 'ia' and 'odontologia' in service_name:
                        # En este caso parece que el "proyecto real" es ia_odontologia y el servicio es lo que sigue
                         parts = base_parts.split('_')
                         # Si es ia_odontologia_n8n -> parts = ['ia', 'odontologia', 'n8n']
                         if len(parts) >= 3 and parts[0] == 'ia' and parts[1] == 'odontologia':
                             real_service_name = '_'.join(parts[2:])
                             project_name = 'ia_odontologia' # Ajuste visual
                    
                    # Intento genérico de limpieza si el nombre del servicio es muy generico o repite el proyecto
                    elif base_parts.startswith(f"{project_name}_"):
                        potential_service = base_parts[len(project_name)+1:]
                        if potential_service and potential_service != service_name:
                             # A veces serviceName es 'app' o algo generico en la API
                             real_service_name = potential_service

                services.append({
                    "id": s.get('id'),
                    "project": project_name,
                    "service": real_service_name,
                    "cpu": cpu,
                    "memory": mem_usage,
                    "memory_percent": mem_percent,
                    "net_in": net_in,
                    "net_out": net_out
                })
            
            # Sort by CPU descending
            services.sort(key=lambda x: x['cpu'], reverse=True)
            return services
    except Exception:
        return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
