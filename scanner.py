import socket


# CONFIGURACIÓN
#Si utilizamos la misma pc usaremos 'localhost'
#Pero si usamos otra pc para acceder al backend debemos usar la ip de la pc que esté corriendo el backend
HOST_DESTINO = 'localhost'
PUERTO_DESTINO = 65432  # Este puerto debe coincidir con el que abriremos en C#


def iniciar_escaner():
    print(f"--- SIMULADOR DE ESCÁNER LÁSER ---")
    print(f"Conectando a la Caja (C#) en {HOST_DESTINO}:{PUERTO_DESTINO}...")

    try:
        # Creamos el socket TCP/IP
        # AF_INET = IPv4, SOCK_STREAM = TCP
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:

            # Intentamos conectar (Si C# no está abierto, esto fallará)
            s.connect((HOST_DESTINO, PUERTO_DESTINO))
            print("✅ ¡CONEXIÓN ESTABLECIDA CON LA CAJA!")
            print("Escribe un código de barras y presiona ENTER para 'escanear'.")
            print("Escribe 'salir' para cerrar.\n")

            while True:
                # 1. Simular lectura del láser (Input de teclado)
                codigo = input(">> Escanear Código: ")

                if codigo.lower() == 'salir':
                    break

                if not codigo:
                    continue

                # 2. Enviar datos por la red
                # Convertimos el string a bytes antes de enviar
                try:
                    s.sendall(codigo.encode('utf-8'))
                    print(f"   [Enviado] -> {codigo}")
                except Exception as e:
                    print(f"❌ Error al enviar datos: {e}")
                    break

    except ConnectionRefusedError:
        print(f"❌ NO SE PUDO CONECTAR.")
        print(f"Asegúrate de que la aplicación C# (La Caja) esté abierta y escuchando.")
    except Exception as e:
        print(f"❌ Ocurrió un error inesperado: {e}")
    finally:
        print("\n--- Simulador apagado ---")


if __name__ == "__main__":
    iniciar_escaner()