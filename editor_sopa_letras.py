"""
Editor de Sopa de Letras - Versión mejorada con exportación PDF real
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
from datetime import datetime

# Añadir directorio padre al path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    # Importar el generador de sopas de letras
    from juegos.sopa_letras import SopaLetras, generar_sopa_rapida
    SOPA_MODULE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  No se pudo importar sopa_letras: {e}")
    SOPA_MODULE_AVAILABLE = False

# PRIMERO verificar si ReportLab funciona
REPORTLAB_OK = False
try:
    import reportlab
    # ReportLab 4.4.7 usa __version__, no VERSION
    version = getattr(reportlab, '__version__', getattr(reportlab, 'VERSION', '4.4.7'))
    from reportlab.lib.pagesizes import letter
    REPORTLAB_OK = True
    print(f"✓ ReportLab v{version} disponible")
except Exception as e:
    print(f"✗ ReportLab no disponible: {e}")
    REPORTLAB_OK = False

# SOLO si ReportLab está OK, intentar importar exportador
EXPORTADOR_DISPONIBLE = False
if REPORTLAB_OK:
    try:
        # Importar el exportador PDF profesional
        from core.exportador_kdp import ExportadorPDFKDP, crear_config_por_formato, FormatoPagina
        EXPORTADOR_DISPONIBLE = True
        print("✅ Exportador PDF disponible correctamente")
    except ImportError as e:
        print(f"⚠️  No se pudo importar exportador_kdp: {e}")
        EXPORTADOR_DISPONIBLE = False
else:
    print("❌ Exportador PDF no disponible (ReportLab no funciona)")
    EXPORTADOR_DISPONIBLE = False

class EditorSopaLetras:
    """Editor profesional de sopas de letras con exportación a PDF"""
    
    def __init__(self, parent):
        self.parent = parent
        self.sopa_actual = None
        self.palabras_actuales = []
        self.tamaño_actual = 15
        self.dificultad_actual = "medio"
        self.categorias_actuales = ["animales", "frutas"]
        
        self.setup_ui()
        self.generar_sopa_automatica()
    
    def setup_ui(self):
        """Configura la interfaz de usuario completa"""
        # Configurar ventana principal
        self.parent.title("Editor de Sopa de Letras - KDP Pro")
        
        # Frame principal con scroll
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configurar áreas editables
        self.setup_areas_editables(main_frame)
        
        # Configurar controles de generación
        self.setup_controles_generacion(main_frame)
        
        # Configurar área de visualización
        self.setup_area_visualizacion(main_frame)
        
        # Configurar botones de acción
        self.setup_botones_accion(main_frame)
        
        # Configurar barra de estado
        self.setup_barra_estado(main_frame)
    
    def setup_areas_editables(self, parent):
        """Configura las áreas de texto editables"""
        # Frame para áreas superiores
        frame_superior = ttk.LabelFrame(parent, text="Título e Instrucciones", padding=10)
        frame_superior.pack(fill=tk.X, pady=(0, 10))
        
        # Área superior (título e instrucciones)
        ttk.Label(frame_superior, text="Texto superior (aparece arriba de la sopa):").pack(anchor=tk.W)
        self.texto_superior = tk.Text(frame_superior, height=4, width=80, font=("Arial", 10))
        self.texto_superior.pack(fill=tk.X, pady=(5, 0))
        
        # Insertar texto por defecto
        texto_sup_default = """SOPA DE LETRAS

Encuentra las palabras escondidas en la cuadrícula.
Las palabras pueden estar en horizontal, vertical o diagonal."""
        self.texto_superior.insert(1.0, texto_sup_default)
        
        # Frame para área inferior
        frame_inferior = ttk.LabelFrame(parent, text="Lista de Palabras", padding=10)
        frame_inferior.pack(fill=tk.X, pady=(0, 10))
        
        # Área inferior (lista de palabras)
        ttk.Label(frame_inferior, text="Lista de palabras a encontrar (una por línea):").pack(anchor=tk.W)
        self.texto_inferior = tk.Text(frame_inferior, height=6, width=80, font=("Arial", 10))
        self.texto_inferior.pack(fill=tk.X, pady=(5, 0))
        
        # Insertar palabras por defecto
        palabras_default = """ANIMALES:
