# database/db_manager.py
import sqlite3

class DBManager:
    def __init__(self, db_path='datos.db'):
        self.db_path = db_path

    def connect(self):
        return sqlite3.connect(self.db_path)

    # ----- CLIENTES -----
    def addCliente(self, dni, nombres):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("INSERT INTO Clientes (DNI, Nombres) VALUES (?, ?)", (dni, nombres))
        conn.commit()
        conn.close()

    def getClientes(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM Clientes ORDER BY Nombres ASC")
        rows = cur.fetchall()
        conn.close()
        return rows

    # ----- PERIODOS -----
    def addPeriodo(self, anio, mes):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("INSERT INTO Periodos (anio, mes) VALUES (?, ?)", (anio, mes))
        conn.commit()
        conn.close()

    def getPeriodos(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM Periodos ORDER BY idPeriodo DESC")
        rows = cur.fetchall()
        conn.close()
        return rows

    # ----- DETALLE PERIODOS -----
    def addDetallePeriodo(self, cliente_id, periodo_id, adelanto, pendiente, final):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO detalle_periodos 
            (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
            VALUES (?, ?, ?, ?, ?)
        """, (cliente_id, periodo_id, adelanto, pendiente, final))
        conn.commit()
        conn.close()
    
    def getClienteIdByDni(self, dni: str) -> int | None:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("SELECT idCliente FROM Clientes WHERE DNI = ?", (dni,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else None

    def addPago(self, periodoId: int, clienteId: int, monto: float):
        conn = self.connect()
        cur = conn.cursor()
        # Insertamos un registro de pago (monto_adelanto). pendiente/final quedan en 0 por ahora.
        cur.execute("""
            INSERT INTO detalle_periodos
                (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
            VALUES (?, ?, ?, 0, 0)
        """, (clienteId, periodoId, float(monto)))
        conn.commit()
        conn.close()
        
    def getPagosPeriodo(self, periodoId: int):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                c.idCliente,
                c.Nombres,
                c.DNI,
                IFNULL(SUM(d.monto_adelanto), 0) AS pagado,
                IFNULL(MAX(d.monto_final), 0)    AS total,
                (IFNULL(MAX(d.monto_final), 0) - IFNULL(SUM(d.monto_adelanto), 0)) AS pendiente
            FROM detalle_periodos d
            INNER JOIN Clientes c
                ON d.fk_idCliente = c.idCliente
            WHERE d.fk_idPeriodo = ?
            GROUP BY c.idCliente, c.Nombres, c.DNI
            HAVING pagado > 0 OR total > 0
            ORDER BY c.Nombres
        """, (periodoId,))
        rows = cur.fetchall()
        conn.close()
        return rows

    def addPagoTotal(self, periodoId: int, clienteId: int, total: float):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO detalle_periodos
                (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
            VALUES (?, ?, 0, ?, ?)
        """, (clienteId, periodoId, total, total))
        conn.commit()
        conn.close()


    def addPagoParcial(self, periodoId: int, clienteId: int, pago: float):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO detalle_periodos
                (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
            VALUES (?, ?, ?, 0, 0)
        """, (clienteId, periodoId, pago))
        conn.commit()
        conn.close()


    def updatePagoTotal(self, periodoId: int, clienteId: int, nuevo_total: float):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            UPDATE detalle_periodos
            SET monto_final = ?, monto_pendiente = ?
            WHERE fk_idCliente = ? AND fk_idPeriodo = ?
        """, (nuevo_total, nuevo_total, clienteId, periodoId))
        conn.commit()
        conn.close()


    def deletePagosClientePeriodo(self, periodoId: int, clienteId: int):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            DELETE FROM detalle_periodos
            WHERE fk_idCliente = ? AND fk_idPeriodo = ?
        """, (clienteId, periodoId))
        conn.commit()
        conn.close()
    
    def editClientePeriodo(self, periodoId:int, clienteId:int, nuevoTotal:float, nuevoPagado:float):
        conn = self.connect()
        cur = conn.cursor()
        # limpiar
        cur.execute("DELETE FROM detalle_periodos WHERE fk_idCliente=? AND fk_idPeriodo=?", (clienteId, periodoId))
        # total
        cur.execute("""
            INSERT INTO detalle_periodos (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
            VALUES (?, ?, 0, ?, ?)
        """, (clienteId, periodoId, nuevoTotal, nuevoTotal))
        # pagado (si hay)
        if nuevoPagado > 0:
            cur.execute("""
                INSERT INTO detalle_periodos (fk_idCliente, fk_idPeriodo, monto_adelanto, monto_pendiente, monto_final)
                VALUES (?, ?, ?, 0, 0)
            """, (clienteId, periodoId, nuevoPagado))
        conn.commit()
        conn.close()

    def updateCliente(self, cliente_id, dni, nombre):
        # Actualiza cliente
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("UPDATE Clientes SET DNI=?, Nombres=? WHERE idCliente=?", (dni, nombre, cliente_id))
        conn.commit()

    def deleteCliente(self, cliente_id):
        # Elimina cliente
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM Clientes WHERE idCliente=?", (cliente_id,))
        conn.commit()

    def getPagosByPeriodo(self, periodo_id):
        """
        Devuelve una lista con (cliente, pagado, pendiente, total)
        para el período seleccionado.
        """
        conn = self.connect()
        cur = conn.cursor()

        query = """
            SELECT 
                c.Nombres || ' (' || c.DNI || ')' AS cliente,
                IFNULL(SUM(d.monto_adelanto), 0) AS pagado,
                IFNULL(MAX(d.monto_pendiente), 0) AS pendiente,
                IFNULL(MAX(d.monto_final), 0) AS total
            FROM detalle_periodos d
            INNER JOIN Clientes c 
                ON d.fk_idCliente = c.idCliente
            WHERE d.fk_idPeriodo = ?
            GROUP BY c.idCliente, c.Nombres, c.DNI
            HAVING total > 0
            ORDER BY c.Nombres ASC
        """

        cur.execute(query, (periodo_id,))
        rows = cur.fetchall()
        conn.close()
        return rows