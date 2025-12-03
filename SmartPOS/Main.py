import tkinter as tk
from SocketService import SocketClient
from UiWindow import LoginWindow, MainWindow


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.socket_client = SocketClient()

        # Intentar conectar al socket al iniciar
        if self.socket_client.conectar():
            print("Conectado al servidor de Sockets C#")
        else:
            print("Advertencia: Servidor de Sockets no disponible")

        # Iniciar con Login
        self.login_window = LoginWindow(self.root, self.iniciar_principal)

        self.root.mainloop()

    def iniciar_principal(self, usuario):
        # Limpiar ventana actual (Login) para cargar la nueva
        for widget in self.root.winfo_children():
            widget.destroy()

        # Cargar Ventana Principal
        MainWindow(self.root, usuario, self.socket_client)


if __name__ == "__main__":
    App()