import socket
import threading


class SocketClient:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.client_socket = None

    def conectar(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))

            # Iniciamos un hilo para escuchar mensajes del servidor sin congelar la UI
            hilo_escucha = threading.Thread(target=self.escuchar_servidor)
            hilo_escucha.daemon = True
            hilo_escucha.start()
            return True
        except Exception as e:
            print(f"No se pudo conectar al Socket: {e}")
            return False

    def enviar_mensaje(self, mensaje):
        if self.client_socket:
            try:
                self.client_socket.send(mensaje.encode('utf-8'))
            except:
                print("Error enviando mensaje socket")

    def escuchar_servidor(self):
        while True:
            try:
                data = self.client_socket.recv(1024)
                if not data: break
                print(f"Servidor dice: {data.decode('utf-8')}")
            except:
                break