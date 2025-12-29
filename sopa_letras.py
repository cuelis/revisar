"""
juegos/sopa_letras.py - VERSIÓN PROFESIONAL
===========================================
Generador profesional de sopas de letras para KDP.
Con colocación inteligente en 8 direcciones.
"""

import random
import math
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any, Set
from datetime import datetime

# Importar desde core
try:
    from core.juego_base import JuegoBase, ConfiguracionKDP, MetadataJuego, Dificultad
    CORE_DISPONIBLE = True
except ImportError:
    CORE_DISPONIBLE = False
    print("⚠️  Usando versiones locales de core")
    
    # Versiones locales mínimas
    class Dificultad(Enum):
        INFANTIL = "infantil"
        FACIL = "facil"
        MEDIO = "medio"
        DIFICIL = "dificil"
        EXPERTO = "experto"
    
    @dataclass
    class ConfiguracionKDP:
        formato_pagina: str = "8.5x11"
        margen_superior: float = 1.0
        margen_inferior: float = 1.0
        margen_izquierdo: float = 1.0
        margen_derecho: float = 1.0
    
    @dataclass
    class MetadataJuego:
        nombre: str = "Sopa de Letras"
        dificultad: Dificultad = Dificultad.MEDIO
        descripcion: str = ""
        palabras_clave: List[str] = field(default_factory=list)
        fecha_creacion: datetime = field(default_factory=datetime.now)
        version: str = "1.0.0"
    
    class JuegoBase:
        def __init__(self, config=None):
            self.config = config or ConfiguracionKDP()
            self.metadata = MetadataJuego()
        
        def generar(self, **kwargs):
            pass
        
        def obtener_contenido(self):
            pass


# ========== ENUMS Y ESTRUCTURAS ==========
class Direccion(Enum):
    """Direcciones posibles para colocar palabras"""
    HORIZONTAL = "H"           # →
    VERTICAL = "V"             # ↓
    DIAGONAL_DERECHA = "DR"    # ↘
    DIAGONAL_IZQUIERDA = "DL"  # ↙
    HORIZONTAL_INVERSA = "HI"  # ←
    VERTICAL_INVERSA = "VI"    # ↑
    DIAGONAL_DERECHA_INVERSA = "DRI"  # ↖
    DIAGONAL_IZQUIERDA_INVERSA = "DLI" # ↗
    
    @staticmethod
    def obtener_direcciones_basicas():
        """Retorna direcciones básicas para dificultad baja"""
        return [
            Direccion.HORIZONTAL,
            Direccion.VERTICAL
        ]
    
    @staticmethod
    def obtener_direcciones_intermedias():
        """Retorna direcciones para dificultad media"""
        return [
            Direccion.HORIZONTAL,
            Direccion.VERTICAL,
            Direccion.DIAGONAL_DERECHA,
            Direccion.DIAGONAL_IZQUIERDA
        ]
    
    @staticmethod
    def obtener_direcciones_avanzadas():
        """Retorna todas las direcciones para dificultad alta"""
        return list(Direccion)
    
    @staticmethod
    def obtener_vector(direccion):
        """Retorna el vector (fila, columna) para una dirección"""
        vectores = {
            Direccion.HORIZONTAL: (0, 1),
            Direccion.VERTICAL: (1, 0),
            Direccion.DIAGONAL_DERECHA: (1, 1),
            Direccion.DIAGONAL_IZQUIERDA: (1, -1),
            Direccion.HORIZONTAL_INVERSA: (0, -1),
            Direccion.VERTICAL_INVERSA: (-1, 0),
            Direccion.DIAGONAL_DERECHA_INVERSA: (-1, -1),
            Direccion.DIAGONAL_IZQUIERDA_INVERSA: (-1, 1)
        }
        return vectores.get(direccion, (0, 1))
    
    def obtener_nombre_amigable(self):
        """Retorna un nombre amigable para la dirección"""
        nombres = {
            Direccion.HORIZONTAL: "Horizontal (→)",
            Direccion.VERTICAL: "Vertical (↓)",
            Direccion.DIAGONAL_DERECHA: "Diagonal Derecha (↘)",
            Direccion.DIAGONAL_IZQUIERDA: "Diagonal Izquierda (↙)",
            Direccion.HORIZONTAL_INVERSA: "Horizontal Inversa (←)",
            Direccion.VERTICAL_INVERSA: "Vertical Inversa (↑)",
            Direccion.DIAGONAL_DERECHA_INVERSA: "Diagonal Derecha Inversa (↖)",
            Direccion.DIAGONAL_IZQUIERDA_INVERSA: "Diagonal Izquierda Inversa (↗)"
        }
        return nombres.get(self, self.value)


@dataclass
class ConfiguracionSopa:
    """Configuración específica para sopas de letras"""
    tamaño: int = 15
    direcciones_habilitadas: List[Direccion] = field(default_factory=Direccion.obtener_direcciones_intermedias)
    palabras_por_sopa: int = 15
    longitud_min_palabra: int = 3
    longitud_max_palabra: int = 10
    permitir_superposicion: bool = True
    permitir_cruces: bool = True
    densidad_palabras: float = 0.6  # 60% del espacio para palabras
    mostrar_bordes: bool = True
    relleno_inteligente: bool = True
    
    def a_dict(self) -> Dict[str, Any]:
        """Convierte a diccionario"""
        return {
            'tamaño': self.tamaño,
            'palabras_por_sopa': self.palabras_por_sopa,
            'densidad_palabras': self.densidad_palabras,
            'direcciones_habilitadas': [d.value for d in self.direcciones_habilitadas]
        }


