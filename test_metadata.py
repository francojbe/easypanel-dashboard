import requests
import json

def test_metadata():
    try:
        with open('credentials.json', 'r') as f:
            creds = json.load(f)
        
        base_url = creds['EASYPANEL_URL'].rstrip('/')
        api_key = creds['EASYPANEL_API_KEY']
        
        # Intentamos obtener la lista de proyectos para ver si hay "Display Names"
        # Probaos endpoints comunes de tRPC
        endpoints = [
            "trpc/project.list",
            "trpc/projects.list",
            "trpc/project.getAll",
            "trpc/service.list" # A veces los servicios están listados aparte
        ]
        
        headers = {"Authorization": api_key, "Content-Type": "application/json"}
        
        for ep in endpoints:
            url = f"{base_url}/api/{ep}?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
            print(f"Probando {ep}...")
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                print(f"✅ ÉXITO con {ep}")
                data = response.json()
                with open(f'metadata_{ep.split("/")[-1]}.json', 'w', encoding='utf-8') as f:
                    f.write(json.dumps(data, indent=2))
                return # Si encontramos uno, paramos para analizar
            else:
                print(f"❌ Falló {ep}: {response.status_code}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_metadata()
