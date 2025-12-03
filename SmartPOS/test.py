import socket
import requests
import sys

# --- CONFIGURACIÓN ---
API_HOST = "localhost"
API_PORT = 5099        # <--- CAMBIA ESTO POR EL PUERTO QUE DICE RIDER (HTTP)
SOCKET_PORT = 8888     # El puerto hardcodeado en tu C#

def probar_api():
    url = f"http://{API_HOST}:{API_PORT}/api/productos"
    print(f"\n1. Probando API REST en {url}...")
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print(f"   ✅ ÉXITO: La API respondió (Productos encontrados: {len(response.json())})")
        else:
            print(f"   ❌ ERROR: La API respondió con código {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("   ❌ FALLO: No se pudo conectar. Verifica el PUERTO y que el servidor C# esté corriendo.")
    except Exception as e:
        print(f"   ❌ EXCEPCIÓN: {e}")

def probar_socket():
    print(f"\n2. Probando Socket TCP en {API_HOST}:{SOCKET_PORT}...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        result = s.connect_ex((API_HOST, SOCKET_PORT))
        if result == 0:
            print("   ✅ ÉXITO: Conexión al Socket establecida.")
            s.close()
        else:
            print(f"   ❌ FALLO: Código de error {result} (Generalmente puerto cerrado o bloqueado).")
    except Exception as e:
        print(f"   ❌ EXCEPCIÓN: {e}")

if __name__ == "__main__":
    print("--- INICIANDO DIAGNÓSTICO ---")
    probar_api()
    probar_socket()
    print("\n-----------------------------")