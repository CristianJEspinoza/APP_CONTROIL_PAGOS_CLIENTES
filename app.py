from database.models import createTables
from database.db_manager import DBManager
from ui.ui_main import MainUI

def initDatabase():
    print("🗃️ Creando base de datos si no existe...")
    createTables()
    print("✅ Base de datos lista")

if __name__ == "__main__":
    # Inicializa la base de datos
    initDatabase()

    # Crea instancia de conexión (opcional, si luego la usas)
    db = DBManager()
    print("Clientes actuales:", db.getClientes())

    # Inicia la interfaz principal
    app = MainUI()
    app.mainloop()