from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# === AGREGA ESTO AQUÍ ===
def inicializar_inventario():
    conn = sqlite3.connect("tienda.db")
    cursor = conn.cursor()
    # Creamos la tabla inventario si no existe
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pelota TEXT UNIQUE NOT NULL,
        stock INTEGER DEFAULT 0
    )
    """)
    
    # Lista de todos tus balones del index.html para darles un stock inicial
    balones = [
        "Mikasa V200W", "Mikasa Beach", "Mikasa VX30", "Mikasa Junior", "Mikasa Soft Touch",
        "Molten V5M5000", "Molten Beach", "Molten Soft", "Molten NCAA", "Molten Classic",
        "Voit DIG", "Voit Spike", "Voit Arena", "Voit Pro", "Voit Soft",
        "Wilson OPTX", "Wilson Beach", "Wilson Kids", "Wilson Tour", "Wilson Soft Play",
        "Tachikara SV5WSC", "Tachikara Beach", "Tachikara Color", "Tachikara Elite", "Tachikara Junior"
    ]
    
    for bola in balones:
        # Los inserta con 10 unidades de stock inicial si no existen en la BD
        cursor.execute("INSERT OR IGNORE INTO inventario (pelota, stock) VALUES (?, 10)", (bola,))
        
    conn.commit()
    conn.close()

# Ejecutamos la función para que prepare la base de datos al encender la app
inicializar_inventario()
# ========================

@app.route('/')
def inicio():
    return render_template("index.html")

@app.route('/guardar_pedido', methods=['POST'])
def guardar_pedido():
    datos = request.get_json()

    print("================================")
    print("PEDIDO RECIBIDO Y DESCONTANDO STOCK")
    print(datos)
    print("================================")

    conn = sqlite3.connect("tienda.db")
    cursor = conn.cursor()

    try:
        # 1. Guarda el pedido (Tu código original)
        cursor.execute("""
        INSERT INTO pedidos
        (nombre, correo, telefono, direccion, productos, total)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datos["nombre"],
            datos["correo"],
            datos["telefono"],
            datos["direccion"],
            datos["productos"],
            datos["total"]
        ))

        # 2. NUEVO: Descontar del inventario
        # Convierte "Mikasa V200W, Molten V5M5000" en una lista ["Mikasa V200W", "Molten V5M5000"]
        lista_productos = datos["productos"].split(", ")
        
        for producto in lista_productos:
            cursor.execute("""
            UPDATE inventario 
            SET stock = MAX(0, stock - 1) 
            WHERE pelota = ?
            """, (producto.strip(),))

        conn.commit()
        respuesta = "OK"
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error en la base de datos: {e}")
        respuesta = "ERROR"
    finally:
        conn.close()

    return respuesta

@app.route('/pedidos')
def pedidos():
    conn = sqlite3.connect("tienda.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pedidos ORDER BY id DESC")
    pedidos = cursor.fetchall()
    conn.close()
    return render_template(
        "pedidos.html",
        pedidos=pedidos
    )

@app.route('/inventario')
def ver_inventario():
    """Ruta para revisar cuántas pelotas te quedan"""
    conn = sqlite3.connect("tienda.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventario ORDER BY stock ASC")
    productos_inventario = cursor.fetchall()
    conn.close()
    return render_template("inventario.html", inventario=productos_inventario)

@app.route('/agregar_producto', methods=['POST'])
def agregar_producto():
    """Ruta para cuando te llegue más stock de un balón"""
    datos = request.get_json()
    pelota = datos["nombre_pelota"]
    cantidad = datos["cantidad"]

    conn = sqlite3.connect("tienda.db")
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO inventario (pelota, stock) VALUES (?, ?)
    ON CONFLICT(pelota) DO UPDATE SET stock = stock + ?
    """, (pelota, cantidad, cantidad))
    
    conn.commit()
    conn.close()
    return {"status": "OK"}

# === ESTO ES LO QUE FALTABA PARA QUE TE ENCIENDA LA APP ===
if __name__ == '__main__':
    app.run(debug=True)