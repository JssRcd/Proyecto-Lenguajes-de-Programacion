import requests
import json

class APIService:
    def __init__(self):

        self.base_url = "http://localhost:5099/api"

    def obtener_productos(self):
        try:
            response = requests.get(f"{self.base_url}/productos")
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error API: {e}")
            return []

    def buscar_producto(self, codigo):
        try:
            response = requests.get(f"{self.base_url}/productos/buscar/{codigo}")
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def crear_producto(self, codigo, nombre, precio, stock):
        data = {
            "codigoBarras": codigo,
            "nombre": nombre,
            "precio": float(precio),
            "stock": int(stock),
            "fechaCreacion": "2023-01-01T00:00:00"
        }
        try:
            # POST: Enviar datos al servidor
            headers = {'Content-Type': 'application/json'}
            response = requests.post(f"{self.base_url}/productos", data=json.dumps(data), headers=headers)
            return response.status_code == 201 # 201 significa "Creado"
        except Exception as e:
            print(f"Error creando producto: {e}")
            return False

# ... (métodos anteriores) ...

    def registrar_venta(self, usuario_id, total, detalles):
        # Construimos el JSON tal cual lo espera C#
        data = {
            "usuarioId": usuario_id,
            "total": float(total),
            "detalles": detalles # Lista de diccionarios
        }
        try:
            headers = {'Content-Type': 'application/json'}
            # POST al controlador de Ventas que creamos antes
            response = requests.post(f"{self.base_url}/ventas", data=json.dumps(data), headers=headers)
            return response.status_code == 201 # 201 = Created
        except Exception as e:
            print(f"Error registrando venta: {e}")
            return False