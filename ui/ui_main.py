import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from database.db_manager import DBManager
from datetime import datetime
from ui.ui_pagos import PagosUI
from ui.ui_clientes import ClientesUI
from ttkbootstrap.dialogs import Messagebox
import os
from openpyxl import Workbook
from tkinter import filedialog

class MainUI(ttk.Window):
    def __init__(self):
        super().__init__(title="Control de pagos de clientes", themename="flatly")
        self.state('zoomed')
        self.db = DBManager()
        self._buildUI()
    
    def generarReporte(self, periodo_id, periodo_text):
        try:
            # Obtener datos desde la base
            detalles = self.db.getPagosByPeriodo(periodo_id)  # [(cliente, pagado, pendiente, total)]

            # Filtrar solo los que tengan deuda
            deudores = [d for d in detalles if d[2] > 0]

            if not deudores:
                Messagebox.show_info("No hay clientes con deuda en este período.", "Sin deudas", parent=self)
                return

            # --- Seleccionar carpeta destino ---
            carpeta_destino = filedialog.askdirectory(title="Seleccionar carpeta de destino", parent=self)
            if not carpeta_destino:
                Messagebox.show_warning("No se seleccionó ninguna carpeta. Operación cancelada.", "Cancelado", parent=self)
                return

            # Crear el archivo Excel
            wb = Workbook()
            ws = wb.active
            ws.title = "Reporte de Deudas"

            # ========== ESTILOS ==========
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

            # Colores
            color_header = "2C3E50"  # Azul oscuro
            color_subtitulo = "34495E"  # Azul grisáceo
            color_total = "E74C3C"  # Rojo para destacar total
            color_filas_alt = "ECF0F1"  # Gris claro para filas alternas

            # Estilos de fuente
            font_titulo = Font(name='Segoe UI', size=18, bold=True, color="FFFFFF")
            font_subtitulo = Font(name='Segoe UI', size=11, color="7F8C8D", italic=True)
            font_header = Font(name='Segoe UI', size=12, bold=True, color="FFFFFF")
            font_datos = Font(name='Segoe UI', size=11)
            font_total = Font(name='Segoe UI', size=12, bold=True, color=color_total)

            # Rellenos
            fill_header = PatternFill(start_color=color_header, end_color=color_header, fill_type="solid")
            fill_subtitulo = PatternFill(start_color=color_subtitulo, end_color=color_subtitulo, fill_type="solid")
            fill_filas_alt = PatternFill(start_color=color_filas_alt, end_color=color_filas_alt, fill_type="solid")
            fill_total = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")

            # Bordes
            border_thin = Border(
                left=Side(style='thin', color='BDC3C7'),
                right=Side(style='thin', color='BDC3C7'),
                top=Side(style='thin', color='BDC3C7'),
                bottom=Side(style='thin', color='BDC3C7')
            )

            # ========== TÍTULO Y ENCABEZADO ==========
            # Título principal
            ws.merge_cells('A1:C1')
            cell_titulo = ws['A1']
            cell_titulo.value = "📊 REPORTE DE DEUDAS"
            cell_titulo.font = font_titulo
            cell_titulo.fill = fill_header
            cell_titulo.alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[1].height = 35

            # Subtítulo con período
            ws.merge_cells('A2:C2')
            cell_subtitulo = ws['A2']
            cell_subtitulo.value = f"Período: {periodo_text}"
            cell_subtitulo.font = font_subtitulo
            cell_subtitulo.fill = fill_subtitulo
            cell_subtitulo.alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[2].height = 25

            # Fecha de generación
            from datetime import datetime
            ws.merge_cells('A3:C3')
            cell_fecha = ws['A3']
            cell_fecha.value = f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            cell_fecha.font = Font(name='Segoe UI', size=9, color="7F8C8D", italic=True)
            cell_fecha.alignment = Alignment(horizontal='center')
            ws.row_dimensions[3].height = 20

            # Espacio
            ws.row_dimensions[4].height = 10

            # ========== ENCABEZADOS DE TABLA ==========
            headers = ['N°', 'Cliente', 'Deuda (S/)']
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=5, column=col_num)
                cell.value = header
                cell.font = font_header
                cell.fill = fill_header
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border_thin
            
            ws.row_dimensions[5].height = 30

            # ========== DATOS ==========
            total_deuda = 0
            row_num = 6

            for idx, (cliente, pagado, pendiente, total) in enumerate(deudores, 1):
                # Alternar colores de fila
                fill_fila = fill_filas_alt if idx % 2 == 0 else PatternFill()

                # N°
                cell_num = ws.cell(row=row_num, column=1)
                cell_num.value = idx
                cell_num.font = font_datos
                cell_num.alignment = Alignment(horizontal='center', vertical='center')
                cell_num.fill = fill_fila
                cell_num.border = border_thin

                # Cliente
                cell_cliente = ws.cell(row=row_num, column=2)
                cell_cliente.value = cliente
                cell_cliente.font = font_datos
                cell_cliente.alignment = Alignment(horizontal='left', vertical='center')
                cell_cliente.fill = fill_fila
                cell_cliente.border = border_thin

                # Deuda
                cell_deuda = ws.cell(row=row_num, column=3)
                cell_deuda.value = pendiente
                cell_deuda.font = font_datos
                cell_deuda.number_format = '#,##0.00'
                cell_deuda.alignment = Alignment(horizontal='right', vertical='center')
                cell_deuda.fill = fill_fila
                cell_deuda.border = border_thin

                total_deuda += pendiente
                row_num += 1
                ws.row_dimensions[row_num - 1].height = 25

            # ========== FILA DE TOTAL ==========
            # Total label
            ws.merge_cells(f'A{row_num}:B{row_num}')
            cell_total_label = ws.cell(row=row_num, column=1)
            cell_total_label.value = "TOTAL DEUDA"
            cell_total_label.font = font_total
            cell_total_label.alignment = Alignment(horizontal='right', vertical='center')
            cell_total_label.fill = fill_total
            cell_total_label.border = border_thin

            # Total monto
            cell_total_monto = ws.cell(row=row_num, column=3)
            cell_total_monto.value = total_deuda
            cell_total_monto.font = font_total
            cell_total_monto.number_format = '#,##0.00'
            cell_total_monto.alignment = Alignment(horizontal='right', vertical='center')
            cell_total_monto.fill = fill_total
            cell_total_monto.border = border_thin
            ws.row_dimensions[row_num].height = 30

            # ========== PIE DE PÁGINA ==========
            row_num += 2
            ws.merge_cells(f'A{row_num}:C{row_num}')
            cell_pie = ws.cell(row=row_num, column=1)
            cell_pie.value = f"Total de clientes con deuda: {len(deudores)}"
            cell_pie.font = Font(name='Segoe UI', size=10, bold=True, color="2C3E50")
            cell_pie.alignment = Alignment(horizontal='center')

            # ========== AJUSTAR ANCHOS DE COLUMNA ==========
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 45
            ws.column_dimensions['C'].width = 18

            # Generar nombre de archivo
            safe_name = periodo_text.replace(" ", "_")
            file_path = os.path.join(carpeta_destino, f"reporte_deudas_{safe_name}.xlsx")

            wb.save(file_path)

            Messagebox.show_info(
                f"✅ Reporte generado correctamente\n\n"
                f"📁 Ubicación: {file_path}\n"
                f"👥 Clientes con deuda: {len(deudores)}\n"
                f"💰 Total deuda: S/ {total_deuda:,.2f}",
                "Éxito",
                parent=self
            )

        except Exception as e:
            Messagebox.show_error(f"Ocurrió un error al generar el reporte:\n{e}", "Error", parent=self)

    def _buildUI(self):
        # -------- Layout base --------
        container = ttk.Frame(self, padding=40)
        container.pack(fill=BOTH, expand=True)

        # -------- Encabezado mejorado --------
        header = ttk.Frame(container)
        header.pack(fill=X, pady=(0, 30))

        lblTitle = ttk.Label(
            header, 
            text="Control de Pagos", 
            font=("Segoe UI", 28, "bold"),
            foreground="#2c3e50"
        )
        lblTitle.pack(side=LEFT)

        btnUsuarios = ttk.Button(
            header, 
            text="👥 Usuarios", 
            bootstyle="info-outline",
            width=14,
            command=self.openClientes
        )
        btnUsuarios.pack(side=RIGHT, padx=5)

        # -------- Separador sutil --------
        ttk.Separator(container, orient=HORIZONTAL).pack(fill=X, pady=(0, 25))

        # -------- Frame agregar período --------
        cardAdd = ttk.Labelframe(
            container,
            text="  Nuevo Período  ",
            padding=20,
            bootstyle="primary"
        )
        cardAdd.pack(fill=X, pady=(0, 20))

        frmAdd = ttk.Frame(cardAdd)
        frmAdd.pack()

        ttk.Label(
            frmAdd, 
            text="Mes:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=0, padx=(0, 8), pady=5, sticky=E)

        meses = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        self.cmbMes = ttk.Combobox(
            frmAdd, 
            values=meses, 
            width=18, 
            state="readonly", 
            font=("Segoe UI", 10)
        )
        self.cmbMes.set("Seleccione mes")
        self.cmbMes.grid(row=0, column=1, padx=8, pady=5)

        ttk.Label(
            frmAdd, 
            text="Año:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=2, padx=(15, 8), pady=5, sticky=E)

        anios = [str(a) for a in range(2020, datetime.now().year + 3)]
        self.cmbAnio = ttk.Combobox(
            frmAdd, 
            values=anios, 
            width=10, 
            state="readonly", 
            font=("Segoe UI", 10)
        )
        self.cmbAnio.set("Año")
        self.cmbAnio.grid(row=0, column=3, padx=8, pady=5)

        btnAdd = ttk.Button(
            frmAdd, 
            text="✓ Agregar", 
            bootstyle=SUCCESS,
            width=14,
            command=self.addPeriodo
        )
        btnAdd.grid(row=0, column=4, padx=(20, 0), pady=5)

        # -------- Frame filtro --------
        cardFilter = ttk.Labelframe(
            container,
            text="  Buscar Período  ",
            padding=20,
            bootstyle="info"
        )
        cardFilter.pack(fill=X, pady=(0, 25))

        frmSearch = ttk.Frame(cardFilter)
        frmSearch.pack()

        ttk.Label(
            frmSearch, 
            text="Mes:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=0, padx=(0, 8), pady=5, sticky=E)

        self.cmbMesFiltro = ttk.Combobox(
            frmSearch, 
            values=meses, 
            width=18, 
            state="readonly", 
            font=("Segoe UI", 10)
        )
        self.cmbMesFiltro.set("Seleccione mes")
        self.cmbMesFiltro.grid(row=0, column=1, padx=8, pady=5)

        ttk.Label(
            frmSearch, 
            text="Año:", 
            font=("Segoe UI", 11)
        ).grid(row=0, column=2, padx=(15, 8), pady=5, sticky=E)

        self.cmbAnioFiltro = ttk.Combobox(
            frmSearch, 
            values=anios, 
            width=10, 
            state="readonly", 
            font=("Segoe UI", 10)
        )
        self.cmbAnioFiltro.set("Año")
        self.cmbAnioFiltro.grid(row=0, column=3, padx=8, pady=5)

        btnBuscar = ttk.Button(
            frmSearch, 
            text="🔍 Buscar", 
            bootstyle="info",
            width=14,
            command=self.filtrarPeriodos
        )
        btnBuscar.grid(row=0, column=4, padx=(20, 0), pady=5)

        btnLimpiar = ttk.Button(
            frmSearch, 
            text="↺ Limpiar", 
            bootstyle="secondary-outline",
            width=12,
            command=self.limpiarFiltro
        )
        btnLimpiar.grid(row=0, column=5, padx=(10, 0), pady=5)

        # -------- Grid de períodos (tarjetas) --------
        frmPeriodos = ttk.Labelframe(
            container,
            text="  Períodos Registrados  ",
            padding=20,
            bootstyle="secondary"
        )
        frmPeriodos.pack(fill=BOTH, expand=True)

        # Canvas con scrollbar para las tarjetas
        canvas = ttk.Canvas(frmPeriodos, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frmPeriodos, orient="vertical", command=canvas.yview)
        
        self.scrollable_frame = ttk.Frame(canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Cargar datos iniciales
        self.loadPeriodos()

    # ---------------------------------------------------------
    # Funciones principales
    # ---------------------------------------------------------
    def addPeriodo(self):
        mes = self.cmbMes.get()
        anio = self.cmbAnio.get()

        if mes == "Seleccione mes" or anio == "Año":
            Messagebox.show_warning("Debe seleccionar mes y año.", "Atención")
            return

        self.db.addPeriodo(anio, mes)
        self.cmbMes.set("Seleccione mes")
        self.cmbAnio.set("Año")
        self.loadPeriodos()
    
    def openClientes(self):
        """Abre el modal de gestión de clientes."""
        ClientesUI(self)

    def loadPeriodos(self):
        # Limpiar tarjetas existentes
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        periodos = self.db.getPeriodos()
        
        if not periodos:
            # Mensaje cuando no hay períodos
            lblEmpty = ttk.Label(
                self.scrollable_frame,
                text="No hay períodos registrados",
                font=("Segoe UI", 12, "italic"),
                foreground="#95a5a6"
            )
            lblEmpty.pack(pady=50)
            return

        # Crear grid de tarjetas (4 columnas)
        for idx, p in enumerate(periodos):
            idPeriodo, anio, mes = p
            row = idx // 4
            col = idx % 4
            
            # Card para cada período
            card = ttk.Frame(
                self.scrollable_frame,
                bootstyle="light",
                relief="solid",
                borderwidth=1
            )
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            # Configurar hover effect
            def on_enter(e, c=card):
                c.configure(bootstyle="info")
            
            def on_leave(e, c=card):
                c.configure(bootstyle="light")
            
            def on_click(e, pid=idPeriodo, texto=f"{mes} {anio}"):
                self.onVerPeriodo(pid, texto)
            
            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            card.bind("<Button-1>", on_click)
            
            # Contenido de la tarjeta
            inner = ttk.Frame(card, padding=20)
            inner.pack(fill=BOTH, expand=True)
            inner.bind("<Button-1>", on_click)
            
            # Icono
            lblIcon = ttk.Label(
                inner,
                text="📅",
                font=("Segoe UI", 32)
            )
            lblIcon.pack()
            lblIcon.bind("<Button-1>", on_click)
            
            # Mes
            lblMes = ttk.Label(
                inner,
                text=mes,
                font=("Segoe UI", 16, "bold"),
                foreground="#2c3e50"
            )
            lblMes.pack(pady=(10, 0))
            lblMes.bind("<Button-1>", on_click)
            
            # Año
            lblAnio = ttk.Label(
                inner,
                text=anio,
                font=("Segoe UI", 13),
                foreground="#7f8c8d"
            )
            lblAnio.pack()
            lblAnio.bind("<Button-1>", on_click)
            
            # --- BOTÓN DE REPORTE ---
            btnReporte = ttk.Button(
                inner,
                text="📊 Generar reporte",
                bootstyle="success-outline",
                width=20,
                command=lambda pid=idPeriodo, texto=f"{mes} {anio}": self.generarReporte(pid, texto)
            )
            btnReporte.pack(pady=(12, 0))

        # Configurar columnas con el mismo peso
        for i in range(4):
            self.scrollable_frame.columnconfigure(i, weight=1, uniform="col")

    def onVerPeriodo(self, periodo_id, periodo_text):
        PagosUI(self, periodo_id, periodo_text)

    def filtrarPeriodos(self):
        mes = self.cmbMesFiltro.get()
        anio = self.cmbAnioFiltro.get()

        if mes == "Seleccione mes" or anio == "Año":
            Messagebox.show_warning("Seleccione mes y año para buscar.", "Atención")
            return

        resultados = [
            p for p in self.db.getPeriodos() if p[2].lower() == mes.lower() and p[1] == anio
        ]

        # Limpiar tarjetas existentes
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if not resultados:
            lblEmpty = ttk.Label(
                self.scrollable_frame,
                text="No se encontraron resultados",
                font=("Segoe UI", 12, "italic"),
                foreground="#95a5a6"
            )
            lblEmpty.pack(pady=50)
            return

        # Crear grid de tarjetas con resultados
        for idx, p in enumerate(resultados):
            idPeriodo, anio, mes = p
            row = idx // 4
            col = idx % 4
            
            card = ttk.Frame(
                self.scrollable_frame,
                bootstyle="light",
                relief="solid",
                borderwidth=1
            )
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            def on_enter(e, c=card):
                c.configure(bootstyle="info")
            
            def on_leave(e, c=card):
                c.configure(bootstyle="light")
            
            def on_click(e, pid=idPeriodo, texto=f"{mes} {anio}"):
                self.onVerPeriodo(pid, texto)
            
            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            card.bind("<Button-1>", on_click)
            
            inner = ttk.Frame(card, padding=20)
            inner.pack(fill=BOTH, expand=True)
            inner.bind("<Button-1>", on_click)
            
            lblIcon = ttk.Label(inner, text="📅", font=("Segoe UI", 32))
            lblIcon.pack()
            lblIcon.bind("<Button-1>", on_click)
            
            lblMes = ttk.Label(inner, text=mes, font=("Segoe UI", 16, "bold"), foreground="#2c3e50")
            lblMes.pack(pady=(10, 0))
            lblMes.bind("<Button-1>", on_click)
            
            lblAnio = ttk.Label(inner, text=anio, font=("Segoe UI", 13), foreground="#7f8c8d")
            lblAnio.pack()
            lblAnio.bind("<Button-1>", on_click)

        for i in range(4):
            self.scrollable_frame.columnconfigure(i, weight=1, uniform="col")

    def limpiarFiltro(self):
        """Limpia los filtros y recarga todos los períodos."""
        self.cmbMesFiltro.set("Seleccione mes")
        self.cmbAnioFiltro.set("Año")
        self.loadPeriodos()