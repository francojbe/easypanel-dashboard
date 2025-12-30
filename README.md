# 📊 Easypanel Dashboard Monitor

Dashboard en tiempo real para monitorear tu servidor Easypanel con métricas de sistema y servicios.

![Dashboard Preview](https://img.shields.io/badge/FastAPI-0.109.0-009688?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python)

## ✨ Características

- 📈 **Métricas en Tiempo Real**: CPU, Memoria, Disco y Red
- 📊 **Gráficos Históricos**: Visualiza tendencias de hasta 24 horas
- 🔧 **Monitor de Servicios**: Ve el consumo de cada servicio/contenedor
- 💾 **Persistencia**: Guarda métricas en SQLite
- 🎨 **UI Moderna**: Dashboard responsive con diseño glassmorphism

## 🚀 Instalación Rápida

### Requisitos Previos
- Python 3.11 o superior
- Cuenta de Easypanel con API Key

### Pasos

1. **Clonar el repositorio**
```bash
git clone https://github.com/TU_USUARIO/easypanel-dashboard.git
cd easypanel-dashboard
```

2. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

3. **Ejecutar la aplicación**
```bash
python main.py
```

4. **Abrir en el navegador**
```
http://localhost:8001
```

## ⚙️ Configuración

Al abrir el dashboard por primera vez, deberás configurar:

1. **URL de Easypanel**: La URL de tu panel (ej: `https://panel.tudominio.com`)
2. **API Key**: Tu clave API de Easypanel

### ¿Cómo obtener tu API Key de Easypanel?

1. Accede a tu panel de Easypanel
2. Ve a **Settings** → **API Keys**
3. Crea una nueva API Key
4. Copia la key y pégala en el dashboard

## 📁 Estructura del Proyecto

```
easypanel-dashboard/
├── main.py              # Backend FastAPI
├── dashboard.html       # Frontend del dashboard
├── requirements.txt     # Dependencias Python
├── metrics.db          # Base de datos SQLite (se crea automáticamente)
└── README.md           # Este archivo
```

## 🐳 Docker (Opcional)

Si prefieres usar Docker:

```bash
# Construir imagen
docker build -t easypanel-dashboard .

# Ejecutar contenedor
docker run -p 8001:8001 -v $(pwd)/metrics.db:/app/metrics.db easypanel-dashboard
```

## 🔒 Seguridad

⚠️ **IMPORTANTE**: 
- Nunca compartas tu `credentials.json` o `metrics.db`
- Mantén tu API Key segura
- El archivo `.gitignore` ya está configurado para proteger estos archivos

## 🛠️ Desarrollo

### Ejecutar en modo desarrollo
```bash
uvicorn main:app --reload --port 8001
```

### Endpoints API disponibles

- `GET /` - Dashboard HTML
- `GET /api/stats` - Métricas actuales del sistema
- `GET /api/services` - Lista de servicios y su consumo
- `GET /api/history?minutes=60` - Histórico de métricas
- `POST /api/settings` - Guardar configuración
- `GET /api/settings` - Obtener estado de configuración
- `DELETE /api/settings` - Limpiar configuración

## 🤝 Contribuir

Las contribuciones son bienvenidas! Si encuentras un bug o tienes una idea:

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 🙏 Créditos

Desarrollado con ❤️ usando:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Chart.js](https://www.chartjs.org/)
- [Easypanel API](https://easypanel.io/)

---

**¿Preguntas o problemas?** Abre un [issue](https://github.com/TU_USUARIO/easypanel-dashboard/issues)