@dataclass
class PalabraSopa:
    """Representa una palabra colocada en la sopa"""
    texto: str
    fila_inicio: int
    col_inicio: int
    direccion: Direccion
    encontrada: bool = False
    
    def obtener_posiciones(self) -> List[Tuple[int, int]]:
        """Retorna todas las posiciones (fila, col) que ocupa la palabra"""
        posiciones = []
        fila, col = self.fila_inicio, self.col_inicio
        dir_f, dir_c = Direccion.obtener_vector(self.direccion)
        
        for i in range(len(self.texto)):
            nueva_fila = fila + (i * dir_f)
            nueva_col = col + (i * dir_c)
            posiciones.append((nueva_fila, nueva_col))
        
        return posiciones
    
    def obtener_letra_en(self, fila: int, col: int) -> Optional[str]:
        """Retorna la letra en una posición específica, o None si no está en la palabra"""
        posiciones = self.obtener_posiciones()
        
        for i, (f, c) in enumerate(posiciones):
            if f == fila and c == col:
                return self.texto[i]
        
        return None
    
    def obtener_direccion_amigable(self) -> str:
        """Retorna el nombre amigable de la dirección"""
        return self.direccion.obtener_nombre_amigable()
    
    def obtener_extremos(self) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """Retorna las posiciones de inicio y fin"""
        posiciones = self.obtener_posiciones()
        inicio = posiciones[0] if posiciones else (self.fila_inicio, self.col_inicio)
        fin = posiciones[-1] if posiciones else (self.fila_inicio, self.col_inicio)
        return inicio, fin


class DiccionarioTematicoBasico:
    """Diccionario básico de categorías temáticas"""
    
    def __init__(self):
        self.categorias = self._crear_categorias_basicas()
    
    def _crear_categorias_basicas(self) -> Dict[str, List[str]]:
        """Crea categorías básicas para pruebas"""
        return {
            "animales": [
                "LEÓN", "TIGRE", "ELEFANTE", "JIRAFA", "CEBRA",
                "MONO", "OSO", "LOBO", "ZORRO", "CONEJO",
                "ARDILLA", "BALLENA", "DELFÍN", "TIBURÓN", "ÁGUILA",
                "HALCÓN", "COLIBRÍ", "CANGURO", "KOALA", "PANDA"
            ],
            "frutas": [
                "MANZANA", "NARANJA", "PLÁTANO", "UVA", "FRESA",
                "SANDÍA", "MELÓN", "PIÑA", "MANGO", "PAPAYA",
                "KIWI", "CEREZA", "PERA", "MELOCOTÓN", "CIRUELA",
                "LIMÓN", "LIMA", "GRANADA", "HIGO", "MARACUYÁ"
            ],
            "colores": [
                "ROJO", "AZUL", "VERDE", "AMARILLO", "ROSADO",
                "NARANJA", "MORADO", "BLANCO", "NEGRO", "GRIS",
                "MARRÓN", "CELESTE", "VIOLETA", "DORADO", "PLATEADO",
                "TURQUESA", "ESMERALDA", "BERMELLÓN", "CAFÉ", "BEIGE"
            ],
            "paises": [
                "ESPAÑA", "MÉXICO", "ARGENTINA", "CHILE", "COLOMBIA",
                "PERÚ", "BRASIL", "EEUU", "CANADÁ", "FRANCIA",
                "ITALIA", "ALEMANIA", "INGLATERRA", "JAPÓN", "CHINA",
                "INDIA", "AUSTRALIA", "RUSIA", "EGIPTO", "GRECIA"
            ],
            "deportes": [
                "FÚTBOL", "BALONCESTO", "TENIS", "NATACIÓN", "CICLISMO",
                "ATLETISMO", "BOXEO", "JUDO", "KARATE", "GIMNASIA",
                "VOLEIBOL", "BÉISBOL", "RUGBY", "CRICKET", "HOCKEY",
                "GOLF", "SURF", "ESQUÍ", "PATINAJE", "ESCALADA"
            ],
            "ciudades": [
                "MADRID", "BARCELONA", "VALENCIA", "SEVILLA", "BILBAO",
                "MÁLAGA", "MÉXICO", "BUENOSAIRES", "SANTIAGO", "BOGOTÁ",
                "LIMA", "SÃOPAULO", "NUEVAYORK", "LOSÁNGELES", "PARÍS",
                "LONDRES", "ROMA", "TOKIO", "BEIJING", "SIDNEY"
            ],
            "profesiones": [
                "MÉDICO", "INGENIERO", "PROFESOR", "ABOGADO", "ARQUITECTO",
                "ENFERMERO", "POLICÍA", "BOMBERO", "JUEZ", "PERIODISTA",
                "CIENTÍFICO", "ARTISTA", "MÚSICO", "ACTOR", "ESCRITOR",
                "PROGRAMADOR", "COCINERO", "PILOTO", "AGRICULTOR", "COMERCIANTE"
            ],
            "verbos": [
                "CORRER", "SALTAR", "HABLAR", "ESCUCHAR", "ESCRIBIR",
                "LEER", "ESTUDIAR", "TRABAJAR", "VIAJAR", "CANTAR",
                "BAILAR", "NADAR", "CONDUCIR", "VOLAR", "COCINAR",
                "CONSTRUIR", "CREAR", "PENSAR", "SENTIR", "AMAR"
            ]
        }
    
    def obtener_categorias(self) -> List[str]:
        """Retorna lista de categorías disponibles"""
        return list(self.categorias.keys())
    
    def obtener_palabras_categoria(self, categoria: str, cantidad: int = 10) -> List[str]:
        """Obtiene palabras de una categoría específica"""
        if categoria not in self.categorias:
            return []
        
        palabras = self.categorias[categoria]
        if cantidad >= len(palabras):
            return palabras.copy()
        
        return random.sample(palabras, cantidad)
    
    def obtener_palabras_mezcladas(self, categorias: List[str], cantidad_por_cat: int = 5) -> List[str]:
        """Mezcla palabras de múltiples categorías"""
        palabras_mezcladas = []
        
        for categoria in categorias:
            if categoria in self.categorias:
                palabras = self.obtener_palabras_categoria(categoria, cantidad_por_cat)
                palabras_mezcladas.extend(palabras)
        
        random.shuffle(palabras_mezcladas)
        return palabras_mezcladas
    
    def agregar_categoria(self, nombre: str, palabras: List[str]):
        """Agrega una nueva categoría al diccionario"""
        self.categorias[nombre] = [p.upper() for p in palabras]
    
    def eliminar_categoria(self, nombre: str) -> bool:
        """Elimina una categoría del diccionario"""
        if nombre in self.categorias:
            del self.categorias[nombre]
            return True
        return False
    
    def buscar_palabra(self, palabra: str) -> List[str]:
        """Busca en qué categorías aparece una palabra"""
        palabra_upper = palabra.upper()
        categorias_encontradas = []
        
        for categoria, palabras in self.categorias.items():
            if palabra_upper in palabras:
                categorias_encontradas.append(categoria)
        
        return categorias_encontradas