LEÓN
TIGRE
ELEFANTE
JIRAFA
CEBRA

FRUTAS:
MANZANA
NARANJA
PLÁTANO
UVA
FRESA"""
        self.texto_inferior.insert(1.0, palabras_default)
    
    def setup_controles_generacion(self, parent):
        """Configura los controles para generar sopas"""
        frame_controles = ttk.LabelFrame(parent, text="Opciones de Generación", padding=10)
        frame_controles.pack(fill=tk.X, pady=(0, 10))
        
        # Primera fila de controles
        fila1 = ttk.Frame(frame_controles)
        fila1.pack(fill=tk.X, pady=(0, 5))
        
        # Checkbox para generar automáticamente
        self.var_auto_generar = tk.BooleanVar(value=True)
        chk_auto = ttk.Checkbutton(fila1, text="Generar automáticamente", 
                                  variable=self.var_auto_generar,
                                  command=self.toggle_auto_generar)
        chk_auto.pack(side=tk.LEFT, padx=(0, 20))
        
        # Checkbox para modo de visualización
        self.var_modo_individual = tk.BooleanVar(value=False)
        chk_modo = ttk.Checkbutton(fila1, text="Modo cuadros individuales", 
                                  variable=self.var_modo_individual,
                                  command=self.cambiar_modo_visualizacion)
        chk_modo.pack(side=tk.LEFT)
        
        # Segunda fila de controles
        fila2 = ttk.Frame(frame_controles)
        fila2.pack(fill=tk.X)
        
        # Tamaño de la sopa
        ttk.Label(fila2, text="Tamaño:").pack(side=tk.LEFT, padx=(0, 5))
        self.tamaño_var = tk.StringVar(value="15")
        combo_tamaño = ttk.Combobox(fila2, textvariable=self.tamaño_var, 
                                   values=["10", "12", "15", "18", "20", "25"], 
                                   width=8, state="readonly")
        combo_tamaño.pack(side=tk.LEFT, padx=(0, 20))
        combo_tamaño.bind("<<ComboboxSelected>>", self.cambiar_tamaño)
        
        # Dificultad
        ttk.Label(fila2, text="Dificultad:").pack(side=tk.LEFT, padx=(0, 5))
        self.dificultad_var = tk.StringVar(value="medio")
        combo_dificultad = ttk.Combobox(fila2, textvariable=self.dificultad_var, 
                                       values=["infantil", "fácil", "medio", "difícil", "experto"], 
                                       width=10, state="readonly")
        combo_dificultad.pack(side=tk.LEFT, padx=(0, 20))
        combo_dificultad.bind("<<ComboboxSelected>>", self.cambiar_dificultad)
        
        # Categorías
        ttk.Label(fila2, text="Categorías:").pack(side=tk.LEFT, padx=(0, 5))
        self.categorias_var = tk.StringVar(value="animales, frutas")
        combo_categorias = ttk.Combobox(fila2, textvariable=self.categorias_var, 
                                       values=["animales", "animales, frutas", "animales, países", 
                                               "frutas, colores", "deportes, ciudades", "todas"], 
                                       width=15, state="readonly")
        combo_categorias.pack(side=tk.LEFT)
        combo_categorias.bind("<<ComboboxSelected>>", self.cambiar_categorias)
    
    def setup_area_visualizacion(self, parent):
        """Configura el área donde se muestra la sopa de letras"""
        self.frame_visualizacion = ttk.LabelFrame(parent, text="Vista Previa", padding=15)
        self.frame_visualizacion.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Frame interno para la sopa
        self.frame_sopa = ttk.Frame(self.frame_visualizacion)
        self.frame_sopa.pack(expand=True)
        
        # Etiqueta de estado inicial
        self.label_sopa = ttk.Label(self.frame_sopa, text="Generando sopa de letras...", 
                                   font=("Arial", 12))
        self.label_sopa.pack(expand=True)
    
    def setup_botones_accion(self, parent):
        """Configura los botones de acción"""
        frame_botones = ttk.Frame(parent)
        frame_botones.pack(fill=tk.X, pady=(0, 10))
        
        # Botón para generar manualmente
        btn_generar = ttk.Button(frame_botones, text="🔄 Generar Nueva", 
                                command=self.generar_sopa_manual,
                                width=15)
        btn_generar.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para guardar como texto
        btn_txt = ttk.Button(frame_botones, text="💾 Guardar como TXT", 
                            command=self.guardar_como_txt,
                            width=15)
        btn_txt.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para exportar a PDF - ¡ACTUALIZADO!
        if EXPORTADOR_DISPONIBLE:
            btn_pdf = ttk.Button(frame_botones, text="📄 Exportar PDF", 
                                command=self.exportar_pdf,
                                width=15)
            btn_pdf.pack(side=tk.LEFT, padx=(0, 10))
        else:
            btn_pdf = ttk.Button(frame_botones, text="📄 PDF (no disponible)", 
                                command=self.exportador_no_disponible,
                                width=15, state=tk.DISABLED)
            btn_pdf.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para limpiar
        btn_limpiar = ttk.Button(frame_botones, text="🗑️ Limpiar", 
                                command=self.limpiar_campos,
                                width=15)
        btn_limpiar.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para salir
        btn_salir = ttk.Button(frame_botones, text="🚪 Volver", 
                              command=self.salir,
                              width=15)
        btn_salir.pack(side=tk.RIGHT)
    
    def setup_barra_estado(self, parent):
        """Configura la barra de estado"""
        self.barra_estado = ttk.Frame(parent, relief=tk.SUNKEN)
        self.barra_estado.pack(fill=tk.X, pady=(0, 5))
        
        self.label_estado = ttk.Label(self.barra_estado, text="Listo", anchor=tk.W)
        self.label_estado.pack(side=tk.LEFT, padx=5)
        
        self.label_info = ttk.Label(self.barra_estado, text="", anchor=tk.E)
        self.label_info.pack(side=tk.RIGHT, padx=5)
    
    def toggle_auto_generar(self):
        """Activa/desactiva la generación automática"""
        if self.var_auto_generar.get():
            self.generar_sopa_automatica()
    
    def cambiar_modo_visualizacion(self):
        """Cambia entre modo individual y completo"""
        if self.sopa_actual:
            self.mostrar_sopa(self.sopa_actual)
    
    def cambiar_tamaño(self, event=None):
        """Cambia el tamaño de la sopa"""
        self.tamaño_actual = int(self.tamaño_var.get())
        if self.var_auto_generar.get():
            self.generar_sopa_automatica()
    
    def cambiar_dificultad(self, event=None):
        """Cambia la dificultad de la sopa"""
        self.dificultad_actual = self.dificultad_var.get()
        if self.var_auto_generar.get():
            self.generar_sopa_automatica()
    
    def cambiar_categorias(self, event=None):
        """Cambia las categorías de palabras"""
        cats = self.categorias_var.get()
        if cats == "todas":
            self.categorias_actuales = ["animales", "frutas", "colores", "países", "deportes", "ciudades"]
        else:
            self.categorias_actuales = [c.strip() for c in cats.split(",")]
        
        if self.var_auto_generar.get():
            self.generar_sopa_automatica()
    
    def generar_sopa_automatica(self):
        """Genera una sopa automáticamente basada en la configuración"""
        if not SOPA_MODULE_AVAILABLE:
            self.mostrar_error_sopa()
            return
        
        try:
            # Actualizar barra de estado
            self.label_estado.config(text="Generando sopa de letras...")
            self.parent.update()
            
            # Generar sopa
            resultado = generar_sopa_rapida(
                categorias=self.categorias_actuales,
                tamaño=self.tamaño_actual,
                dificultad=self.dificultad_actual
            )
            
            if resultado:
                # Guardar datos
                self.sopa_actual = resultado['tablero']
                self.palabras_actuales = resultado['palabras']
                
                # Mostrar sopa
                self.mostrar_sopa(self.sopa_actual)
                
                # Actualizar lista de palabras
                self.actualizar_lista_palabras()
                
                # Actualizar barra de estado
                info = f"Palabras: {len(self.palabras_actuales)} | Tamaño: {self.tamaño_actual}×{self.tamaño_actual}"
                self.label_info.config(text=info)
                self.label_estado.config(text="Sopa generada exitosamente")
            else:
                self.mostrar_error_generacion()
                
        except Exception as e:
            self.mostrar_error(f"Error al generar sopa: {str(e)}")
    
    def generar_sopa_manual(self):
        """Genera una sopa manualmente cuando se presiona el botón"""
        self.generar_sopa_automatica()
    
    def mostrar_sopa(self, sopa):
        """Muestra la sopa de letras en la interfaz"""
        # Limpiar frame de sopa
        for widget in self.frame_sopa.winfo_children():
            widget.destroy()
        
        if not sopa:
            ttk.Label(self.frame_sopa, text="No hay sopa generada", 
                     font=("Arial", 12)).pack(expand=True)
            return
        
        tamaño = len(sopa)
        
        # Crear frame para centrar
        frame_contenedor = ttk.Frame(self.frame_sopa)
        frame_contenedor.pack(expand=True)
        
        # Modo de visualización
        if self.var_modo_individual.get():
            self.mostrar_cuadros_individuales(sopa, frame_contenedor)
        else:
            self.mostrar_cuadro_completo(sopa, frame_contenedor)
    
    def mostrar_cuadros_individuales(self, sopa, parent):
        """Muestra la sopa con cuadros individuales"""
        tamaño = len(sopa)
        
        for i in range(tamaño):
            fila_frame = ttk.Frame(parent)
            fila_frame.pack()
            
            for j in range(tamaño):
                letra = sopa[i][j]
                lbl = tk.Label(fila_frame, text=letra, font=("Courier", 14, "bold"),
                              width=3, height=1, relief=tk.RIDGE, bg="white")
                lbl.pack(side=tk.LEFT, padx=1, pady=1)
    
    def mostrar_cuadro_completo(self, sopa, parent):
        """Muestra la sopa como un cuadro completo"""
        tamaño = len(sopa)
        
        # Crear texto para mostrar
        texto_sopa = ""
        for fila in sopa:
            texto_sopa += " ".join(fila) + "\n"
        
        # Crear widget de texto para mejor control
        texto_widget = tk.Text(parent, font=("Courier", 12, "bold"), 
                              width=tamaño*3, height=tamaño,
                              bg="white", relief=tk.SUNKEN, 
                              borderwidth=2, wrap=tk.NONE)
        
        # Configurar tags para centrado
        texto_widget.tag_configure("center", justify='center')
        
        # Insertar texto
        texto_widget.insert(1.0, texto_sopa)
        texto_widget.tag_add("center", "1.0", "end")
        texto_widget.config(state=tk.DISABLED)  # Solo lectura
        
        # Añadir scrollbars si es muy grande
        if tamaño > 20:
            scroll_y = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=texto_widget.yview)
            scroll_x = ttk.Scrollbar(parent, orient=tk.HORIZONTAL, command=texto_widget.xview)
            texto_widget.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
            
            texto_widget.grid(row=0, column=0, sticky="nsew")
            scroll_y.grid(row=0, column=1, sticky="ns")
            scroll_x.grid(row=1, column=0, sticky="ew")
            
            parent.grid_rowconfigure(0, weight=1)
            parent.grid_columnconfigure(0, weight=1)
        else:
            texto_widget.pack(padx=10, pady=10)
    
    def actualizar_lista_palabras(self):
        """Actualiza el área de texto inferior con las palabras generadas"""
        if not self.palabras_actuales:
            return
        
        # Limpiar área inferior
        self.texto_inferior.delete(1.0, tk.END)
        
        # Agrupar palabras por longitud
        palabras_por_longitud = {}
        for palabra in self.palabras_actuales:
            longitud = len(palabra)
            if longitud not in palabras_por_longitud:
                palabras_por_longitud[longitud] = []
            palabras_por_longitud[longitud].append(palabra)
        
        # Insertar palabras organizadas
        texto = "PALABRAS A ENCONTRAR:\n\n"
        
        for longitud in sorted(palabras_por_longitud.keys(), reverse=True):
            texto += f"{longitud} letras:\n"
            palabras = palabras_por_longitud[longitud]
            
            # Mostrar en grupos de 5
            for i in range(0, len(palabras), 5):
                grupo = palabras[i:i+5]
                texto += "  " + ", ".join(grupo) + "\n"
            texto += "\n"
        
        self.texto_inferior.insert(1.0, texto)
    
    def guardar_como_txt(self):
        """Guarda la sopa como archivo de texto"""
        if not self.sopa_actual:
            messagebox.showwarning("Advertencia", "No hay sopa generada para guardar")
            return
        
        # Obtener rutas
        archivo = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar sopa de letras como texto"
        )
        
        if not archivo:
            return
        
        try:
            # Obtener contenidos
            texto_superior = self.texto_superior.get(1.0, tk.END).strip()
            texto_inferior = self.texto_inferior.get(1.0, tk.END).strip()
            
            # Construir contenido del archivo
            contenido = f"{'='*50}\n"
            contenido += f"{texto_superior}\n"
            contenido += f"{'='*50}\n\n"
            
            # Agregar sopa
            tamaño = len(self.sopa_actual)
            contenido += f"SOPA DE LETRAS ({tamaño}×{tamaño})\n"
            contenido += "-" * (tamaño * 2) + "\n"
            
            for fila in self.sopa_actual:
                contenido += " ".join(fila) + "\n"
            
            contenido += "-" * (tamaño * 2) + "\n\n"
            contenido += f"{texto_inferior}\n"
            contenido += f"{'='*50}\n"
            contenido += f"Generado con KDP Pro - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            
            # Guardar archivo
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(contenido)
            
            messagebox.showinfo("Éxito", f"Sopa guardada exitosamente en:\n{archivo}")
            self.label_estado.config(text=f"Guardado: {os.path.basename(archivo)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{str(e)}")
    
    def exportar_pdf(self):
        """Exporta la sopa a PDF usando el exportador profesional"""
        if not self.sopa_actual:
            messagebox.showwarning("Advertencia", "No hay sopa generada para exportar")
            return
        
        if not EXPORTADOR_DISPONIBLE:
            self.exportador_no_disponible()
            return
        
        try:
            # Crear ventana de opciones de PDF
            ventana_opciones = tk.Toplevel(self.parent)
            ventana_opciones.title("Opciones de Exportación PDF")
            ventana_opciones.geometry("400x300")
            ventana_opciones.transient(self.parent)
            ventana_opciones.grab_set()
            
            # Centrar ventana
            ventana_opciones.update_idletasks()
            x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (400 // 2)
            y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (300 // 2)
            ventana_opciones.geometry(f"+{x}+{y}")
            
            # Frame principal
            frame_principal = ttk.Frame(ventana_opciones, padding=20)
            frame_principal.pack(fill=tk.BOTH, expand=True)
            
            # Título
            ttk.Label(frame_principal, 
                     text="Exportar a PDF - Amazon KDP",
                     font=("Arial", 14, "bold")).pack(pady=(0, 20))
            
            # Formato de página
            frame_formato = ttk.LabelFrame(frame_principal, text="Formato de Página", padding=10)
            frame_formato.pack(fill=tk.X, pady=(0, 15))
            
            self.formato_var = tk.StringVar(value="carta")
            formatos = [
                ("8.5×11\" (Carta - USA)", "carta"),
                ("6×9\" (Bolsillo)", "6x9"),
                ("8.5×8.5\" (Cuadrado)", "cuadrado"),
                ("A4 (Europa)", "a4"),
                ("A5 (Pequeño)", "a5")
            ]
            
            for texto, valor in formatos:
                rb = ttk.Radiobutton(frame_formato, text=texto, 
                                    variable=self.formato_var, value=valor)
                rb.pack(anchor=tk.W, pady=2)
            
            # Opciones adicionales
            frame_opciones = ttk.LabelFrame(frame_principal, text="Opciones", padding=10)
            frame_opciones.pack(fill=tk.X, pady=(0, 20))
            
            self.incluir_solucion_var = tk.BooleanVar(value=True)
            chk_solucion = ttk.Checkbutton(frame_opciones, 
                                          text="Incluir página con solución",
                                          variable=self.incluir_solucion_var)
            chk_solucion.pack(anchor=tk.W, pady=2)
            
            self.incluir_instrucciones_var = tk.BooleanVar(value=True)
            chk_inst = ttk.Checkbutton(frame_opciones,
                                      text="Incluir instrucciones",
                                      variable=self.incluir_instrucciones_var)
            chk_inst.pack(anchor=tk.W, pady=2)
            
            # Botones
            frame_botones = ttk.Frame(frame_principal)
            frame_botones.pack(fill=tk.X)
            
            btn_cancelar = ttk.Button(frame_botones, text="Cancelar",
                                     command=ventana_opciones.destroy)
            btn_cancelar.pack(side=tk.LEFT, padx=(0, 10))
            
            btn_exportar = ttk.Button(frame_botones, text="Exportar PDF",
                                     command=lambda: self.ejecutar_exportacion_pdf(ventana_opciones),
                                     style="Accent.TButton")
            btn_exportar.pack(side=tk.RIGHT)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir opciones de PDF:\n{str(e)}")
    
    def ejecutar_exportacion_pdf(self, ventana_opciones):
        """Ejecuta la exportación PDF con las opciones seleccionadas"""
        try:
            # Cerrar ventana de opciones
            ventana_opciones.destroy()
            
            # Actualizar barra de estado
            self.label_estado.config(text="Generando PDF...")
            self.parent.update()
            
            # Obtener texto del editor
            texto_superior = self.texto_superior.get(1.0, tk.END).strip()
            texto_inferior = self.texto_inferior.get(1.0, tk.END).strip()
            
            # Extraer título (primera línea del texto superior)
            lineas_superior = texto_superior.split('\n')
            titulo = lineas_superior[0] if lineas_superior else "Sopa de Letras"
            
            # Obtener palabras de la lista
            lineas_inferior = texto_inferior.split('\n')
            palabras_usuario = []
            for linea in lineas_inferior:
                linea_limpia = linea.strip()
                if linea_limpia and ':' not in linea_limpia and len(linea_limpia) > 2:
                    palabras_usuario.append(linea_limpia.upper())
            
            # Si no hay palabras del usuario, usar las generadas
            if not palabras_usuario and self.palabras_actuales:
                palabras_usuario = self.palabras_actuales
            
            # Generar sopa si no hay actual
            if not self.sopa_actual and palabras_usuario:
                # Usar el generador con palabras personalizadas
                sopa_obj = SopaLetras()
                exito = sopa_obj.generar(
                    palabras_personalizadas=palabras_usuario,
                    tamaño=self.tamaño_actual,
                    dificultad=self.dificultad_actual
                )
                
                if exito:
                    contenido = sopa_obj.obtener_contenido()
                    self.sopa_actual = contenido['sopa']
                    self.palabras_actuales = contenido['palabras']
                else:
                    raise Exception("No se pudo generar la sopa con las palabras proporcionadas")
            
            if not self.sopa_actual:
                raise Exception("No hay sopa de letras para exportar")
            
            # Preparar contenido para exportación
            contenido_exportacion = {
                'titulo': titulo,
                'sopa': self.sopa_actual,
                'palabras': self.palabras_actuales,
                'palabras_detalladas': [],
                'tamaño': len(self.sopa_actual),
                'total_palabras': len(self.palabras_actuales),
                'categorias': self.categorias_actuales,
                'texto_superior': texto_superior,
                'texto_inferior': texto_inferior,
                'dificultad': self.dificultad_actual
            }
            
            # Crear detalles de palabras (simplificado)
            for palabra in self.palabras_actuales:
                contenido_exportacion['palabras_detalladas'].append({
                    'texto': palabra,
                    'inicio_fila': 0,
                    'inicio_columna': 0,
                    'fin_fila': 0,
                    'fin_columna': len(palabra) - 1,
                    'direccion': 'H',
                    'direccion_amigable': 'Horizontal (→)'
                })
            
            # Configurar exportador
            formato = self.formato_var.get()
            config = crear_config_por_formato(formato)
            
            # Configurar opciones
            config.incluir_instrucciones = self.incluir_instrucciones_var.get()
            
            # Crear exportador
            exportador = ExportadorPDFKDP(config)
            
            # Exportar
            info = exportador.exportar_sopa_letras(
                contenido_exportacion,
                titulo=titulo
            )
            
            # Mostrar resultado
            self.label_estado.config(text=f"PDF exportado: {os.path.basename(info.archivo_generado)}")
            
            mensaje = f"""
