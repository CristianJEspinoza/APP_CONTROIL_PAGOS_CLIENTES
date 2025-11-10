import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from database.db_manager import DBManager

class ClientesUI(ttk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Gestión de Clientes")
        
        self.geometry("1200x900")
        self.minsize(1000, 900)
        self.resizable(True, True)
        self.db = DBManager()
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        # Permitir maximizar
        self.state('normal')
        
        self._buildUI()

    # -------------------------------------------------
    # Construcción de interfaz
    # -------------------------------------------------
    def _buildUI(self):
        container = ttk.Frame(self, padding=30)
        container.pack(fill=BOTH, expand=True)

        # ---------- Encabezado ----------
        header = ttk.Frame(container)
        header.pack(fill=X, pady=(0, 25))

        lblTitle = ttk.Label(
            header, 
            text="Gestión de Clientes", 
            font=("Segoe UI", 24, "bold"),
            foreground="#2c3e50"
        )
        lblTitle.pack(side=LEFT)

        # Icono decorativo
        lblIcon = ttk.Label(
            header,
            text="👥",
            font=("Segoe UI", 32)
        )
        lblIcon.pack(side=RIGHT, padx=10)

        # ---------- Separador ----------
        ttk.Separator(container, orient=HORIZONTAL).pack(fill=X, pady=(0, 20))

        # ---------- Barra de búsqueda ----------
        cardSearch = ttk.Labelframe(
            container,
            text="  Buscar Cliente  ",
            padding=15,
            bootstyle="info"
        )
        cardSearch.pack(fill=X, pady=(0, 20))

        searchFrame = ttk.Frame(cardSearch)
        searchFrame.pack(fill=X)

        ttk.Label(
            searchFrame, 
            text="🔍", 
            font=("Segoe UI", 14)
        ).pack(side=LEFT, padx=(0, 10))

        self.searchVar = ttk.StringVar()
        entrySearch = ttk.Entry(
            searchFrame, 
            textvariable=self.searchVar, 
            width=50,
            font=("Segoe UI", 11)
        )
        entrySearch.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        entrySearch.bind("<KeyRelease>", self.filterClientes)

        ttk.Button(
            searchFrame, 
            text="↺ Limpiar", 
            bootstyle="secondary-outline",
            width=12,
            command=self.clearFilter
        ).pack(side=LEFT)

        # ---------- Formulario para agregar ----------
        cardForm = ttk.Labelframe(
            container,
            text="  Nuevo Cliente  ",
            padding=20,
            bootstyle="success"
        )
        cardForm.pack(fill=X, pady=(0, 20))

        formFrame = ttk.Frame(cardForm)
        formFrame.pack(fill=X)

        # DNI
        ttk.Label(
            formFrame, 
            text="DNI:", 
            font=("Segoe UI", 10)
        ).grid(row=0, column=0, padx=(0, 8), pady=5, sticky=E)
        
        self.entryDNI = ttk.Entry(formFrame, width=20, font=("Segoe UI", 10))
        self.entryDNI.grid(row=0, column=1, padx=5, pady=5, sticky=W)

        # Nombres
        ttk.Label(
            formFrame, 
            text="Nombres:", 
            font=("Segoe UI", 10)
        ).grid(row=0, column=2, padx=(20, 8), pady=5, sticky=E)
        
        self.entryNombres = ttk.Entry(formFrame, width=35, font=("Segoe UI", 10))
        self.entryNombres.grid(row=0, column=3, padx=5, pady=5, sticky=W)

        # Botón agregar
        ttk.Button(
            formFrame, 
            text="✓ Agregar Cliente", 
            bootstyle=SUCCESS,
            width=18,
            command=self.addCliente
        ).grid(row=0, column=4, padx=(20, 0), pady=5)

        # ---------- Tabla de clientes ----------
        cardTable = ttk.Labelframe(
            container,
            text="  Lista de Clientes  ",
            padding=15,
            bootstyle="secondary"
        )
        cardTable.pack(fill=BOTH, expand=True)

        frmTable = ttk.Frame(cardTable)
        frmTable.pack(fill=BOTH, expand=True)

        columnas = ("dni", "nombre")
        self.tree = ttk.Treeview(
            frmTable, 
            columns=columnas, 
            show="headings", 
            height=12
        )
        self.tree.heading("dni", text="DNI")
        self.tree.heading("nombre", text="NOMBRE COMPLETO")
        self.tree.column("dni", width=150, anchor=CENTER)
        self.tree.column("nombre", width=500, anchor=W)

        # Estilo de filas alternadas
        self.tree.tag_configure('oddrow', background='#f8f9fa')
        self.tree.tag_configure('evenrow', background='#ffffff')

        vsb = ttk.Scrollbar(frmTable, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        vsb.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.showActionButtons)

        # ---------- Contenedor de botones dinámicos ----------
        self.frmButtons = ttk.Frame(container)
        self.frmButtons.pack(fill=X, pady=(15, 0))

        self.loadClientes()

    # -------------------------------------------------
    # Manejo de datos
    # -------------------------------------------------
    def loadClientes(self, filtro=""):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        clientes = self.db.getClientes()
        for idx, c in enumerate(clientes):
            idCliente, dni, nombre = c
            if filtro.lower() in dni.lower() or filtro.lower() in nombre.lower():
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                self.tree.insert("", END, iid=str(idCliente), values=(dni, nombre), tags=(tag,))

    def addCliente(self):
        dni = self.entryDNI.get().strip()
        nombre = self.entryNombres.get().strip()
        if not dni or not nombre:
            Messagebox.show_warning("Debe ingresar DNI y Nombre.", "Atención", parent=self)
            return
        try:
            self.db.addCliente(dni, nombre)
            Messagebox.show_info("Cliente agregado correctamente.", "Éxito", parent=self)
            self.entryDNI.delete(0, END)
            self.entryNombres.delete(0, END)
            self.loadClientes()
        except Exception as e:
            Messagebox.show_error(f"Error al agregar cliente: {e}", "Error", parent=self)

    # -------------------------------------------------
    # Filtro de clientes
    # -------------------------------------------------
    def filterClientes(self, event=None):
        filtro = self.searchVar.get().strip()
        self.loadClientes(filtro)

    def clearFilter(self):
        self.searchVar.set("")
        self.loadClientes()

    # -------------------------------------------------
    # Botones de acción
    # -------------------------------------------------
    def showActionButtons(self, event=None):
        for widget in self.frmButtons.winfo_children():
            widget.destroy()

        sel = self.tree.selection()
        if not sel:
            return

        cliente_id = int(sel[0])
        dni, nombre = self.tree.item(sel, "values")

        # Card para botones de acción
        actionCard = ttk.Frame(self.frmButtons, bootstyle="light", relief="solid", borderwidth=1)
        actionCard.pack(fill=X, padx=20, pady=5)

        innerFrame = ttk.Frame(actionCard, padding=15)
        innerFrame.pack(fill=X)

        ttk.Label(
            innerFrame,
            text=f"Cliente seleccionado: {nombre}",
            font=("Segoe UI", 10, "bold"),
            foreground="#2c3e50"
        ).pack(side=LEFT, padx=(0, 20))

        btnFrame = ttk.Frame(innerFrame)
        btnFrame.pack(side=RIGHT)

        ttk.Button(
            btnFrame, 
            text="✏ Editar", 
            bootstyle=INFO, 
            width=12,
            command=lambda: self.editCliente(cliente_id, dni, nombre)
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btnFrame, 
            text="🗑 Eliminar", 
            bootstyle=DANGER, 
            width=12,
            command=lambda: self.deleteCliente(cliente_id)
        ).pack(side=LEFT, padx=5)

    # -------------------------------------------------
    # Editar cliente
    # -------------------------------------------------
    def editCliente(self, cliente_id, dni, nombre):
        win = ttk.Toplevel(self)
        win.title("Editar Cliente")
        win.geometry("450x300")
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()

        # Centrar ventana
        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')

        container = ttk.Frame(win, padding=30)
        container.pack(fill=BOTH, expand=True)

        # Título
        ttk.Label(
            container, 
            text="Editar Cliente", 
            font=("Segoe UI", 16, "bold"),
            foreground="#2c3e50"
        ).pack(pady=(0, 20))

        # Formulario
        formFrame = ttk.Frame(container)
        formFrame.pack(fill=X, pady=10)

        ttk.Label(
            formFrame, 
            text="DNI:", 
            font=("Segoe UI", 10)
        ).grid(row=0, column=0, padx=5, pady=10, sticky=E)
        
        entryDNI = ttk.Entry(formFrame, width=30, font=("Segoe UI", 10))
        entryDNI.insert(0, dni)
        entryDNI.grid(row=0, column=1, padx=5, pady=10, sticky=W)

        ttk.Label(
            formFrame, 
            text="Nombre:", 
            font=("Segoe UI", 10)
        ).grid(row=1, column=0, padx=5, pady=10, sticky=E)
        
        entryNombre = ttk.Entry(formFrame, width=30, font=("Segoe UI", 10))
        entryNombre.insert(0, nombre)
        entryNombre.grid(row=1, column=1, padx=5, pady=10, sticky=W)

        def guardar():
            nuevoDNI = entryDNI.get().strip()
            nuevoNombre = entryNombre.get().strip()
            if not nuevoDNI or not nuevoNombre:
                Messagebox.show_warning("Debe completar todos los campos.", "Atención", parent=win)
                return
            try:
                self.db.updateCliente(cliente_id, nuevoDNI, nuevoNombre)
                Messagebox.show_info("Cliente actualizado correctamente.", "Éxito", parent=win)
                win.destroy()
                self.loadClientes()
            except Exception as e:
                Messagebox.show_error(f"Error al actualizar cliente: {e}", "Error", parent=win)

        # Botones
        btnFrame = ttk.Frame(container)
        btnFrame.pack(pady=(20, 0))

        ttk.Button(
            btnFrame, 
            text="✓ Guardar Cambios", 
            bootstyle=SUCCESS,
            width=18,
            command=guardar
        ).pack(side=LEFT, padx=5)

        ttk.Button(
            btnFrame, 
            text="✕ Cancelar", 
            bootstyle="secondary-outline",
            width=15,
            command=win.destroy
        ).pack(side=LEFT, padx=5)

    # -------------------------------------------------
    # Eliminar cliente
    # -------------------------------------------------
    def deleteCliente(self, cliente_id):
        resp = Messagebox.okcancel("¿Está seguro de eliminar este cliente?", "Confirmación", parent=self)
        if resp != "OK":
            return
        try:
            self.db.deleteCliente(cliente_id)
            Messagebox.show_info("Cliente eliminado correctamente.", "Éxito", parent=self)
            self.loadClientes()
            # Limpiar botones de acción
            for widget in self.frmButtons.winfo_children():
                widget.destroy()
        except Exception as e:
            Messagebox.show_error(f"Error al eliminar cliente: {e}", "Error", parent=self)