class EstadisticasSopa:
    """Maneja estadísticas de la sopa generada"""
    
    def __init__(self):
        self.datos = {
            'palabras_colocadas': 0,
            'palabras_intentadas': 0,
            'intentos_fallidos': 0,
            'direcciones_usadas': {},
            'densidad_real': 0.0,
            'tiempo_generacion': 0.0
        }
        self.tiempo_inicio = None
    
    def iniciar_tiempo(self):
        """Inicia el cronómetro"""
        self.tiempo_inicio = datetime.now()
    
    def finalizar_tiempo(self):
        """Finaliza el cronómetro y calcula tiempo"""
        if self.tiempo_inicio:
            tiempo_transcurrido = datetime.now() - self.tiempo_inicio
            self.datos['tiempo_generacion'] = tiempo_transcurrido.total_seconds()
    
    def registrar_palabra_colocada(self, direccion: Direccion):
        """Registra una palabra colocada exitosamente"""
        self.datos['palabras_colocadas'] += 1
        self.datos['palabras_intentadas'] += 1
        
        dir_key = direccion.value
        self.datos['direcciones_usadas'][dir_key] = self.datos['direcciones_usadas'].get(dir_key, 0) + 1
    
    def registrar_intento_fallido(self):
        """Registra un intento fallido de colocación"""
        self.datos['intentos_fallidos'] += 1
        self.datos['palabras_intentadas'] += 1
    
    def calcular_densidad(self, tamaño: int, palabras_colocadas: int, longitud_promedio: float):
        """Calcula la densidad real de palabras"""
        espacio_total = tamaño * tamaño
        espacio_palabras = palabras_colocadas * longitud_promedio
        self.datos['densidad_real'] = espacio_palabras / espacio_total if espacio_total > 0 else 0
    
    def obtener_resumen(self) -> Dict[str, Any]:
        """Retorna un resumen de las estadísticas"""
        exito = 0
        if self.datos['palabras_intentadas'] > 0:
            exito = (self.datos['palabras_colocadas'] / self.datos['palabras_intentadas']) * 100
        
        direccion_mas_usada = None
        max_usos = 0
        
        for direccion, usos in self.datos['direcciones_usadas'].items():
            if usos > max_usos:
                max_usos = usos
                direccion_mas_usada = direccion
        
        return {
            'palabras_colocadas': self.datos['palabras_colocadas'],
            'palabras_intentadas': self.datos['palabras_intentadas'],
            'exito_porcentaje': round(exito, 2),
            'intentos_fallidos': self.datos['intentos_fallidos'],
            'densidad_real': round(self.datos['densidad_real'] * 100, 2),
            'direccion_mas_usada': direccion_mas_usada,
            'tiempo_segundos': round(self.datos['tiempo_generacion'], 3)
        }
    
    def obtener_direcciones_usadas(self) -> List[Tuple[str, int]]:
        """Retorna lista de direcciones usadas y su frecuencia"""
        return sorted(
            [(d, c) for d, c in self.datos['direcciones_usadas'].items()],
            key=lambda x: x[1],
            reverse=True
        )


