import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

# Intentar importar librería para PDF
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    has_reportlab = True
except ImportError:
    has_reportlab = False

# Configuración visual
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AppContableGenussV12(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Contable Genuss - Cálculo de Anticipo Exacto")
        self.geometry("1400x950")

        self.vcmd = (self.register(self.validar_numero), '%P')

        # 1. Base de Datos
        self.cuentas = {
            "Caja": 0.0, "Caja Chica": 0.0, "Bancos": 0.0, "Clientes": 0.0, "Inventario": 0.0,
            "IVA Acreditable": 0.0, "IVA por Acreditar": 0.0,
            "Mobiliario y equipo": 0.0, "Equipo de cómputo": 0.0, "Equipo de entrega y R": 0.0,
            "Gastos de instalación": 0.0, "Papelería y útiles": 0.0, "Rentas": 0.0,
            "Acreedores Diversos": 0.0, "Proveedores": 0.0, "Anticipo Clientes": 0.0, "IVA Trasladado": 0.0,
            "Capital Social": 0.0
        }

        # 2. Inteligencia
        self.mapa_inteligente = {
            "Perfumes": "Inventario",
            "Moto": "Equipo de entrega y R",
            "Computadora": "Equipo de cómputo",
            "Mobiliario de Oficina": "Mobiliario y equipo",
            "Hojas y Carpetas": "Papelería y útiles",
            "Pago de Renta Local": "Rentas",
            "Instalación Eléctrica": "Gastos de instalación",
            "Lote de Perfumes de Lujo": "Inventario" # Agregado ejemplo
        }
        
        self.factura_actual = "Bienvenido. Configure los saldos iniciales."
        self.setup_view()

    def validar_numero(self, new_value):
        if new_value == "": return True
        try:
            float(new_value)
            return True
        except ValueError: return False

    def fmt(self, val):
        return f"${val:,.2f}"

    # --- PANTALLA 1: CONFIGURACIÓN ---
    def setup_view(self):
        self.clear_screen()
        frame = ctk.CTkFrame(self)
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        ctk.CTkLabel(frame, text="CONFIGURACIÓN DE SALDOS INICIALES", font=("Roboto", 24, "bold")).pack(pady=10)

        self.entries_circ = {}
        self.entries_ncirc = {}
        
        cols = ctk.CTkFrame(frame, fg_color="transparent")
        cols.pack(fill="both", expand=True)

        # Columna Circulante (Clientes oculto en reporte, presente aquí)
        f1 = ctk.CTkFrame(cols)
        f1.pack(side="left", fill="both", expand=True, padx=10)
        ctk.CTkLabel(f1, text="ACTIVO CIRCULANTE", font=("Roboto", 14, "bold"), text_color="#3b8ed0").pack(pady=5)
        for c in ["Caja", "Caja Chica", "Bancos", "Clientes", "Inventario", "IVA Acreditable", "IVA por Acreditar"]:
            self.crear_input(f1, c, self.entries_circ)

        # Columna No Circulante
        f2 = ctk.CTkFrame(cols)
        f2.pack(side="right", fill="both", expand=True, padx=10)
        ctk.CTkLabel(f2, text="NO CIRCULANTE", font=("Roboto", 14, "bold"), text_color="#3b8ed0").pack(pady=5)
        for c in ["Mobiliario y equipo", "Equipo de cómputo", "Equipo de entrega y R", "Gastos de instalación", "Papelería y útiles", "Rentas"]:
            self.crear_input(f2, c, self.entries_ncirc)

        # Sumas en vivo
        resumen = ctk.CTkFrame(frame, fg_color="#222", border_width=1, border_color="#555")
        resumen.pack(fill="x", padx=20, pady=20)

        self.lbl_s_circ = ctk.CTkLabel(resumen, text="Suma Circulante: $0.00", font=("Roboto", 14), text_color="#3b8ed0")
        self.lbl_s_circ.pack(side="left", padx=20, pady=15)
        self.lbl_s_ncirc = ctk.CTkLabel(resumen, text="Suma No Circulante: $0.00", font=("Roboto", 14), text_color="#3b8ed0")
        self.lbl_s_ncirc.pack(side="left", padx=20, pady=15)
        self.lbl_tot = ctk.CTkLabel(resumen, text="TOTAL ACTIVO (CAPITAL): $0.00", font=("Roboto", 18, "bold"), text_color="#2ecc71")
        self.lbl_tot.pack(side="right", padx=20, pady=15)

        ctk.CTkButton(frame, text="GUARDAR Y EMPEZAR", command=self.guardar, fg_color="#2ecc71", height=45).pack(pady=10)

    def crear_input(self, parent, cuenta, dic):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(row, text=cuenta, width=150, anchor="w").pack(side="left")
        e = ctk.CTkEntry(row, width=130, validate="key", validatecommand=self.vcmd)
        e.pack(side="right")
        e.bind("<KeyRelease>", self.calc_live)
        dic[cuenta] = e

    def calc_live(self, e=None):
        try:
            s_c = sum(float(x.get() or 0) for x in self.entries_circ.values())
            s_nc = sum(float(x.get() or 0) for x in self.entries_ncirc.values())
            total = s_c + s_nc
            self.lbl_s_circ.configure(text=f"Suma Circulante: {self.fmt(s_c)}")
            self.lbl_s_ncirc.configure(text=f"Suma No Circulante: {self.fmt(s_nc)}")
            self.lbl_tot.configure(text=f"TOTAL ACTIVO (CAPITAL): {self.fmt(total)}")
            self.temp_cap = total
        except: pass

    def guardar(self):
        for c, e in {**self.entries_circ, **self.entries_ncirc}.items(): self.cuentas[c] = float(e.get() or 0)
        self.cuentas["Capital Social"] = getattr(self, "temp_cap", 0.0)
        self.dashboard()

    # --- PANTALLA 2: DASHBOARD ---
    def dashboard(self):
        self.clear_screen()
        side = ctk.CTkFrame(self, width=250)
        side.pack(side="left", fill="y", padx=5, pady=5)
        ctk.CTkLabel(side, text="OPERACIONES", font=("Roboto", 20, "bold")).pack(pady=20)
        
        ops = [("1. Compra Efectivo", "ef"), ("2. Compra Crédito", "cr"), ("3. Compra Mixta", "mx"), ("4. Venta/Anticipo", "an")]
        for t, m in ops:
            ctk.CTkButton(side, text=t, command=lambda x=m: self.dialogo_inteligente(x), height=40).pack(pady=10, padx=10, fill="x")

        # Botón PDF
        ctk.CTkButton(side, text="📄 EXPORTAR PDF", command=self.generar_pdf, fg_color="#e74c3c", height=50, font=("Roboto", 14, "bold")).pack(side="bottom", pady=20, padx=10, fill="x")

        # Header Factura
        self.f_head = ctk.CTkFrame(self, height=200, fg_color="#111", border_color="#3b8ed0", border_width=2)
        self.f_head.pack(side="top", fill="x", padx=20, pady=10)
        
        self.lbl_fac = ctk.CTkLabel(self.f_head, text=self.factura_actual, font=("Courier New", 14), justify="left", text_color="#00ff00")
        self.lbl_fac.pack(pady=10, padx=20)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="white")
        self.scroll.pack(side="bottom", fill="both", expand=True, padx=20, pady=10)
        self.render_balance()

    # --- LÓGICA DE PDF ---
    def generar_pdf(self):
        if not has_reportlab:
            messagebox.showerror("Error", "No tienes la librería 'reportlab'.")
            return

        filename = f"Balance_{datetime.now().strftime('%H%M%S')}.pdf"
        c = canvas.Canvas(filename, pagesize=letter)
        w, h = letter
        
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(w/2, h-50, "Genuss S.A. de C.V.")
        c.setFont("Helvetica", 12)
        c.drawCentredString(w/2, h-70, "Estado de Situación Financiera")
        c.drawCentredString(w/2, h-85, f"Al {datetime.now().strftime('%d de %B de %Y')}")

        y = h - 120
        c.line(50, y+10, w-50, y+10)

        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "ACTIVO")
        y -= 20
        
        circ = ["Caja", "Caja Chica", "Bancos", "Inventario", "IVA Acreditable", "IVA por Acreditar"]
        c.setFont("Helvetica-Oblique", 10); c.drawString(60, y, "Circulante"); y -= 15
        c.setFont("Helvetica", 10)
        s_c = sum(self.cuentas[k] for k in circ)
        for k in circ:
            c.drawString(70, y, k)
            c.drawRightString(250, y, self.fmt(self.cuentas[k]))
            y -= 15
        c.setFont("Helvetica-Bold", 10)
        c.drawString(70, y, "Suma Circulante")
        c.drawRightString(250, y, self.fmt(s_c))
        y -= 25

        ncirc = ["Mobiliario y equipo", "Equipo de cómputo", "Equipo de entrega y R", "Gastos de instalación", "Papelería y útiles", "Rentas"]
        c.setFont("Helvetica-Oblique", 10); c.drawString(60, y, "No Circulante"); y -= 15
        c.setFont("Helvetica", 10)
        s_nc = sum(self.cuentas[k] for k in ncirc)
        for k in ncirc:
            c.drawString(70, y, k)
            c.drawRightString(250, y, self.fmt(self.cuentas[k]))
            y -= 15
        c.setFont("Helvetica-Bold", 10)
        c.drawString(70, y, "Suma No Circulante")
        c.drawRightString(250, y, self.fmt(s_nc))
        y -= 25
        
        c.setFont("Helvetica-Bold", 12)
        c.setFillColorRGB(0.8, 0, 0)
        c.drawString(60, y, f"TOTAL ACTIVO: {self.fmt(s_c + s_nc)}")
        c.setFillColorRGB(0, 0, 0)
        
        y_top = h - 120
        c.setFont("Helvetica-Bold", 12)
        c.drawString(300, y_top, "PASIVO")
        y = y_top - 20
        
        pas = ["Acreedores Diversos", "Proveedores", "Anticipo Clientes", "IVA Trasladado"]
        s_p = sum(self.cuentas[k] for k in pas)
        c.setFont("Helvetica", 10)
        for k in pas:
            c.drawString(310, y, k)
            c.drawRightString(500, y, self.fmt(self.cuentas[k]))
            y -= 15
        c.setFont("Helvetica-Bold", 10)
        c.drawString(310, y, "Suma Pasivo")
        c.drawRightString(500, y, self.fmt(s_p))
        y -= 30

        c.setFont("Helvetica-Bold", 12)
        c.drawString(300, y, "CAPITAL CONTABLE")
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(310, y, "Capital Social")
        c.drawRightString(500, y, self.fmt(self.cuentas["Capital Social"]))
        y -= 20
        
        c.setFont("Helvetica-Bold", 12)
        c.setFillColorRGB(0.8, 0, 0)
        c.drawString(300, y, f"TOTAL CAPITAL: {self.fmt(s_p + self.cuentas['Capital Social'])}")
        c.setFillColorRGB(0, 0, 0)

        y = 100
        c.line(100, y, 250, y)
        c.line(350, y, 500, y)
        c.setFont("Helvetica", 10)
        c.drawCentredString(175, y-15, "Propietario")
        c.drawCentredString(175, y-30, "Irving Orozco Lopez")
        c.drawCentredString(425, y-15, "Autoriza")

        c.save()
        messagebox.showinfo("Éxito", f"PDF generado: {filename}")

    # --- POPUP Y LÓGICA INTELIGENTE ---
    def dialogo_inteligente(self, modo):
        d = ctk.CTkToplevel(self)
        d.geometry("450x650")
        d.title("Registro de Operación")
        d.grab_set()

        ctk.CTkLabel(d, text="¿Qué se va a comprar/vender?", font=("Roboto", 14, "bold")).pack(pady=5)
        
        conceptos = list(self.mapa_inteligente.keys()) + ["Otros..."]
        self.om_concepto = ctk.CTkOptionMenu(d, values=conceptos, command=self.detectar_cuenta, width=250)
        self.om_concepto.pack(pady=5)
        self.ent_otros = ctk.CTkEntry(d, placeholder_text="Escriba el nombre...", width=250)
        
        # Solo mostrar selector de cuenta si NO es anticipo/venta
        self.lbl_cta = ctk.CTkLabel(d, text="¿A qué cuenta contable pertenece?", text_color="#3b8ed0")
        if modo != "an": self.lbl_cta.pack(pady=(15,5))
        
        cuentas_activo = ["Inventario", "Equipo de entrega y R", "Equipo de cómputo", "Mobiliario y equipo", "Papelería y útiles", "Gastos de instalación", "Rentas"]
        self.om_cuenta_destino = ctk.CTkComboBox(d, values=cuentas_activo, width=250)
        if modo != "an": self.om_cuenta_destino.pack(pady=5)

        # Cambiar etiqueta según modo
        txt_monto = "Valor Total de la Venta:" if modo == "an" else "Monto Total (Con IVA):"
        ctk.CTkLabel(d, text=txt_monto).pack(pady=(15,5))
        self.ent_monto = ctk.CTkEntry(d, width=250, validate="key", validatecommand=self.vcmd)
        self.ent_monto.pack()

        # --- LÓGICA ESPECIAL PARA ANTICIPO (HOJA DE LIBRETA) ---
        self.fr_an = ctk.CTkFrame(d, fg_color="transparent")
        if modo == "an":
            self.fr_an.pack(pady=10, fill="x", padx=20)
            ctk.CTkLabel(self.fr_an, text="% Anticipo:", font=("Roboto", 12, "bold")).pack(side="left")
            self.en_pct = ctk.CTkEntry(self.fr_an, width=60, validate="key", validatecommand=self.vcmd)
            self.en_pct.pack(side="left", padx=10)
            self.en_pct.insert(0, "70") # Default como la imagen

            self.lbl_recibir = ctk.CTkLabel(d, text="Total a Recibir: $0.00", font=("Roboto", 16, "bold"), text_color="#f1c40f")
            self.lbl_recibir.pack(pady=10)
            
            # Binding para calcular en tiempo real
            self.ent_monto.bind("<KeyRelease>", self.calc_anticipo_live)
            self.en_pct.bind("<KeyRelease>", self.calc_anticipo_live)

        # --- SECCIÓN MIXTA ---
        self.fr_mix = ctk.CTkFrame(d, fg_color="transparent")
        if modo == "mx":
            self.fr_mix.pack(pady=10, fill="x", padx=20)
            
            f_ef = ctk.CTkFrame(self.fr_mix, fg_color="transparent")
            f_ef.pack(side="left", expand=True)
            ctk.CTkLabel(f_ef, text="Efectivo ($):").pack()
            self.en_ef = ctk.CTkEntry(f_ef, width=100, validate="key", validatecommand=self.vcmd)
            self.en_ef.pack()
            self.lbl_p_ef = ctk.CTkLabel(f_ef, text="0.0%", text_color="#f1c40f", font=("Roboto", 12, "bold"))
            self.lbl_p_ef.pack()

            f_cr = ctk.CTkFrame(self.fr_mix, fg_color="transparent")
            f_cr.pack(side="right", expand=True)
            ctk.CTkLabel(f_cr, text="Crédito ($):").pack()
            self.en_cr = ctk.CTkEntry(f_cr, width=100, validate="key", validatecommand=self.vcmd)
            self.en_cr.pack()
            self.lbl_p_cr = ctk.CTkLabel(f_cr, text="0.0%", text_color="#f1c40f", font=("Roboto", 12, "bold"))
            self.lbl_p_cr.pack()

            self.en_ef.bind("<KeyRelease>", self.autocompletar_credito)
            self.en_cr.bind("<KeyRelease>", self.autocompletar_efectivo)

        self.detectar_cuenta("Lote de Perfumes de Lujo" if modo == "an" else "Perfumes")
        ctk.CTkButton(d, text="REGISTRAR", command=lambda: self.procesar(modo, d), fg_color="#2ecc71").pack(pady=20)

    # NUEVO: Cálculo en vivo del anticipo como la imagen
    def calc_anticipo_live(self, e):
        try:
            total_venta = float(self.ent_monto.get() or 0)
            pct = float(self.en_pct.get() or 0)
            recibir = total_venta * (pct/100)
            self.lbl_recibir.configure(text=f"Recibido en Bancos: {self.fmt(recibir)}")
        except: pass

    # Auto-completado Mixto
    def autocompletar_credito(self, event):
        try:
            total = float(self.ent_monto.get())
            if total <= 0: return
            efectivo = float(self.en_ef.get() or 0)
            if efectivo > total:
                efectivo = total
                self.en_ef.delete(0, 'end'); self.en_ef.insert(0, f"{efectivo:.2f}")
            credito = total - efectivo
            self.en_cr.delete(0, 'end'); self.en_cr.insert(0, f"{credito:.2f}")
            self.actualizar_porcentajes(total, efectivo, credito)
        except ValueError: pass

    def autocompletar_efectivo(self, event):
        try:
            total = float(self.ent_monto.get())
            if total <= 0: return
            credito = float(self.en_cr.get() or 0)
            if credito > total:
                credito = total
                self.en_cr.delete(0, 'end'); self.en_cr.insert(0, f"{credito:.2f}")
            efectivo = total - credito
            self.en_ef.delete(0, 'end'); self.en_ef.insert(0, f"{efectivo:.2f}")
            self.actualizar_porcentajes(total, efectivo, credito)
        except ValueError: pass

    def actualizar_porcentajes(self, total, ef, cr):
        if total == 0: return
        self.lbl_p_ef.configure(text=f"{(ef/total)*100:.1f}%")
        self.lbl_p_cr.configure(text=f"{(cr/total)*100:.1f}%")

    def detectar_cuenta(self, seleccion):
        if seleccion == "Otros...":
            self.ent_otros.pack(after=self.om_concepto, pady=5)
            try: self.om_cuenta_destino.configure(state="normal")
            except: pass
        else:
            self.ent_otros.pack_forget()
            try:
                cuenta_sugerida = self.mapa_inteligente[seleccion]
                self.om_cuenta_destino.set(cuenta_sugerida)
            except: pass

    def procesar(self, modo, window):
        try:
            concepto = self.ent_otros.get() if self.om_concepto.get() == "Otros..." else self.om_concepto.get()
            
            # Si no es anticipo, tomamos la cuenta destino
            cuenta_afectada = ""
            if modo != "an": cuenta_afectada = self.om_cuenta_destino.get()
            
            total_input = float(self.ent_monto.get()) # En Anticipo, esto es el Total Venta
            
            detalle_factura = ""

            if modo == "an": # LÓGICA DE LA HOJA DE LIBRETA
                pct = float(self.en_pct.get())
                monto_recibido = total_input * (pct / 100) # El dinero que entra a Bancos
                
                # Desglose inverso (División entre 1.16 sobre lo recibido)
                sub_anticipo = monto_recibido / 1.16
                iva_anticipo = monto_recibido - sub_anticipo

                self.cuentas["Bancos"] += monto_recibido
                self.cuentas["Anticipo Clientes"] += sub_anticipo
                self.cuentas["IVA Trasladado"] += iva_anticipo
                
                # Factura especial
                self.factura_actual = f"""
                *** REGISTRO ANTICIPO CLIENTES ***
                CONCEPTO: {concepto.upper()}
                ----------------------------------
                TOTAL VENTA:     {self.fmt(total_input)}
                % ANTICIPO:      {pct}%
                ----------------------------------
                MONTO RECIBIDO:  {self.fmt(monto_recibido)}
                (ENTRA A BANCOS)
                
                DESGLOSE CONTABLE INTERNO:
                ANTICIPO (Neto): {self.fmt(sub_anticipo)}
                IVA TRASLADADO:  {self.fmt(iva_anticipo)}
                ----------------------------------
                SUMA (= Recibido): {self.fmt(sub_anticipo + iva_anticipo)}
                """

            else: # COMPRAS
                sub = total_input / 1.16
                iva = total_input - sub
                self.cuentas[cuenta_afectada] += sub
                
                if modo == "ef":
                    self.cuentas["IVA Acreditable"] += iva
                    self.cuentas["Bancos"] -= total_input
                    detalle_factura = f"COMPRA CONTADO\nPAGADO: {self.fmt(total_input)}"
                elif modo == "cr":
                    self.cuentas["IVA por Acreditar"] += iva
                    self.cuentas["Proveedores"] += total_input
                    detalle_factura = f"COMPRA CRÉDITO\nDEUDA: {self.fmt(total_input)}"
                elif modo == "mx":
                    ef = float(self.en_ef.get())
                    cr = float(self.en_cr.get())
                    if abs((ef+cr) - total_input) > 1.0:
                        messagebox.showwarning("Error", "Montos no cuadran")
                        return
                    self.cuentas["Bancos"] -= ef
                    self.cuentas["Proveedores"] += cr
                    self.cuentas["IVA Acreditable"] += (iva * (ef/total_input))
                    self.cuentas["IVA por Acreditar"] += (iva * (cr/total_input))
                    detalle_factura = f"COMPRA MIXTA\nEF: {self.fmt(ef)} | CR: {self.fmt(cr)}"

                self.factura_actual = f"""
                *** REGISTRO DE COMPRA ***
                CONCEPTO: {concepto.upper()}
                CARGO A:  {cuenta_afectada.upper()}
                --------------------------
                SUBTOTAL: {self.fmt(sub)}
                IVA 16%:  {self.fmt(iva)}
                TOTAL:    {self.fmt(total_input)}
                --------------------------
                DETALLE: {detalle_factura}
                """

            self.lbl_fac.configure(text=self.factura_actual)
            self.render_balance()
            window.destroy()
        except ValueError: messagebox.showerror("Error", "Revise los datos numéricos.")

    def render_balance(self):
        for w in self.scroll.winfo_children(): w.destroy()
        
        ctk.CTkLabel(self.scroll, text="Genuss S.A. de C.V.", font=("Impact", 28), text_color="red").pack()
        ctk.CTkLabel(self.scroll, text="Estado de Situación Financiera (Al 04 Feb 2024)", font=("Roboto", 14, "bold"), text_color="black").pack(pady=(0,20))

        cuerpo = ctk.CTkFrame(self.scroll, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)

        col_izq = ctk.CTkFrame(cuerpo, fg_color="transparent")
        col_izq.pack(side="left", fill="both", expand=True)
        col_der = ctk.CTkFrame(cuerpo, fg_color="transparent")
        col_der.pack(side="right", fill="both", expand=True)

        circ = ["Caja", "Caja Chica", "Bancos", "Inventario", "IVA Acreditable", "IVA por Acreditar"]
        ncirc = ["Mobiliario y equipo", "Equipo de cómputo", "Equipo de entrega y R", "Gastos de instalación", "Papelería y útiles", "Rentas"]
        pas = ["Acreedores Diversos", "Proveedores", "Anticipo Clientes", "IVA Trasladado"]

        sc, snc = sum(self.cuentas[c] for c in circ), sum(self.cuentas[c] for c in ncirc)
        sp = sum(self.cuentas[c] for c in pas)

        self.bloque(col_izq, "ACTIVO CIRCULANTE", circ, sc)
        self.bloque(col_izq, "NO CIRCULANTE", ncirc, snc)
        ctk.CTkLabel(col_izq, text=f"TOTAL ACTIVO: {self.fmt(sc+snc)}", font=("Roboto", 16, "bold"), text_color="red").pack(pady=20)

        self.bloque(col_der, "PASIVO", pas, sp)
        ctk.CTkLabel(col_der, text="CAPITAL CONTABLE", font=("Roboto", 14, "bold"), text_color="black").pack(anchor="w", pady=(15,0))
        self.fila(col_der, "Capital Social", self.cuentas["Capital Social"])
        ctk.CTkLabel(col_der, text=f"TOTAL CAPITAL: {self.fmt(sp+self.cuentas['Capital Social'])}", font=("Roboto", 16, "bold"), text_color="red").pack(pady=20)

        # Firmas
        firmas = ctk.CTkFrame(self.scroll, fg_color="transparent")
        firmas.pack(fill="x", pady=60)
        f1 = ctk.CTkFrame(firmas, fg_color="transparent"); f1.pack(side="left", expand=True)
        ctk.CTkLabel(f1, text="__________________________", text_color="black").pack()
        ctk.CTkLabel(f1, text="Propietario", font=("Roboto", 12, "bold"), text_color="black").pack()
        ctk.CTkLabel(f1, text="Irving Orozco Lopez", font=("Roboto", 12), text_color="black").pack()
        f2 = ctk.CTkFrame(firmas, fg_color="transparent"); f2.pack(side="right", expand=True)
        ctk.CTkLabel(f2, text="__________________________", text_color="black").pack()
        ctk.CTkLabel(f2, text="Autoriza", font=("Roboto", 12, "bold"), text_color="black").pack()

    def bloque(self, p, t, l, s):
        ctk.CTkLabel(p, text=t, font=("Roboto", 14, "bold"), text_color="blue").pack(anchor="w", pady=(10,5))
        for c in l: self.fila(p, c, self.cuentas[c])
        f = ctk.CTkFrame(p, fg_color="transparent")
        f.pack(fill="x", padx=10)
        ctk.CTkLabel(f, text=f"Suma {t}", font=("Roboto", 12, "bold"), text_color="blue").pack(side="left")
        ctk.CTkLabel(f, text=self.fmt(s), font=("Roboto", 12, "bold"), text_color="blue").pack(side="right")

    def fila(self, p, t, v):
        f = ctk.CTkFrame(p, fg_color="transparent")
        f.pack(fill="x", padx=10)
        ctk.CTkLabel(f, text=t, font=("Roboto", 12), text_color="black").pack(side="left")
        ctk.CTkLabel(f, text=self.fmt(v), font=("Roboto", 12), text_color="black").pack(side="right")

    def clear_screen(self):
        for w in self.winfo_children(): w.destroy()

if __name__ == "__main__":
    app = AppContableGenussV12()
    app.mainloop()