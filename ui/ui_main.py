import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from database.db_manager import DBManager
from datetime import datetime
from ui.ui_pagos import PagosUI
from ui.ui_clientes import ClientesUI
from ttkbootstrap.dialogs import Messagebox
import os
from tkinter import filedialog
# Crear el archivo Excel
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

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
            deudores = [d for d in detalles if d[3] > 0]

            if not deudores:
                Messagebox.show_info("No hay clientes con pagos para generar el reporte.", "Sin pagos", parent=self)
                return

            # --- Seleccionar carpeta destino ---
            carpeta_destino = filedialog.askdirectory(title="Seleccionar carpeta de destino", parent=self)
            if not carpeta_destino:
                Messagebox.show_warning("No se seleccionó ninguna carpeta. Operación cancelada.", "Cancelado", parent=self)
                return
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Reporte de pagos de clientes"

            # ===== ESTILOS =====
            color_header = "2C3E50"
            color_subtitulo = "34495E"
            color_total = "E74C3C"
            color_filas_alt = "ECF0F1"

            font_titulo = Font(name='Segoe UI', size=18, bold=True, color="FFFFFF")
            font_subtitulo = Font(name='Segoe UI', size=11, color="FFFFFF", italic=True)
            font_header = Font(name='Segoe UI', size=12, bold=True, color="FFFFFF")
            font_datos = Font(name='Segoe UI', size=11)
            font_total = Font(name='Segoe UI', size=12, bold=True, color=color_total)

            fill_header = PatternFill(start_color=color_header, end_color=color_header, fill_type="solid")
            fill_subtitulo = PatternFill(start_color=color_subtitulo, end_color=color_subtitulo, fill_type="solid")
            fill_filas_alt = PatternFill(start_color=color_filas_alt, end_color=color_filas_alt, fill_type="solid")
            fill_total = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")

            border_thin = Border(
                left=Side(style='thin', color='BDC3C7'),
                right=Side(style='thin', color='BDC3C7'),
                top=Side(style='thin', color='BDC3C7'),
                bottom=Side(style='thin', color='BDC3C7')
            )

            # ===== TÍTULOS =====
            ws.merge_cells('A1:E1')
            ws['A1'].value = "📊 REPORTE DE PAGOS DE CLIENTES"
            ws['A1'].font = font_titulo
            ws['A1'].fill = fill_header
            ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[1].height = 35

            ws.merge_cells('A2:E2')
            ws['A2'].value = f"Período: {periodo_text}"
            ws['A2'].font = font_subtitulo
            ws['A2'].fill = fill_subtitulo
            ws['A2'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[2].height = 25

            ws.merge_cells('A3:E3')
            ws['A3'].value = f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            ws['A3'].font = Font(name='Segoe UI', size=9, color="7F8C8D", italic=True)
            ws['A3'].alignment = Alignment(horizontal='center')
            ws.row_dimensions[3].height = 20

            # ===== ENCABEZADOS =====
            headers = ['N°', 'Cliente', 'Deuda (S/)', 'Pagado (S/)', 'Total (S/)']
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=5, column=col_num)
                cell.value = header
                cell.font = font_header
                cell.fill = fill_header
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border_thin
            ws.row_dimensions[5].height = 28

            # ===== DATOS =====
            total_deuda = total_pagado = total_total = 0
            row_num = 6

            for idx, (cliente, pagado, pendiente, total) in enumerate(deudores, 1):
                fill_fila = fill_filas_alt if idx % 2 == 0 else None
                pendiente_real = total - pagado
                valores = [idx, cliente, pendiente_real, pagado, total]
                for col_num, valor in enumerate(valores, 1):
                    cell = ws.cell(row=row_num, column=col_num)
                    cell.value = valor
                    cell.font = font_datos
                    cell.border = border_thin
                    cell.alignment = Alignment(horizontal='center' if col_num == 1 else 'left')
                    if col_num in (3, 4, 5):
                        cell.number_format = '#,##0.00'
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                    if fill_fila:
                        cell.fill = fill_fila

                total_deuda += pendiente_real
                total_pagado += pagado
                total_total += total
                row_num += 1
                ws.row_dimensions[row_num - 1].height = 22

            # ===== FILA TOTAL =====
            ws.merge_cells(f'A{row_num}:B{row_num}')
            ws[f'A{row_num}'].value = "TOTALES GENERALES"
            ws[f'A{row_num}'].font = font_total
            ws[f'A{row_num}'].fill = fill_total
            ws[f'A{row_num}'].alignment = Alignment(horizontal='right', vertical='center')
            ws[f'A{row_num}'].border = border_thin

            for col_num, valor in enumerate([total_deuda, total_pagado, total_total], start=3):
                cell = ws.cell(row=row_num, column=col_num)
                cell.value = valor
                cell.font = font_total
                cell.number_format = '#,##0.00'
                cell.alignment = Alignment(horizontal='right', vertical='center')
                cell.fill = fill_total
                cell.border = border_thin

            ws.row_dimensions[row_num].height = 28

            # ===== PIE =====
            row_num += 2
            ws.merge_cells(f'A{row_num}:E{row_num}')
            ws[f'A{row_num}'].value = f"Clientes: {len(deudores)}"
            ws[f'A{row_num}'].font = Font(name='Segoe UI', size=10, bold=True, color="2C3E50")
            ws[f'A{row_num}'].alignment = Alignment(horizontal='center')

            # ===== AJUSTAR ANCHOS =====
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 45
            ws.column_dimensions['C'].width = 16
            ws.column_dimensions['D'].width = 16
            ws.column_dimensions['E'].width = 16

            # ===== GUARDAR ARCHIVO =====
            safe_name = periodo_text.replace(" ", "_")
            file_path = os.path.join(carpeta_destino, f"reporte_pagos_{safe_name}.xlsx")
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