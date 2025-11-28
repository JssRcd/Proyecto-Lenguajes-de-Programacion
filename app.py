from flask import Flask, request, jsonify
from datetime import datetime
import mysql.connector

app = Flask(__name__)

# ==========================================
# 1. CONFIGURACIÓN DE LA BASE DE DATOS
# ==========================================
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'SmartPOS'
}


def get_db_connection():
    return mysql.connector.connect(**db_config)


# ==========================================
# 2. RUTAS DE AUTENTICACIÓN
# ==========================================

@app.route('/')
def index():
    return "¡Servidor SmartPOS (Versión Master) Activo! 🚀"


@app.route('/login', methods=['POST'])
def login():
    datos = request.json
    usuario = datos.get('username')
    password = datos.get('password')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM usuarios WHERE username = %s AND password = %s", (usuario, password))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        return jsonify({"status": "OK", "rol": user['rol'], "id": user['id']})
    else:
        return jsonify({"status": "Error", "mensaje": "Credenciales incorrectas"}), 401


# ==========================================
# 3. RUTAS DE BUSQUEDA (INTELIGENTE Y EXACTA)
# ==========================================

# A. BÚSQUEDA INTELIGENTE (Búsqueda por nombre o coincidencia)
# Uso: /productos/buscar?q=coca
@app.route('/productos/buscar', methods=['GET'])
def buscar_productos_smart():
    query = request.args.get('q', '')

    if not query:
        return jsonify([])

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Busca coincidencias en nombre O código
    sql = """
          SELECT * \
          FROM productos
          WHERE nombre LIKE %s \
             OR codigo_barras LIKE %s LIMIT 20 \
          """
    param = f"%{query}%"

    cursor.execute(sql, (param, param))
    resultados = cursor.fetchall()

    cursor.close()
    conn.close()
    return jsonify(resultados)


# B. BÚSQUEDA EXACTA
# Uso: /productos/75010553
@app.route('/productos/<codigo_barras>', methods=['GET'])
def get_producto(codigo_barras):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM productos WHERE codigo_barras = %s", (codigo_barras,))
    producto = cursor.fetchone()

    cursor.close()
    conn.close()

    if producto:
        # Lógica de Negocio: Generar alertas
        mensaje_alerta = None
        stock_actual = producto['stock']

        if stock_actual <= 0:
            mensaje_alerta = "AGOTADO"
        elif stock_actual < 5:
            mensaje_alerta = f"BAJO STOCK ({stock_actual} unid.)"

        return jsonify({
            "found": True,
            "data": producto,
            "alerta": mensaje_alerta
        })
    else:
        return jsonify({"found": False, "mensaje": "Producto no encontrado"}), 404


# ==========================================
# 4. RUTAS DE OPERACIÓN (VENTAS Y TRANSACCIONES)
# ==========================================

@app.route('/ventas', methods=['POST'])
def crear_venta():
    datos = request.json

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # --- INICIO TRANSACCIÓN ---

        # 1. Insertar Venta
        sql_venta = "INSERT INTO ventas (usuario_id, total) VALUES (%s, %s)"
        cursor.execute(sql_venta, (datos['usuario_id'], datos['total']))
        venta_id = cursor.lastrowid

        # 2. Insertar Detalles y Actualizar Stock
        sql_detalle = """
                      INSERT INTO detalle_ventas (venta_id, producto_id, cantidad, precio_unitario, subtotal)
                      VALUES (%s, %s, %s, %s, %s) \
                      """
        sql_stock = "UPDATE productos SET stock = stock - %s WHERE id = %s"

        for item in datos['detalles']:
            subtotal = item['cantidad'] * item['precio']

            # Guardar detalle
            cursor.execute(sql_detalle, (venta_id, item['producto_id'], item['cantidad'], item['precio'], subtotal))

            # Restar inventario
            cursor.execute(sql_stock, (item['cantidad'], item['producto_id']))

        conn.commit()  # Confirmar cambios
        return jsonify({"status": "OK", "mensaje": "Venta registrada", "folio": venta_id})

    except Exception as e:
        conn.rollback()  # Deshacer si falla
        print("Error en venta:", e)
        return jsonify({"status": "Error", "mensaje": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# Historial de Ventas
@app.route('/ventas', methods=['GET'])
def obtener_historial():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
          SELECT v.id, v.fecha, v.total, u.username as cajero
          FROM ventas v
                   JOIN usuarios u ON v.usuario_id = u.id
          ORDER BY v.fecha DESC LIMIT 50 \
          """
    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conn.close()
    return jsonify(resultado)


# ==========================================
# 5. RUTAS DE INVENTARIO (CRUD)
# ==========================================

@app.route('/productos', methods=['GET'])
def listar_productos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos ORDER BY nombre ASC")
    productos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(productos)


@app.route('/productos', methods=['POST'])
def crear_producto():
    datos = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO productos (codigo_barras, nombre, precio, stock) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (datos['codigo'], datos['nombre'], datos['precio'], datos['stock']))
        conn.commit()
        return jsonify({"status": "OK", "id": cursor.lastrowid})
    except Exception as e:
        return jsonify({"status": "Error", "mensaje": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route('/productos/<int:id_producto>', methods=['PUT'])
def actualizar_producto(id_producto):
    datos = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "UPDATE productos SET codigo_barras=%s, nombre=%s, precio=%s, stock=%s WHERE id=%s"
        cursor.execute(sql, (datos['codigo'], datos['nombre'], datos['precio'], datos['stock'], id_producto))
        conn.commit()
        return jsonify({"status": "OK"})
    except Exception as e:
        return jsonify({"status": "Error", "mensaje": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route('/productos/<int:id_producto>', methods=['DELETE'])
def eliminar_producto(id_producto):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM productos WHERE id = %s", (id_producto,))
        conn.commit()
        return jsonify({"status": "OK"})
    except Exception as e:
        return jsonify(
            {"status": "Error", "mensaje": "No se puede eliminar (probablemente tiene ventas asociadas)"}), 400
    finally:
        cursor.close()
        conn.close()


# ==========================================
# 6. RUTAS DE REPORTES (Mejora: Corte de Caja)
# ==========================================

@app.route('/reportes/corte_dia', methods=['GET'])
def corte_del_dia():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Totales monetarios de HOY
    sql_resumen = """
                  SELECT COUNT(*) as total_ventas, COALESCE(SUM(total), 0) as dinero_total
                  FROM ventas \
                  WHERE DATE (fecha) = CURDATE() \
                  """
    cursor.execute(sql_resumen)
    resumen = cursor.fetchone()

    # Top 5 productos vendidos HOY
    sql_top = """
              SELECT p.nombre, SUM(d.cantidad) as cantidad_vendida
              FROM detalle_ventas d
                       JOIN ventas v ON d.venta_id = v.id
                       JOIN productos p ON d.producto_id = p.id
              WHERE DATE (v.fecha) = CURDATE()
              GROUP BY p.nombre
              ORDER BY cantidad_vendida DESC LIMIT 5 \
              """
    cursor.execute(sql_top)
    top_productos = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify({"resumen": resumen, "top_vendidos": top_productos})


if __name__ == '__main__':
    # Habilitamos acceso a red externa (0.0.0.0)
    app.run(debug=True, host='0.0.0.0', port=5000)