import tkinter as tk
from tkinter import messagebox, ttk
from ApiService import APIService
from SocketService import SocketClient


class LoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("Login - Smart POS")
        self.root.geometry("300x250")

        tk.Label(root, text="Usuario:", font=("Arial", 12)).pack(pady=10)
        self.entry_user = tk.Entry(root)
        self.entry_user.pack()

        tk.Label(root, text="Contraseña:", font=("Arial", 12)).pack(pady=10)
        self.entry_pass = tk.Entry(root, show="*")
        self.entry_pass.pack()

        tk.Button(root, text="Ingresar", command=self.validar).pack(pady=20)

    def validar(self):
        # Aquí podrías validar contra la BD, por ahora simulamos
        user = self.entry_user.get()
        pwd = self.entry_pass.get()

        if user == "admin" and pwd == "1234":
            self.on_login_success(user)  # Callback para abrir la ventana principal
        else:
            messagebox.showerror("Error", "Credenciales incorrectas")


class MainWindow:
    def __init__(self, root, usuario, socket_client):
        self.root = root
        self.socket = socket_client
        self.api = APIService()
        self.root.title(f"Sistema POS - Usuario: {usuario}")
        self.root.geometry("800x600")

        # Notificar al servidor C# que entramos
        self.socket.enviar_mensaje(f"LOGIN: Usuario {usuario} ingresó al sistema.")

        # Menú Superior
        menubar = tk.Menu(root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Salir", command=root.quit)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        root.config(menu=menubar)

        # Título
        tk.Label(root, text="Inventario de Productos", font=("Arial", 18)).pack(pady=20)

        # Tabla de Productos
        self.tree = ttk.Treeview(root, columns=('ID', 'Codigo', 'Nombre', 'Precio', 'Stock'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Codigo', text='Código')
        self.tree.heading('Nombre', text='Producto')
        self.tree.heading('Precio', text='Precio')
        self.tree.heading('Stock', text='Stock')
        self.tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Botonera
        frame_botones = tk.Frame(root)
        frame_botones.pack(pady=10)

        tk.Button(frame_botones, text="Refrescar Inventario", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="+ Nuevo Producto", command=self.abrir_nuevo_producto, bg="blue",
                  fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Nueva Venta (POS)", command=self.abrir_ventas, bg="orange", fg="black").pack(
            side=tk.LEFT, padx=5)

    def abrir_ventas(self):
        # Pasamos el socket cliente a la ventana de ventas
        VentasWindow(self.root, self.socket)
    def abrir_nuevo_producto(self):
        ProductoForm(self.root, self.cargar_datos)

    def cargar_datos(self):
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Consumir API C#
        productos = self.api.obtener_productos()

        # Llenar tabla
        for p in productos:
            self.tree.insert('', tk.END,
                             values=(p['id'], p['codigoBarras'], p['nombre'], f"${p['precio']}", p['stock']))

class ProductoForm:
    def __init__(self, parent, callback_refresh):
        self.top = tk.Toplevel(parent)
        self.top.title("Nuevo Producto")
        self.top.geometry("300x300")
        self.callback_refresh = callback_refresh
        self.api = APIService()

        # Campos
        tk.Label(self.top, text="Código de Barras:").pack(pady=5)
        self.entry_codigo = tk.Entry(self.top)
        self.entry_codigo.pack()

        tk.Label(self.top, text="Nombre:").pack(pady=5)
        self.entry_nombre = tk.Entry(self.top)
        self.entry_nombre.pack()

        tk.Label(self.top, text="Precio:").pack(pady=5)
        self.entry_precio = tk.Entry(self.top)
        self.entry_precio.pack()

        tk.Label(self.top, text="Stock Inicial:").pack(pady=5)
        self.entry_stock = tk.Entry(self.top)
        self.entry_stock.pack()

        tk.Button(self.top, text="Guardar", command=self.guardar, bg="#4CAF50", fg="white").pack(pady=20)

    def guardar(self):
        codigo = self.entry_codigo.get()
        nombre = self.entry_nombre.get()
        precio = self.entry_precio.get()
        stock = self.entry_stock.get()

        if codigo and nombre and precio and stock:
            success = self.api.crear_producto(codigo, nombre, precio, stock)
            if success:
                messagebox.showinfo("Éxito", "Producto creado correctamente")
                self.callback_refresh() # Actualizar la tabla de atrás
                self.top.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar en el servidor")
        else:
            messagebox.showwarning("Atención", "Todos los campos son obligatorios")


class VentasWindow:
    def __init__(self, root, socket_client, usuario_id=1):
        self.top = tk.Toplevel(root)
        self.top.title("Terminal de Venta")
        self.top.geometry("900x600")

        self.socket = socket_client
        self.api = APIService()
        self.usuario_id = usuario_id  # Asumimos ID 1 (Admin) por defecto
        self.carrito = []  # Aquí guardaremos los productos temporales

        # --- UI DE BÚSQUEDA ---
        frame_busqueda = tk.Frame(self.top)
        frame_busqueda.pack(pady=20)

        tk.Label(frame_busqueda, text="Código de Producto:").pack(side=tk.LEFT)
        self.entry_codigo = tk.Entry(frame_busqueda, font=("Arial", 14))
        self.entry_codigo.pack(side=tk.LEFT, padx=10)
        self.entry_codigo.bind('<Return>', self.buscar_y_agregar)  # Enter para buscar

        tk.Button(frame_busqueda, text="Agregar", command=self.buscar_y_agregar).pack(side=tk.LEFT)

        # --- TABLA DEL CARRITO ---
        self.tree = ttk.Treeview(self.top, columns=('ID', 'Producto', 'Precio', 'Cantidad', 'Subtotal'),
                                 show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Producto', text='Producto')
        self.tree.heading('Precio', text='Precio')
        self.tree.heading('Cantidad', text='Cantidad')
        self.tree.heading('Subtotal', text='Subtotal')
        self.tree.pack(fill=tk.BOTH, expand=True, padx=20)

        # --- TOTAL Y BOTONES ---
        self.lbl_total = tk.Label(self.top, text="TOTAL: $0.00", font=("Arial", 24, "bold"), fg="green")
        self.lbl_total.pack(pady=20)

        btn_cobrar = tk.Button(self.top, text="COBRAR / FINALIZAR", font=("Arial", 14), bg="#4CAF50", fg="white",
                               command=self.finalizar_venta)
        btn_cobrar.pack(pady=10, fill=tk.X, padx=50)

    def buscar_y_agregar(self, event=None):
        codigo = self.entry_codigo.get()
        if not codigo: return

        # 1. Buscar en API
        producto = self.api.buscar_producto(codigo)

        if producto:
            # Lógica simple: Agregar 1 unidad o sumar si ya existe
            self.agregar_al_carrito(producto)
            self.entry_codigo.delete(0, tk.END)  # Limpiar campo
        else:
            messagebox.showwarning("No encontrado", "Producto no existe o sin conexión")

    def agregar_al_carrito(self, producto):
        # Buscar si ya está en carrito para solo sumar cantidad
        for item in self.carrito:
            if item['producto_id'] == producto['id']:
                item['cantidad'] += 1
                item['subtotal'] = item['cantidad'] * item['precio_unitario']
                self.actualizar_tabla()
                return

        # Si es nuevo
        nuevo_item = {
            "producto_id": producto['id'],
            "nombre": producto['nombre'],
            "precio_unitario": producto['precio'],
            "cantidad": 1,
            "subtotal": producto['precio']
        }
        self.carrito.append(nuevo_item)
        self.actualizar_tabla()

    def actualizar_tabla(self):
        # Limpiar
        for i in self.tree.get_children():
            self.tree.delete(i)

        total_global = 0
        for item in self.carrito:
            self.tree.insert('', tk.END, values=(item['producto_id'], item['nombre'], f"${item['precio_unitario']}",
                                                 item['cantidad'], f"${item['subtotal']}"))
            total_global += item['subtotal']

        self.lbl_total.config(text=f"TOTAL: ${total_global:.2f}")
        self.total_actual = total_global

    def finalizar_venta(self):
        if not self.carrito:
            return

        # 1. Preparar Payload para C#
        detalles_api = []
        for item in self.carrito:
            detalles_api.append({
                "productoId": item['producto_id'],
                "cantidad": item['cantidad'],
                "precioUnitario": item['precio_unitario'],
                "subtotal": item['subtotal']
            })

        # 2. Enviar a API (Web Service)
        exito = self.api.registrar_venta(self.usuario_id, self.total_actual, detalles_api)

        if exito:
            messagebox.showinfo("Éxito", "Venta guardada correctamente")

            # 3. Notificar por Socket (Requisito de Auditoría)
            mensaje_audit = f"VENTA: Se vendieron ${self.total_actual} (Usuario {self.usuario_id})"
            self.socket.enviar_mensaje(mensaje_audit)

            self.top.destroy()
        else:
            messagebox.showerror("Error", "Fallo al guardar venta (¿Stock insuficiente?)")