# ========== CLASE PRINCIPAL ==========
class SopaLetras(JuegoBase):
    """Generador profesional de sopas de letras"""
    
    def __init__(self, config: Optional[ConfiguracionKDP] = None):
        """Inicializa el generador"""
        super().__init__(config)
        
        # Configuración específica
        self.config_sopa = ConfiguracionSopa()
        
        # Diccionario temático
        self.diccionario = DiccionarioTematicoBasico()
        
        # Sistema de estadísticas
        self.estadisticas = EstadisticasSopa()
        
        # Estado interno
        self.sopa: List[List[str]] = []  # Matriz de letras
        self.palabras: List[PalabraSopa] = []
        self.texto_superior: str = ""
        self.texto_inferior: str = ""
        
        # Actualizar metadatos
        if CORE_DISPONIBLE:
            self.metadata.nombre = "Sopa de Letras Profesional"
            self.metadata.descripcion = "Generada con algoritmo inteligente"
            self.metadata.palabras_clave = ["sopa de letras", "pasatiempo", "KDP", "crucigrama"]
    
    # ========== MÉTODOS PÚBLICOS PRINCIPALES ==========
    
    def generar(self, **kwargs) -> bool:
        """
        Genera una sopa de letras profesional.
        
        Args:
            categorias: Lista de categorías para obtener palabras
            palabras_personalizadas: Lista de palabras específicas
            tamaño: Tamaño de la cuadrícula
            dificultad: Nivel de dificultad
            titulo: Título para la sopa
        
        Returns:
            True si se generó exitosamente
        """
        try:
            # Iniciar estadísticas
            self.estadisticas.iniciar_tiempo()
            
            # Obtener parámetros
            categorias = kwargs.get('categorias', ["animales", "frutas"])
            palabras_personalizadas = kwargs.get('palabras_personalizadas', [])
            tamaño = kwargs.get('tamaño', self.config_sopa.tamaño)
            dificultad = kwargs.get('dificultad', "medio")
            titulo = kwargs.get('titulo', "Sopa de Letras")
            
            # Configurar según dificultad
            self._configurar_por_dificultad(dificultad, tamaño)
            
            # Obtener palabras
            if palabras_personalizadas:
                palabras = [p.upper() for p in palabras_personalizadas]
            else:
                palabras = self.diccionario.obtener_palabras_mezcladas(
                    categorias, 
                    cantidad_por_cat=max(3, self.config_sopa.palabras_por_sopa // len(categorias))
                )
            
            # Filtrar palabras válidas
            palabras = self._filtrar_palabras_validas(palabras, tamaño)
            
            if not palabras:
                print("❌ No hay palabras válidas para generar la sopa")
                self.estadisticas.finalizar_tiempo()
                return False
            
            # Ordenar por longitud (más largas primero)
            palabras.sort(key=len, reverse=True)
            
            # Inicializar sopa vacía
            self.sopa = [[' ' for _ in range(tamaño)] for _ in range(tamaño)]
            self.palabras = []
            
            # Colocar palabras
            palabras_colocadas = self._colocar_palabras_inteligente(palabras)
            
            # Calcular longitud promedio para estadísticas
            if palabras_colocadas > 0:
                longitudes = [len(p) for p in palabras[:palabras_colocadas]]
                longitud_promedio = sum(longitudes) / len(longitudes)
                self.estadisticas.calcular_densidad(tamaño, palabras_colocadas, longitud_promedio)
            
            # Rellenar espacios vacíos
            if self.config_sopa.relleno_inteligente:
                self._rellenar_espacios_inteligente()
            else:
                self._rellenar_espacios_simple()
            
            # Actualizar textos
            self._actualizar_textos(titulo, dificultad, categorias)
            
            # Actualizar estadísticas y metadatos
            self.estadisticas.finalizar_tiempo()
            self._actualizar_metadatos(dificultad, palabras_colocadas)
            
            print(f"✅ Sopa generada exitosamente: {palabras_colocadas} palabras colocadas")
            
            # Mostrar resumen estadístico
            resumen = self.estadisticas.obtener_resumen()
            print(f"   Éxito: {resumen['exito_porcentaje']}% | Tiempo: {resumen['tiempo_segundos']}s")
            
            return True
            
        except Exception as e:
            print(f"❌ Error generando sopa: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def obtener_contenido(self) -> Dict[str, Any]:
        """Retorna el contenido para mostrar/exportar"""
        contenido = {
            'sopa': self.sopa,
            'palabras': [p.texto for p in self.palabras],
            'palabras_detalladas': [
                {
                    'texto': p.texto,
                    'fila': p.fila_inicio,
                    'columna': p.col_inicio,
                    'direccion': p.direccion.value,
                    'direccion_amigable': p.obtener_direccion_amigable()
                }
                for p in self.palabras
            ],
            'texto_superior': self.texto_superior,
            'texto_inferior': self.texto_inferior,
            'config_sopa': self.config_sopa.a_dict(),
            'total_palabras': len(self.palabras),
            'tamaño': len(self.sopa),
            'estadisticas': self.estadisticas.obtener_resumen()
        }
        
        # Agregar versión con bordes si está configurado
        if self.config_sopa.mostrar_bordes:
            contenido['sopa_con_bordes'] = self._agregar_bordes_a_sopa()
        
        return contenido
    
    def obtener_solucion(self) -> Dict[str, Any]:
        """Retorna la solución con palabras resaltadas"""
        # Crear copia con palabras marcadas
        sopa_solucion = [fila.copy() for fila in self.sopa]
        
        for palabra in self.palabras:
            posiciones = palabra.obtener_posiciones()
            for fila, col in posiciones:
                if 0 <= fila < len(sopa_solucion) and 0 <= col < len(sopa_solucion[0]):
                    # Marcar como parte de palabra (usamos paréntesis)
                    letra_original = sopa_solucion[fila][col]
                    sopa_solucion[fila][col] = f"({letra_original})"
        
        # Crear lista de palabras con información detallada
        palabras_detalladas = []
        for palabra in self.palabras:
            inicio, fin = palabra.obtener_extremos()
            palabras_detalladas.append({
                'texto': palabra.texto,
                'inicio_fila': inicio[0],
                'inicio_columna': inicio[1],
                'fin_fila': fin[0],
                'fin_columna': fin[1],
                'direccion': palabra.direccion.value,
                'direccion_amigable': palabra.obtener_direccion_amigable()
            })
        
        return {
            'sopa': sopa_solucion,
            'palabras_detalladas': palabras_detalladas,
            'texto_superior': self.texto_superior,
            'texto_inferior': self.texto_inferior + "\n\n" + self._crear_texto_solucion(),
            'total_palabras': len(self.palabras)
        }
    
    def set_texto_superior(self, texto: str):
        """Establece texto superior"""
        self.texto_superior = texto
    
    def set_texto_inferior(self, texto: str):
        """Establece texto inferior"""
        self.texto_inferior = texto
    
    def obtener_diccionario(self) -> DiccionarioTematicoBasico:
        """Retorna el diccionario temático"""
        return self.diccionario
    
    def validar(self) -> bool:
        """Valida que la sopa sea correcta"""
        try:
            if not self.sopa or len(self.sopa) == 0:
                return False
            
            tamaño = len(self.sopa)
            
            # Verificar que todas las palabras estén en la sopa
            for palabra in self.palabras:
                posiciones = palabra.obtener_posiciones()
                
                for fila, col in posiciones:
                    if (fila < 0 or fila >= tamaño or 
                        col < 0 or col >= tamaño):
                        return False
                    
                    # Verificar que la letra coincida
                    letra_sopa = self.sopa[fila][col]
                    letra_palabra = palabra.obtener_letra_en(fila, col)
                    
                    if letra_sopa != letra_palabra:
                        return False
            
            # Verificar que no haya espacios vacíos
            for fila in range(tamaño):
                for col in range(tamaño):
                    if self.sopa[fila][col] == ' ':
                        return False
            
            return True
            
        except Exception:
            return False
    
    def mostrar_sopa(self, mostrar_solucion: bool = False) -> str:
        """Muestra la sopa en formato legible por consola"""
        if not self.sopa:
            return "Sopa no generada aún"
        
        tamaño = len(self.sopa)
        resultado = []
        
        # Encabezado
        resultado.append("=" * (tamaño * 2 + 3))
        resultado.append("SOPA DE LETRAS")
        resultado.append("=" * (tamaño * 2 + 3))
        
        # Números de columna
        encabezado_cols = "   "
        for i in range(tamaño):
            encabezado_cols += f"{i:2}"
        resultado.append(encabezado_cols)
        
        # Separador
        resultado.append("  +" + "-" * (tamaño * 2) + "+")
        
        # Filas con números
        for i in range(tamaño):
            fila_str = f"{i:2}|"
            for j in range(tamaño):
                letra = self.sopa[i][j]
                if mostrar_solucion and any(p.obtener_letra_en(i, j) for p in self.palabras):
                    fila_str += f"\033[92m{letra}\033[0m "  # Verde para palabras
                else:
                    fila_str += f"{letra} "
            fila_str += "|"
            resultado.append(fila_str)
        
        # Separador
        resultado.append("  +" + "-" * (tamaño * 2) + "+")
        
        return "\n".join(resultado)
    
    def exportar_txt(self, incluir_solucion: bool = False) -> str:
        """Exporta la sopa a formato texto"""
        if not self.sopa:
            return ""
        
        tamaño = len(self.sopa)
        resultado = []
        
        # Texto superior
        if self.texto_superior:
            resultado.append(self.texto_superior)
            resultado.append("")
        
        # Sopa
        resultado.append("SOPA DE LETRAS")
        resultado.append("=" * (tamaño * 2 - 1))
        
        for fila in self.sopa:
            resultado.append(" ".join(fila))
        
        resultado.append("=" * (tamaño * 2 - 1))
        resultado.append("")
        
        # Lista de palabras
        resultado.append(f"Palabras a encontrar ({len(self.palabras)}):")
        resultado.append("-" * 30)
        
        # Agrupar palabras por longitud
        palabras_por_longitud = {}
        for palabra in self.palabras:
            longitud = len(palabra.texto)
            if longitud not in palabras_por_longitud:
                palabras_por_longitud[longitud] = []
            palabras_por_longitud[longitud].append(palabra.texto)
        
        # Mostrar por grupos
        for longitud in sorted(palabras_por_longitud.keys(), reverse=True):
            resultado.append(f"\n{longitud} letras:")
            palabras = palabras_por_longitud[longitud]
            # Mostrar en columnas
            columnas = 3
            for i in range(0, len(palabras), columnas):
                linea = "  ".join(palabras[i:i+columnas])
                resultado.append(f"  {linea}")
        
        resultado.append("")
        
        # Texto inferior
        if self.texto_inferior:
            resultado.append(self.texto_inferior)
        
        # Solución si se solicita
        if incluir_solucion:
            resultado.append("\n" + "=" * 40)
            resultado.append("SOLUCIÓN")
            resultado.append("=" * 40)
            
            solucion = self.obtener_solucion()
            for palabra_info in solucion['palabras_detalladas']:
                resultado.append(
                    f"{palabra_info['texto']:15} "
                    f"Inicio: ({palabra_info['inicio_fila']},{palabra_info['inicio_columna']}) "
                    f"Dirección: {palabra_info['direccion_amigable']}"
                )
        
        return "\n".join(resultado)
    
    # ========== MÉTODOS PRIVADOS DE AYUDA ==========
    
    def _configurar_por_dificultad(self, dificultad: str, tamaño: int):
        """Configura parámetros según la dificultad"""
        self.config_sopa.tamaño = tamaño
        
        if dificultad == "infantil":
            self.config_sopa.direcciones_habilitadas = Direccion.obtener_direcciones_basicas()
            self.config_sopa.palabras_por_sopa = max(5, tamaño // 3)
            self.config_sopa.densidad_palabras = 0.4
            self.config_sopa.longitud_min_palabra = 3
            self.config_sopa.longitud_max_palabra = 6
            self.config_sopa.permitir_cruces = True
            self.config_sopa.mostrar_bordes = True
            self.config_sopa.relleno_inteligente = True
            
        elif dificultad == "facil":
            self.config_sopa.direcciones_habilitadas = Direccion.obtener_direcciones_basicas()
            self.config_sopa.palabras_por_sopa = max(8, tamaño // 2)
            self.config_sopa.densidad_palabras = 0.5
            self.config_sopa.longitud_min_palabra = 4
            self.config_sopa.longitud_max_palabra = 8
            self.config_sopa.permitir_cruces = True
            self.config_sopa.mostrar_bordes = True
            self.config_sopa.relleno_inteligente = True
            
        elif dificultad == "medio":
            self.config_sopa.direcciones_habilitadas = Direccion.obtener_direcciones_intermedias()
            self.config_sopa.palabras_por_sopa = max(12, tamaño)
            self.config_sopa.densidad_palabras = 0.6
            self.config_sopa.longitud_min_palabra = 5
            self.config_sopa.longitud_max_palabra = 10
            self.config_sopa.permitir_cruces = True
            self.config_sopa.mostrar_bordes = False
            self.config_sopa.relleno_inteligente = True
            
        elif dificultad == "dificil":
            self.config_sopa.direcciones_habilitadas = Direccion.obtener_direcciones_avanzadas()
            self.config_sopa.palabras_por_sopa = max(15, tamaño * 2 // 3)
            self.config_sopa.densidad_palabras = 0.7
            self.config_sopa.longitud_min_palabra = 6
            self.config_sopa.longitud_max_palabra = 12
            self.config_sopa.permitir_cruces = False
            self.config_sopa.mostrar_bordes = False
            self.config_sopa.relleno_inteligente = True
            
        elif dificultad == "experto":
            self.config_sopa.direcciones_habilitadas = Direccion.obtener_direcciones_avanzadas()
            self.config_sopa.palabras_por_sopa = max(20, tamaño * 3 // 4)
            self.config_sopa.densidad_palabras = 0.8
            self.config_sopa.longitud_min_palabra = 7
            self.config_sopa.longitud_max_palabra = 15
            self.config_sopa.permitir_cruces = False
            self.config_sopa.permitir_superposicion = False
            self.config_sopa.mostrar_bordes = False
            self.config_sopa.relleno_inteligente = True
    
    def _filtrar_palabras_validas(self, palabras: List[str], tamaño: int) -> List[str]:
        """Filtra palabras que no caben en la cuadrícula"""
        validas = []
        
        for palabra in palabras:
            # Limpiar y validar
            palabra_limpia = palabra.upper().strip()
            
            # Validar longitud
            if (len(palabra_limpia) < self.config_sopa.longitud_min_palabra or 
                len(palabra_limpia) > self.config_sopa.longitud_max_palabra):
                continue
            
            # Validar que quepa en la cuadrícula
            max_longitud = tamaño - 2  # Margen para colocación
            if len(palabra_limpia) > max_longitud:
                continue
            
            # Validar caracteres (solo letras)
            if not palabra_limpia.isalpha():
                continue
            
            validas.append(palabra_limpia)
        
        return validas
    
    def _colocar_palabras_inteligente(self, palabras: List[str]) -> int:
        """Coloca palabras en la sopa usando algoritmo inteligente"""
        palabras_colocadas = 0
        tamaño = self.config_sopa.tamaño
        max_intentos = tamaño * 20  # Límite de intentos por palabra
        
        for palabra in palabras:
            if palabras_colocadas >= self.config_sopa.palabras_por_sopa:
                break
            
            colocada = False
            intentos = 0
            
            while not colocada and intentos < max_intentos:
                # Seleccionar dirección aleatoria
                direccion = random.choice(self.config_sopa.direcciones_habilitadas)
                
                # Calcular posición posible
                fila_max, col_max = self._calcular_posicion_maxima(palabra, direccion)
                
                if fila_max < 0 or col_max < 0:
                    intentos += 1
                    self.estadisticas.registrar_intento_fallido()
                    continue
                
                # Seleccionar posición aleatoria
                fila = random.randint(0, fila_max)
                col = random.randint(0, col_max)
                
                # Verificar si se puede colocar
                if self._puede_colocarse(palabra, fila, col, direccion):
                    # Colocar palabra
                    self._colocar_palabra(palabra, fila, col, direccion)
                    palabras_colocadas += 1
                    self.estadisticas.registrar_palabra_colocada(direccion)
                    colocada = True
                else:
                    self.estadisticas.registrar_intento_fallido()
                
                intentos += 1
            
            if not colocada:
                self.estadisticas.registrar_intento_fallido()
                print(f"⚠️  No se pudo colocar: {palabra}")
        
        return palabras_colocadas
    
    def _calcular_posicion_maxima(self, palabra: str, direccion: Direccion) -> Tuple[int, int]:
        """Calcula la posición máxima donde cabría la palabra"""
        tamaño = self.config_sopa.tamaño
        longitud = len(palabra)
        dir_f, dir_c = Direccion.obtener_vector(direccion)
        
        # Calcular límites según dirección
        if dir_f >= 0 and dir_c >= 0:
            # Direcciones hacia abajo y derecha
            return (tamaño - longitud if dir_f > 0 else tamaño - 1,
                    tamaño - longitud if dir_c > 0 else tamaño - 1)
        elif dir_f >= 0 and dir_c <= 0:
            # Direcciones hacia abajo e izquierda
            return (tamaño - longitud if dir_f > 0 else tamaño - 1,
                    longitud - 1 if dir_c < 0 else tamaño - 1)
        elif dir_f <= 0 and dir_c >= 0:
            # Direcciones hacia arriba y derecha
            return (longitud - 1 if dir_f < 0 else tamaño - 1,
                    tamaño - longitud if dir_c > 0 else tamaño - 1)
        else:
            # Direcciones hacia arriba e izquierda
            return (longitud - 1 if dir_f < 0 else tamaño - 1,
                    longitud - 1 if dir_c < 0 else tamaño - 1)
    
    def _puede_colocarse(self, palabra: str, fila: int, col: int, direccion: Direccion) -> bool:
        """Verifica si una palabra puede colocarse en la posición"""
        # Verificar límites
        if not self._verificar_limites(palabra, fila, col, direccion):
            return False
        
        # Verificar superposición si no está permitida
        if not self.config_sopa.permitir_superposicion:
            if self._hay_superposicion(palabra, fila, col, direccion):
                return False
        
        # Verificar cruces si no están permitidos
        if not self.config_sopa.permitir_cruces:
            if self._hay_cruce_invalido(palabra, fila, col, direccion):
                return False
        
        # Verificar que no interfiera con palabras existentes
        return self._es_colocacion_compatible(palabra, fila, col, direccion)
    
    def _verificar_limites(self, palabra: str, fila: int, col: int, direccion: Direccion) -> bool:
        """Verifica que la palabra quepa dentro de los límites"""
        tamaño = self.config_sopa.tamaño
        longitud = len(palabra)
        dir_f, dir_c = Direccion.obtener_vector(direccion)
        
        # Calcular posición final
        fila_final = fila + (longitud - 1) * dir_f
        col_final = col + (longitud - 1) * dir_c
        
        # Verificar que ambas posiciones estén dentro del tablero
        return (0 <= fila < tamaño and 0 <= col < tamaño and
                0 <= fila_final < tamaño and 0 <= col_final < tamaño)
    
    def _hay_superposicion(self, palabra: str, fila: int, col: int, direccion: Direccion) -> bool:
        """Verifica si hay superposición con palabras existentes"""
        posiciones_nueva = self._obtener_posiciones(palabra, fila, col, direccion)
        
        for palabra_existente in self.palabras:
            posiciones_existente = palabra_existente.obtener_posiciones()
            
            # Verificar intersección
            if set(posiciones_nueva).intersection(set(posiciones_existente)):
                return True
        
        return False
    
    def _hay_cruce_invalido(self, palabra: str, fila: int, col: int, direccion: Direccion) -> bool:
        """Verifica si hay cruces inválidos con palabras existentes"""
        tamaño = len(self.sopa)
        
        # Para cada posición que ocuparía la nueva palabra
        for i in range(len(palabra)):
            # Calcular posición actual
            dir_f, dir_c = Direccion.obtener_vector(direccion)
            f = fila + i * dir_f
            c = col + i * dir_c
            
            # Verificar límites
            if not (0 <= f < tamaño and 0 <= c < tamaño):
                continue
            
            # Verificar si ya hay una letra en esta posición
            if self.sopa[f][c] != ' ':
                # Verificar si la letra coincide
                if self.sopa[f][c] != palabra[i]:
                    return True  # Cruz inválido
        
        return False
    
    def _es_colocacion_compatible(self, palabra: str, fila: int, col: int, direccion: Direccion) -> bool:
        """Verifica compatibilidad con letras existentes"""
        tamaño = len(self.sopa)
        dir_f, dir_c = Direccion.obtener_vector(direccion)
        
        for i in range(len(palabra)):
            f = fila + i * dir_f
            c = col + i * dir_c
            
            if not (0 <= f < tamaño and 0 <= c < tamaño):
                return False
            
            letra_existente = self.sopa[f][c]
            if letra_existente != ' ' and letra_existente != palabra[i]:
                return False
        
        return True
    
    def _obtener_posiciones(self, palabra: str, fila: int, col: int, direccion: Direccion) -> List[Tuple[int, int]]:
        """Obtiene todas las posiciones que ocuparía una palabra"""
        posiciones = []
        dir_f, dir_c = Direccion.obtener_vector(direccion)
        
        for i in range(len(palabra)):
            posiciones.append((fila + i * dir_f, col + i * dir_c))
        
        return posiciones
    
    def _colocar_palabra(self, palabra: str, fila: int, col: int, direccion: Direccion):
        """Coloca una palabra en la sopa"""
        # Crear objeto PalabraSopa
        palabra_obj = PalabraSopa(
            texto=palabra,
            fila_inicio=fila,
            col_inicio=col,
            direccion=direccion
        )
        
        # Agregar a lista
        self.palabras.append(palabra_obj)
        
        # Colocar letras en la sopa
        dir_f, dir_c = Direccion.obtener_vector(direccion)
        tamaño = len(self.sopa)
        
        for i in range(len(palabra)):
            f = fila + i * dir_f
            c = col + i * dir_c
            
            if 0 <= f < tamaño and 0 <= c < tamaño:
                self.sopa[f][c] = palabra[i]
    
    def _rellenar_espacios_inteligente(self):
        """Rellena espacios vacíos con letras que formen palabras cortas"""
        tamaño = self.config_sopa.tamaño
        
        # Primera pasada: rellenar con letras comunes
        letras_comunes = "AEOSRINDLCUTMPBGVYQHZFJÑXKW"
        frecuencias = {
            'A': 12.53, 'E': 13.68, 'O': 8.68, 'S': 7.98, 'R': 6.87,
            'I': 6.25, 'N': 6.71, 'D': 5.86, 'L': 4.97, 'C': 4.68,
            'U': 3.93, 'T': 4.63, 'M': 3.15, 'P': 2.51, 'B': 1.42,
            'G': 1.01, 'V': 0.90, 'Y': 0.90, 'Q': 0.88, 'H': 0.70,
            'F': 0.69, 'Z': 0.52, 'Ñ': 0.31, 'J': 0.44, 'X': 0.22,
            'K': 0.02, 'W': 0.01
        }
        
        for i in range(tamaño):
            for j in range(tamaño):
                if self.sopa[i][j] == ' ':
                    # Seleccionar letra basada en posición y letras adyacentes
                    letra = self._seleccionar_letra_inteligente(i, j, frecuencias)
                    self.sopa[i][j] = letra
        
        # Segunda pasada: mejorar legibilidad
        self._mejorar_legibilidad()
    
    def _rellenar_espacios_simple(self):
        """Relleno simple con letras aleatorias"""
        tamaño = self.config_sopa.tamaño
        letras = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
        
        for i in range(tamaño):
            for j in range(tamaño):
                if self.sopa[i][j] == ' ':
                    self.sopa[i][j] = random.choice(letras)
    
    def _seleccionar_letra_inteligente(self, fila: int, col: int, frecuencias: Dict[str, float]) -> str:
        """Selecciona una letra inteligente para una posición"""
        tamaño = len(self.sopa)
        
        # Recolectar letras adyacentes
        adyacentes = []
        
        # Direcciones: arriba, abajo, izquierda, derecha, diagonales
        direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1), 
                      (-1, -1), (-1, 1), (1, -1), (1, 1)]
        
        for dir_f, dir_c in direcciones:
            f = fila + dir_f
            c = col + dir_c
            
            if 0 <= f < tamaño and 0 <= c < tamaño:
                letra = self.sopa[f][c]
                if letra != ' ':
                    adyacentes.append(letra)
        
        # Si hay letras adyacentes, intentar formar combinaciones comunes
        if adyacentes:
            # Combinaciones comunes en español
            combinaciones_comunes = {
                'A': 'LMNSTR', 'E': 'LMNSTR', 'O': 'LMNSTR',
                'S': 'AEIOU', 'M': 'AEIOU', 'N': 'AEIOU',
                'L': 'AEIOU', 'R': 'AEIOU', 'T': 'AEIOUR',
                'D': 'AEIOU', 'C': 'AEIOU', 'P': 'AEIOUR',
                'B': 'AEIOU', 'G': 'AEIOU', 'V': 'AEIOU',
                'Q': 'UEI', 'H': 'AEIOU', 'F': 'AEIOU',
                'Z': 'AEIOU', 'Ñ': 'AEIOU', 'J': 'AEIOU',
                'X': 'AEIOU', 'K': 'AEIOU', 'W': 'AEIOU'
            }
            
            for adyacente in adyacentes:
                if adyacente in combinaciones_comunes:
                    letras_posibles = combinaciones_comunes[adyacente]
                    return random.choice(letras_posibles)
        
        # Si no hay adyacentes o no se encontró combinación, usar frecuencia
        letras = list(frecuencias.keys())
        pesos = list(frecuencias.values())
        return random.choices(letras, weights=pesos, k=1)[0]
    
    def _mejorar_legibilidad(self):
        """Mejora la legibilidad distribuyendo letras"""
        tamaño = len(self.sopa)
        
        # Evitar acumulación de vocales/consonantes
        for _ in range(tamaño * 3):  # Varias pasadas
            i = random.randint(0, tamaño - 1)
            j = random.randint(0, tamaño - 1)
            
            # Verificar si es una letra aleatoria (no parte de palabra)
            es_parte_palabra = False
            for palabra in self.palabras:
                if palabra.obtener_letra_en(i, j):
                    es_parte_palabra = True
                    break
            
            if not es_parte_palabra:
                # Verificar distribución de vocales/consonantes alrededor
                vocales = 0
                consonantes = 0
                
                # Revisar área 3x3
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        if di == 0 and dj == 0:
                            continue
                        
                        ni, nj = i + di, j + dj
                        if 0 <= ni < tamaño and 0 <= nj < tamaño:
                            letra = self.sopa[ni][nj]
                            if letra in "AEIOU":
                                vocales += 1
                            else:
                                consonantes += 1
                
                # Balancear
                letra_actual = self.sopa[i][j]
                es_vocal_actual = letra_actual in "AEIOU"
                
                if es_vocal_actual and vocales > consonantes + 2:
                    # Cambiar a consonante
                    consonantes_posibles = "BCDFGHJKLMNÑPQRSTVWXYZ"
                    self.sopa[i][j] = random.choice(consonantes_posibles)
                elif not es_vocal_actual and consonantes > vocales + 2:
                    # Cambiar a vocal
                    vocales_posibles = "AEIOU"
                    self.sopa[i][j] = random.choice(vocales_posibles)
    
    def _actualizar_textos(self, titulo: str, dificultad: str, categorias: List[str]):
        """Actualiza los textos superior e inferior"""
        # Texto superior
        self.texto_superior = f"""
{'=' * 50}
{titulo.upper()}
{'=' * 50}

Dificultad: {dificultad.title()}
Tamaño: {self.config_sopa.tamaño}×{self.config_sopa.tamaño}
Categorías: {', '.join(categorias).title()}
        """.strip()
        
        # Texto inferior
        total_palabras = len(self.palabras)
        direcciones_usadas = self.estadisticas.obtener_direcciones_usadas()
        direcciones_str = ", ".join([f"{d}({c})" for d, c in direcciones_usadas[:3]])
        
        self.texto_inferior = f"""
Instrucciones: Encuentra las {total_palabras} palabras escondidas en la sopa.
Las palabras pueden estar en dirección: {direcciones_str}

¡Buena suerte!
        """.strip()
    
    def _actualizar_metadatos(self, dificultad: str, palabras_colocadas: int):
        """Actualiza metadatos del juego"""
        # Configurar dificultad
        if CORE_DISPONIBLE:
            if dificultad == "infantil":
                self.metadata.dificultad = Dificultad.INFANTIL
            elif dificultad == "facil":
                self.metadata.dificultad = Dificultad.FACIL
            elif dificultad == "medio":
                self.metadata.dificultad = Dificultad.MEDIO
            elif dificultad == "dificil":
                self.metadata.dificultad = Dificultad.DIFICIL
            elif dificultad == "experto":
                self.metadata.dificultad = Dificultad.EXPERTO
            
            # Actualizar metadatos
            self.metadata.nombre = f"Sopa de Letras - {dificultad.title()}"
            self.metadata.descripcion = (
                f"{palabras_colocadas} palabras en cuadrícula "
                f"{self.config_sopa.tamaño}×{self.config_sopa.tamaño}. "
                f"Generado con algoritmo inteligente."
            )
    
    def _crear_texto_solucion(self) -> str:
        """Crea texto con la solución detallada"""
        resultado = ["SOLUCIÓN DETALLADA:"]
        resultado.append("-" * 40)
        
        for palabra in sorted(self.palabras, key=lambda p: p.texto):
            inicio, fin = palabra.obtener_extremos()
            resultado.append(
                f"{palabra.texto:15} "
                f"Inicio: ({inicio[0]:2},{inicio[1]:2}) "
                f"Fin: ({fin[0]:2},{fin[1]:2}) "
                f"Dirección: {palabra.obtener_direccion_amigable()}"
            )
        
        return "\n".join(resultado)
    
    def _agregar_bordes_a_sopa(self) -> List[List[str]]:
        """Agrega bordes decorativos a la sopa"""
        tamaño = len(self.sopa)
        sopa_con_bordes = []
        
        # Borde superior
        sopa_con_bordes.append(["┌"] + ["─" for _ in range(tamaño)] + ["┐"])
        
        # Filas con bordes laterales
        for i in range(tamaño):
            fila_con_bordes = ["│"]
            for j in range(tamaño):
                fila_con_bordes.append(self.sopa[i][j])
            fila_con_bordes.append("│")
            sopa_con_bordes.append(fila_con_bordes)
        
        # Borde inferior
        sopa_con_bordes.append(["└"] + ["─" for _ in range(tamaño)] + ["┘"])
        
        return sopa_con_bordes


# ========== FUNCIONES DE FÁBRICA Y UTILIDAD ==========
def crear_sopa_letras(config: Optional[ConfiguracionKDP] = None) -> SopaLetras:
    """Función de fábrica para crear instancias de SopaLetras"""
    return SopaLetras(config)


def generar_sopa_rapida(
    categorias: List[str] = None,
    tamaño: int = 15,
    dificultad: str = "medio",
    titulo: str = "Sopa de Letras Rápida"
) -> Optional[Dict[str, Any]]:
    """
    Genera una sopa de letras rápidamente para pruebas.
    
    Args:
        categorias: Categorías de palabras
        tamaño: Tamaño de la cuadrícula
        dificultad: Nivel de dificultad
        titulo: Título para la sopa
    
    Returns:
        Diccionario con la sopa generada o None si falla
    """
    if categorias is None:
        categorias = ["animales", "frutas"]
    
    try:
        sopa = SopaLetras()
        exito = sopa.generar(
            categorias=categorias,
            tamaño=tamaño,
            dificultad=dificultad,
            titulo=titulo
        )
        
        if exito:
            return sopa.obtener_contenido()
        else:
            return None
            
    except Exception as e:
        print(f"Error generando sopa rápida: {e}")
        return None


# ========== EJEMPLO DE USO ==========
if __name__ == "__main__":
    print("🧩 GENERADOR PROFESIONAL DE SOPA DE LETRAS 🧩")
    print("=" * 50)
    
    # Crear instancia
    sopa = SopaLetras()
    
    # Generar sopa de ejemplo
    print("\nGenerando sopa de ejemplo...")
    exito = sopa.generar(
        categorias=["animales", "paises", "deportes"],
        tamaño=12,
        dificultad="medio",
        titulo="Sopa de Letras de Prueba"
    )
    
    if exito:
        print("✅ Sopa generada exitosamente!")
        
        # Mostrar en consola
        print("\n" + sopa.mostrar_sopa())
        
        # Mostrar información
        contenido = sopa.obtener_contenido()
        print(f"\n📊 Estadísticas:")
        print(f"   Palabras colocadas: {contenido['total_palabras']}")
        print(f"   Tamaño: {contenido['tamaño']}×{contenido['tamaño']}")
        print(f"   Éxito de colocación: {contenido['estadisticas']['exito_porcentaje']}%")
        
        # Mostrar palabras
        print(f"\n🔍 Palabras a encontrar ({contenido['total_palabras']}):")
        palabras_por_longitud = {}
        for info in contenido['palabras_detalladas']:
            longitud = len(info['texto'])
            if longitud not in palabras_por_longitud:
                palabras_por_longitud[longitud] = []
            palabras_por_longitud[longitud].append(info['texto'])
        
        for longitud in sorted(palabras_por_longitud.keys(), reverse=True):
            print(f"\n  {longitud} letras:")
            palabras = palabras_por_longitud[longitud]
            for i in range(0, len(palabras), 4):
                print(f"    {'  '.join(palabras[i:i+4])}")
        
        # Exportar a texto
        print("\n💾 Exportando a formato texto...")
        txt_content = sopa.exportar_txt(incluir_solucion=False)
        with open("sopa_ejemplo.txt", "w", encoding="utf-8") as f:
            f.write(txt_content)
        print("✅ Guardado en 'sopa_ejemplo.txt'")
        
        # Validar
        print(f"\n✅ Validación: {'PASS' if sopa.validar() else 'FAIL'}")
        
    else:
        print("❌ Error al generar la sopa")
    
    print("\n" + "=" * 50)
    print("✨ Generador listo para usar en producción ✨")