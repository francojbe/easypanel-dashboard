import requests
import json
import sys

def test_connection():
    try:
        with open('credentials.json', 'r') as f:
            creds = json.load(f)
        
        base_url = creds['EASYPANEL_URL'].rstrip('/')
        api_key = creds['EASYPANEL_API_KEY']
        
        # Endpoint for system stats based on research
        url = f"{base_url}/api/trpc/monitor.getSystemStats?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
        
        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }
        
        print(f"Probando conexión a {base_url}...")
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print("Respuesta completa:", json.dumps(data, indent=2))
            print("✅ Conexión exitosa!")
            
            # Check if we got stats
            stats = data[0].get('result', {}).get('data', {}).get('json', {})
            if stats:
                print("📊 Datos recibidos correctamente:")
                cpu = stats.get('cpu', {}).get('usage', 'N/A')
                mem = stats.get('memory', {}).get('usagePercent', 'N/A')
                disk = stats.get('disk', {}).get('usagePercent', 'N/A')
                print(f"   - CPU: {cpu}%")
                print(f"   - Memoria: {mem}%")
                print(f"   - Disco: {disk}%")
                return True
            else:
                print("⚠️ Conexión establecida pero no se recibieron datos de rendimiento.")
                return False
        else:
            print(f"❌ Error de conexión: {response.status_code}")
            print(f"Respuesta: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error inesperado: {str(e)}")
        return False

if __name__ == "__main__":
    test_connection()
