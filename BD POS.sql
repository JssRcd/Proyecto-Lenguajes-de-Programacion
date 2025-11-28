-- 1. Crear la base de datos (Solo si usas MySQL)
CREATE DATABASE IF NOT EXISTS SmartPOS;
USE SmartPOS;

-- ==========================================
-- TABLA 1: USUARIOS
-- Para el Login desde C#
-- ==========================================
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL, -- Longitud amplia para guardar Hash (SHA256/Bcrypt)
    rol VARCHAR(20) DEFAULT 'cajero' -- 'admin' o 'cajero'
);

-- ==========================================
-- TABLA 2: PRODUCTOS
-- El inventario central
-- ==========================================
CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_barras VARCHAR(50) NOT NULL UNIQUE, -- Clave para buscar desde el escáner
    nombre VARCHAR(100) NOT NULL,
    precio DECIMAL(10, 2) NOT NULL, -- IMPORTANTE: Nunca usar FLOAT para dinero
    stock INT NOT NULL DEFAULT 0,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- TABLA 3: VENTAS (Encabezado)
-- Registra cuándo ocurrió la venta y el total
-- ==========================================
CREATE TABLE ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL, -- Quién hizo la venta
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- ==========================================
-- TABLA 4: DETALLE_VENTAS
-- Qué productos específicos se vendieron en cada ticket
-- ==========================================
CREATE TABLE detalle_ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venta_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10, 2) NOT NULL, -- Guardamos el precio al momento de la venta
    subtotal DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (venta_id) REFERENCES ventas(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

-- ==========================================
-- DATOS DE PRUEBA (SEEDERS)
-- Para que puedas probar tu API Python inmediatamente
-- ==========================================

-- Insertar un admin (Pass: 1234)
INSERT INTO usuarios (username, password, rol) VALUES ('admin', '1234', 'admin');

-- Insertar productos de prueba
INSERT INTO productos (codigo_barras, nombre, precio, stock) VALUES
('75010553', 'Coca Cola 600ml', 18.50, 100),
('12345678', 'Sabritas Sal 45g', 15.00, 50),
('11112222', 'Galletas Emperador', 22.00, 80);