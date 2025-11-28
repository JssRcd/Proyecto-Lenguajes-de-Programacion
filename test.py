import requests

url = "http://127.0.0.1:5000/productos"

print("1. Probando LISTAR productos...")
try:
    res = requests.get(url)
    if res.status_code == 200:
        print(f"✅ Éxito. Productos encontrados: {len(res.json())}")
    else:
        print(f"❌ Error: {res.status_code}")
except Exception as e:
    print(f"❌ El servidor parece apagado: {e}")