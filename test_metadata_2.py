import requests
import json

def test_metadata_2():
    try:
        with open('credentials.json', 'r') as f:
            creds = json.load(f)
        
        base_url = creds['EASYPANEL_URL'].rstrip('/')
        api_key = creds['EASYPANEL_API_KEY']
        
        # Más opciones probables
        endpoints = [
            "trpc/project.getProjects", 
            "trpc/projects.getProjects",
            "trpc/input.getProjects"
        ]
        
        headers = {"Authorization": api_key, "Content-Type": "application/json"}
        
        for ep in endpoints:
            url = f"{base_url}/api/{ep}?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
            print(f"Probando {ep}...")
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                print(f"✅ ÉXITO con {ep}")
                data = response.json()
                print(json.dumps(data, indent=2))
                return
            else:
                print(f"❌ Falló {ep}: {response.status_code}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_metadata_2()
