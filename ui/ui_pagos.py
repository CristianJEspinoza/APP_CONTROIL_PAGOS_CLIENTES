# ui/ui_pagos.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from database.db_manager import DBManager


class PagosUI(ttk.Toplevel):
    def __init__(self, parent, periodoId, periodoText):
        super().__init__(parent)
        self.title(f"Pagos - {periodoText}")
        self.state('zoomed')
        self.resizable(True, True)  # ✅ permite expandir y minimizar
        self.periodoId = periodoId
        self.periodoText = periodoText
        self.db = DBManager()
        self._build_ui()

    def alert(self, tipo, mensaje, titulo="Aviso"):
        if tipo == "info":
            Messagebox.show_info(mensaje, titulo, parent=self)
        elif tipo == "warn":
            Messagebox.show_warning(mensaje, titulo, parent=self)
        elif tipo == "error":
            Messagebox.show_error(mensaje, titulo, parent=self)
        elif tipo == "confirm":
            return Messagebox.okcancel(mensaje, titulo, parent=self)

    # ---------------------- UI ----------------------
    def _build_ui(self):
        container = ttk.Frame(self, padding=35)
        container.pack(fill=BOTH, expand=True)

        # -------- Encabezado --------
        header = ttk.Frame(container)
        header.pack(fill=X, pady=(0, 25))

        lblTitle = ttk.Label(
            header,
            text=f"Control de Pagos",
            font=("Segoe UI", 26, "bold"),
            foreground="#2c3e50"
        )
        lblTitle.pack(side=LEFT)

        lblPeriodo = ttk.Label(
            header,
            text=f"📅 {self.periodoText}",
            font=("Segoe UI", 16),
            foreground="#7f8c8d"
        )
        lblPeriodo.pack(side=LEFT, padx=(20, 0))

        # -------- Separador --------
        ttk.Separator(container, orient=HORIZONTAL).pack(fill=X, pady=(0, 20))

        # -------- Formulario agregar total --------
        cardAdd = ttk.Labelframe(
            container,
            text="  Agregar Monto Total  ",
            padding=20,
            bootstyle="success"
        )
        cardAdd.pack(fill=X, pady=(0, 20))

        formFrame = ttk.Frame(cardAdd)
        formFrame.pack(fill=X)

        ttk.Label(
            formFrame, 
            text="Cliente:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=0, padx=(0, 10), pady=5, sticky=E)

        self.cmbCliente = ttk.Combobox(
            formFrame, 
            values=self._clientes_display(), 
            width=50, 
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.cmbCliente.set("Seleccione cliente")
        self.cmbCliente.grid(row=0, column=1, padx=5, pady=5, sticky=W)

        ttk.Label(
            formFrame, 
            text="Monto Total:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=2, padx=(30, 10), pady=5, sticky=E)

        self.txtTotal = ttk.Entry(formFrame, width=18, font=("Segoe UI", 10))
        self.txtTotal.grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(
            formFrame, 
            text="✓ Agregar Total", 
            bootstyle=SUCCESS, 
            width=16, 
            command=self.add_total
        ).grid(row=0, column=4, padx=(20, 0), pady=5)

        # -------- Tabla de pagos --------
        cardTable = ttk.Labelframe(
            container,
            text="  Registro de Pagos por Cliente  ",
            padding=15,
            bootstyle="primary"
        )
        cardTable.pack(fill=BOTH, expand=True, pady=(0, 10))

        frm_table = ttk.Frame(cardTable)
        frm_table.pack(fill=BOTH, expand=True)

        columns = ("Cliente", "Pagado", "Pendiente", "Total")
        
        # Estilo para tabla
        style = ttk.Style()
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=32)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.tbl = ttk.Treeview(
            frm_table, 
            columns=columns, 
            show="headings", 
            height=15, 
            selectmode="browse"
        )
        self.tbl.heading("Cliente", text="CLIENTE")
        self.tbl.heading("Pagado", text="PAGADO")
        self.tbl.heading("Pendiente", text="PENDIENTE")
        self.tbl.heading("Total", text="TOTAL")

        self.tbl.column("Cliente", width=600, anchor=W)
        self.tbl.column("Pagado", width=180, anchor=E)
        self.tbl.column("Pendiente", width=180, anchor=E)
        self.tbl.column("Total", width=180, anchor=E)

        # Filas alternadas
        self.tbl.tag_configure('oddrow', background='#f8f9fa')
        self.tbl.tag_configure('evenrow', background='#ffffff')

        vsb = ttk.Scrollbar(frm_table, orient=VERTICAL, command=self.tbl.yview)
        self.tbl.configure(yscroll=vsb.set)
        vsb.pack(side=RIGHT, fill=Y)
        self.tbl.pack(side=LEFT, fill=BOTH, expand=True)

        # -------- Contenedor de botones dinámicos --------
        self.frm_botones = ttk.Frame(container)
        self.frm_botones.pack(fill=X, pady=(10, 15))

        # -------- Resumen financiero --------
        cardResumen = ttk.Frame(container, bootstyle="info", relief="solid", borderwidth=1)
        cardResumen.pack(fill=X)

        innerResumen = ttk.Frame(cardResumen, padding=15)
        innerResumen.pack(fill=X)

        self.lblResumen = ttk.Label(
            innerResumen, 
            text="", 
            font=("Segoe UI", 12, "bold"),
            foreground="#2c3e50"
        )
        self.lblResumen.pack()

        # Evento para mostrar botones al seleccionar fila
        self.tbl.bind("<<TreeviewSelect>>", self._mostrar_botones)
        self._load_rows()

    # ---------------------- Datos ----------------------
    def _clientes_display(self):
        return [f"{c[2]} ({c[1]})" for c in self.db.getClientes()]

    @staticmethod
    def _dni_from_display(txt):
        if "(" in txt and ")" in txt:
            return txt.split("(")[-1].replace(")", "").strip()
        return None

    def _load_rows(self):
        for iid in self.tbl.get_children():
            self.tbl.delete(iid)

        total_pag = total_pen = total_gen = 0.0
        rows = self.db.getPagosPeriodo(self.periodoId)

        for idx, (id_cli, nombre, dni, pagado, total, pendiente) in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tbl.insert("", END, iid=str(id_cli), values=(
                f"{nombre} ({dni})",
                f"S/ {pagado:,.2f}",
                f"S/ {pendiente:,.2f}",
                f"S/ {total:,.2f}"
            ), tags=(tag,))
            total_pag += pagado
            total_pen += pendiente
            total_gen += total

        self.lblResumen.config(
            text=f"💰 Total Pagado: S/ {total_pag:,.2f}  |  📊 Pendiente: S/ {total_pen:,.2f}  |  💵 Total General: S/ {total_gen:,.2f}"
        )

        for widget in self.frm_botones.winfo_children():
            widget.destroy()

    # ---------------------- Botones dinámicos ----------------------
    def _mostrar_botones(self, event=None):
        for widget in self.frm_botones.winfo_children():
            widget.destroy()

        sel = self.tbl.selection()
        if not sel:
            return

        cliente_id = int(sel[0])
        nombre = self.tbl.item(sel[0], "values")[0]

        # Card para botones de acción
        actionCard = ttk.Frame(self.frm_botones, bootstyle="light", relief="solid", borderwidth=1)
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
            text="💵 Agregar Pago", 
            bootstyle=SUCCESS, 
            width=16,
            command=lambda: self._abrir_modal_pago(cliente_id, nombre)
        ).pack(side=LEFT, padx=5)

        ttk.Button(
            btnFrame, 
            text="✏ Editar", 
            bootstyle=INFO, 
            width=12,
            command=lambda: self._abrir_modal_editar(cliente_id, nombre)
        ).pack(side=LEFT, padx=5)

        ttk.Button(
            btnFrame, 
            text="🗑 Eliminar", 
            bootstyle=DANGER, 
            width=12,
            command=lambda: self._eliminar(cliente_id)
        ).pack(side=LEFT, padx=5)

    # ---------------------- Acciones ----------------------
    def add_total(self):
        display = self.cmbCliente.get()
        monto_txt = self.txtTotal.get().strip()

        if display == "Seleccione cliente" or not monto_txt:
            self.alert("warn", "Seleccione cliente y monto total válido.", "Atención")
            return

        try:
            total = float(monto_txt)
            if total <= 0:
                raise ValueError
        except ValueError:
            self.alert("warn", "Monto inválido.", "Atención")
            return

        dni = self._dni_from_display(display)
        cli_id = self.db.getClienteIdByDni(dni)
        if not cli_id:
            self.alert("error", "Cliente no encontrado.", "Error")
            return

        self.db.deletePagosClientePeriodo(self.periodoId, cli_id)
        self.db.addPagoTotal(self.periodoId, cli_id, total)
        self.alert("info", "Monto total agregado correctamente.", "Éxito")
        self.txtTotal.delete(0, END)
        self.cmbCliente.set("Seleccione cliente")
        self._load_rows()

    def _abrir_modal_pago(self, cliente_id, cliente_text):
        win = ttk.Toplevel(self)
        win.title("Agregar Pago")
        win.geometry("450x280")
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

        ttk.Label(
            container, 
            text="Agregar Pago", 
            font=("Segoe UI", 16, "bold"),
            foreground="#2c3e50"
        ).pack(pady=(0, 10))

        ttk.Label(
            container, 
            text=f"Cliente: {cliente_text}", 
            font=("Segoe UI", 10),
            foreground="#7f8c8d"
        ).pack(pady=(0, 20))

        ttk.Label(
            container, 
            text="Monto a pagar:", 
            font=("Segoe UI", 11)
        ).pack(pady=(0, 5))

        entry = ttk.Entry(container, width=25, font=("Segoe UI", 11))
        entry.pack(pady=5)
        entry.focus()

        def guardar():
            try:
                pago = float(entry.get())
                if pago <= 0:
                    raise ValueError
            except Exception:
                self.alert("warn", "Monto inválido.", "Atención")
                return
            self.db.addPagoParcial(self.periodoId, cliente_id, pago)
            self.alert("info", "Pago agregado correctamente.", "Éxito")
            win.destroy()
            self._load_rows()

        btnFrame = ttk.Frame(container)
        btnFrame.pack(pady=(20, 0))

        ttk.Button(
            btnFrame, 
            text="✓ Guardar", 
            bootstyle=SUCCESS, 
            width=15,
            command=guardar
        ).pack(side=LEFT, padx=5)

        ttk.Button(
            btnFrame, 
            text="✕ Cancelar", 
            bootstyle="secondary-outline",
            width=15,
            command=win.destroy
        ).pack(side=LEFT, padx=5)

    def _abrir_modal_editar(self, cliente_id, cliente_text):
        win = ttk.Toplevel(self)
        win.title("Editar Pagos")
        win.geometry("450x350")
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

        ttk.Label(
            container, 
            text="Editar Registro", 
            font=("Segoe UI", 16, "bold"),
            foreground="#2c3e50"
        ).pack(pady=(0, 10))

        ttk.Label(
            container, 
            text=f"Cliente: {cliente_text}", 
            font=("Segoe UI", 10),
            foreground="#7f8c8d"
        ).pack(pady=(0, 20))

        formFrame = ttk.Frame(container)
        formFrame.pack(pady=10)

        ttk.Label(
            formFrame, 
            text="Monto Total:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=0, padx=5, pady=10, sticky=E)

        e_total = ttk.Entry(formFrame, width=25, font=("Segoe UI", 10))
        e_total.grid(row=0, column=1, padx=5, pady=10)

        ttk.Label(
            formFrame, 
            text="Monto Pagado:", 
            font=("Segoe UI", 11)
        ).grid(row=1, column=0, padx=5, pady=10, sticky=E)

        e_pagado = ttk.Entry(formFrame, width=25, font=("Segoe UI", 10))
        e_pagado.grid(row=1, column=1, padx=5, pady=10)

        def guardar():
            try:
                total = float(e_total.get() or 0)
                pagado = float(e_pagado.get() or 0)
                if total < 0 or pagado < 0 or pagado > total:
                    raise ValueError
            except Exception:
                self.alert("warn", "Valores inválidos.", "Atención")
                return
            self.db.editClientePeriodo(self.periodoId, cliente_id, total, pagado)
            self.alert("info", "Cambios guardados correctamente.", "Éxito")
            win.destroy()
            self._load_rows()

        btnFrame = ttk.Frame(container)
        btnFrame.pack(pady=(20, 0))

        ttk.Button(
            btnFrame, 
            text="✓ Guardar Cambios", 
            bootstyle=INFO,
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

    def _eliminar(self, cliente_id):
        resp = self.alert("confirm", "¿Eliminar todos los registros de este cliente en el período?", "Confirmación")
        if resp != "OK":
            return
        self.db.deletePagosClientePeriodo(self.periodoId, cliente_id)
        self.alert("info", "Registro eliminado correctamente.", "Éxito")
        self._load_rows()