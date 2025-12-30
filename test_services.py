import requests
import json

def test_services_stats():
    try:
        with open('credentials.json', 'r') as f:
            creds = json.load(f)
        
        base_url = creds['EASYPANEL_URL'].rstrip('/')
        api_key = creds['EASYPANEL_API_KEY']
        url = f"{base_url}/api/trpc/monitor.getMonitorTableData?batch=1&input=%7B%220%22%3A%7B%22json%22%3Anull%7D%7D"
        headers = {"Authorization": api_key, "Content-Type": "application/json"}
        
        print(f"Obteniendo datos...")
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            services = data[0].get('result', {}).get('data', {}).get('json', [])
            with open('service_check.log', 'w', encoding='utf-8') as f:
                if services:
                    for i in range(min(10, len(services))):
                        f.write(f"--- SERVICIO {i} ---\n")
                        f.write(json.dumps(services[i], indent=2) + "\n")
                else:
                    f.write("No se encontraron servicios.\n")
            print("Escrito en service_check.log")
        else:
            print(f"Error {response.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_services_stats()