✅ PDF exportado exitosamente:

Archivo: {os.path.basename(info.archivo_generado)}
Ruta: {info.archivo_generado}
Tamaño: {info.tamaño_bytes / 1024:.1f} KB
Páginas: {info.paginas}
Formato: {info.formato.value}
Tiempo: {info.tiempo_generacion:.2f} segundos

¿Quieres abrir el archivo?
            """
            
            if messagebox.askyesno("Exportación Exitosa", mensaje):
                # Intentar abrir el PDF
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(info.archivo_generado)
                    elif os.name == 'posix':  # macOS, Linux
                        os.system(f'open "{info.archivo_generado}"')
                except:
                    messagebox.showinfo("Abrir PDF", 
                                      f"El PDF se ha guardado en:\n{info.archivo_generado}")
            
        except Exception as e:
            messagebox.showerror("Error al exportar PDF", f"{str(e)}")
            self.label_estado.config(text="Error al exportar PDF")
            import traceback
            traceback.print_exc()
    
    def exportador_no_disponible(self):
        """Muestra mensaje cuando el exportador no está disponible"""
        messagebox.showwarning(
            "Exportador no disponible",
            "El módulo de exportación PDF no está disponible.\n\n"
            "Asegúrate de que:\n"
            "1. ReportLab esté instalado: pip install reportlab\n"
            "2. El archivo core/exportador_kdp.py exista\n"
            "3. Las dependencias estén instaladas"
        )
    
    def limpiar_campos(self):
        """Limpia todos los campos del editor"""
        if messagebox.askyesno("Limpiar", "¿Estás seguro de limpiar todos los campos?"):
            self.texto_superior.delete(1.0, tk.END)
            self.texto_inferior.delete(1.0, tk.END)
            
            # Restaurar valores por defecto
            self.tamaño_var.set("15")
            self.dificultad_var.set("medio")
            self.categorias_var.set("animales, frutas")
            self.var_modo_individual.set(False)
            
            # Limpiar sopa
            self.sopa_actual = None
            self.palabras_actuales = []
            
            # Actualizar interfaz
            self.mostrar_sopa(None)
            self.label_estado.config(text="Campos limpiados")
            self.label_info.config(text="")
    
    def mostrar_error_sopa(self):
        """Muestra error cuando el módulo de sopa no está disponible"""
        self.label_sopa.config(text="❌ Módulo de sopa de letras no disponible")
        messagebox.showerror(
            "Módulo no disponible",
            "No se pudo cargar el generador de sopas de letras.\n\n"
            "Asegúrate de que el archivo juegos/sopa_letras.py exista."
        )
    
    def mostrar_error_generacion(self):
        """Muestra error cuando falla la generación"""
        self.label_sopa.config(text="❌ Error al generar sopa")
        messagebox.showerror(
            "Error de generación",
            "No se pudo generar la sopa de letras.\n\n"
            "Posibles causas:\n"
            "• No hay palabras disponibles\n"
            "• Las palabras son muy largas\n"
            "• Error en el generador"
        )
    
    def mostrar_error(self, mensaje):
        """Muestra un mensaje de error general"""
        self.label_estado.config(text="Error")
        messagebox.showerror("Error", mensaje)
    
    def salir(self):
        """Cierra el editor y vuelve al menú principal"""
        if messagebox.askyesno("Salir", "¿Salir del editor de sopa de letras?"):
            self.parent.destroy()


# Función para ejecutar el editor de forma independiente
def main():
    """Función principal para ejecutar el editor independientemente"""
    root = tk.Tk()
    app = EditorSopaLetras(root)
    root.mainloop()


if __name__ == "__main__":
    main()
