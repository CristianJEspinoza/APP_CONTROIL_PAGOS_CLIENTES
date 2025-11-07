# database/models.py
import sqlite3

def createTables():
    conn = sqlite3.connect('datos.db')
    cursor = conn.cursor()

    # Tabla Clientes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Clientes (
        idCliente INTEGER PRIMARY KEY AUTOINCREMENT,
        DNI VARCHAR(8) NOT NULL UNIQUE,
        Nombres VARCHAR(80) NOT NULL
    )
    """)

    # Tabla Periodos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Periodos (
        idPeriodo INTEGER PRIMARY KEY AUTOINCREMENT,
        anio VARCHAR(4) NOT NULL,
        mes VARCHAR(2) NOT NULL
    )
    """)

    # Tabla detalle_periodos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS detalle_periodos (
        idPeriodos INTEGER PRIMARY KEY AUTOINCREMENT,
        monto_adelanto DOUBLE DEFAULT 0,
        monto_pendiente DOUBLE DEFAULT 0,
        monto_final DOUBLE DEFAULT 0,
        fk_idPeriodo INTEGER NOT NULL,
        fk_idCliente INTEGER NOT NULL,
        FOREIGN KEY (fk_idPeriodo) REFERENCES Periodos(idPeriodo),
        FOREIGN KEY (fk_idCliente) REFERENCES Clientes(idCliente)
    )
    """)

    conn.commit()
    conn.close()
