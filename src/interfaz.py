#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Dibuja la interfaz de la app y barra de progreso de descarga/copia de archivos

Copyright (C) Leandro Pérez
Este proyecto está bajo la Licencia GPLv2 - ver LICENSE para más detalles
"""

import time
import re
import sys
import colorama
import threading
from colorama import Style
from textwrap import TextWrapper

# Imports Simi
from i18n import TEXTOS
from traduccion_rutas import limpia_codigos_color_para_longitud, preparar_texto_para_mostrar

# Para que colorama funcione en la GUI de tkinter
colorama.init(strip=False)

# Constantes caja UI
CARACTER_BORDE = "─"
ANCHO_PANTALLA = 80
PADDING_INT = 3
PADDING_EXT = 4

# Compila el regex una sola vez al iniciar la app
_COLOR_CODE_PATTERN = re.compile(r'\x1b\[[0-9;]*m')

class _EnvolvedorRutas(TextWrapper):
    """ Igual que TextWrapper pero también permite cortar la línea después de "\\" y "/" (rutas sin espacios) """
    wordsep_re = re.compile(r'(\s+|[^\s\\/]*[\\/]|[^\s\\/]+)')

_ENVOLVEDOR = _EnvolvedorRutas(width=ANCHO_PANTALLA - 4 - PADDING_INT * 2)

class TextoAnimado:
    """
    Muestra un texto con puntos animados dentro de la caja mientras se ejecuta una tarea larga
    Uso: with TextoAnimado("Buscando..."):
    No imprimir nada más mientras está activo, ya que reescribe la línea con \\r
    """
    def __init__(self, texto, intervalo=0.4, borrar_al_salir=False):
        self.texto = texto.rstrip('.')
        self.intervalo = intervalo
        self.borrar_al_salir = borrar_al_salir
        self._detener = threading.Event()
        self._hilo = threading.Thread(target=self._animar, daemon=True)

    def _linea(self, puntos):
        ancho_disponible = ANCHO_PANTALLA - 4 - PADDING_INT * 2
        texto = f"{self.texto}{'.' * puntos}".ljust(ancho_disponible)
        return f'\r{" " * PADDING_EXT}│ {" " * PADDING_INT}{texto}{" " * PADDING_INT} │'

    def _animar(self):
        puntos = 0
        while True:
            sys.stdout.write(self._linea(puntos))
            sys.stdout.flush()
            if self._detener.wait(self.intervalo):
                break
            puntos = (puntos + 1) % 4

    def __enter__(self):
        self._hilo.start()
        return self

    def __exit__(self, *args):
        self._detener.set()
        self._hilo.join()

        if self.borrar_al_salir:
            sys.stdout.write('\r') # DisplayTerminal borra la línea con \r, el siguiente mensaje ocupa su lugar
            sys.stdout.flush()
        else:
            sys.stdout.write(self._linea(3) + '\n')
            sys.stdout.flush()
            muestra_contenido("") # Línea vacía de separación

class BarraProgreso:
    def __init__(self, total, modo='descarga', tiempo_actualizacion=0.1, duracion=None):
        """
        Barra de progreso que se muestra al descargar, copiar o extraer archivos

        Args:
            total (int): Total de unidades a procesar (bytes si se descarga, archivos si se copia o descomprime)
            modo (str): Modo de operación - 'descarga', 'unzip', 'copia'
            tiempo_actualizacion (float): Intervalo de tiempo en segundos para mostrar los updates en pantalla
            duracion (float): Si se indica, se muestra este tiempo (en segundos) en lugar del tiempo transcurrido
        """
        self.total = total
        self.actual = 0
        self.modo = modo.lower()
        self.tiempo_inicio = time.time()
        self.duracion = duracion
        self.ultima_actualizacion = 0
        self.tiempo_actualizacion = tiempo_actualizacion
        self.item_actual = ""

        # Config para cada modo
        self.config_modo = {
            'descarga': {
                'unidad': 'B',
                'sufijo_velocidad': '/s',
                'formato_func': self._formato_bytes,
            },
            'unzip': {
                'unidad': 'files',
            },
            'copia': {
                'unidad': 'files',
            }
        }

        if self.modo not in self.config_modo:
            raise ValueError(f"{TEXTOS['barra_progreso_modo1']} {modo}. {TEXTOS['barra_progreso_modo2']}")

    @staticmethod
    def _formato_bytes(valor_bytes):
        """ Formatea bytes a otras unidades """
        for unidad in ['B', 'KB', 'MB', 'GB']:
            if valor_bytes < 1024.0:
                return f"{valor_bytes:.1f} {unidad}"
            valor_bytes /= 1024.0
        return f"{valor_bytes:.1f} TB"

    @staticmethod
    def _formato_cantidad(contador):
        """ Formatea contador para que muestre un único número """
        return str(int(contador))

    @staticmethod
    def _formato_tiempo(segundos):
        """ Formatea segundos como '10.2s', o como '1m 2s' si pasa de 60 segundos """
        segundos = round(segundos, 1)
        if segundos < 60:
            return f"{segundos:.1f}s"
        return f"{int(segundos // 60)}m {int(segundos % 60)}s"

    def actualiza(self, incremento, item_actual=""):
        """
        Progreso de la actualización de la barra

        Args:
            incremento (int): Monto a incrementar (bytes si es descarga, 1 para archivos)
            item_actual (str): Item que se está procesado actualmente (filename, etc.)
        """
        self.actual += incremento
        self.item_actual = item_actual
        tiempo_actual = time.time()

        # Actualiza lo que se muestra según el intervalo
        if tiempo_actual - self.ultima_actualizacion > self.tiempo_actualizacion:
            self.muestra_progreso()
            self.ultima_actualizacion = tiempo_actual

    def muestra_progreso(self):
        """ Muestra la barra de progreso """
        porcentaje = int((self.actual / self.total) * 100) if self.total > 0 else 0
        tiempo_transcurrido = self.duracion if self.duracion is not None else time.time() - self.tiempo_inicio
        ancho_disponible = ANCHO_PANTALLA - 4 - PADDING_INT * 2

        # Lo que se muestra después de la barra depende del modo
        if self.modo == 'descarga':
            config = self.config_modo['descarga']
            velocidad = self.actual / tiempo_transcurrido if tiempo_transcurrido > 0 else 0
            formato_actual = config['formato_func'](self.actual)
            formato_total = config['formato_func'](self.total)
            formato_velocidad = config['formato_func'](velocidad) + config['sufijo_velocidad']
            detalle = f"{formato_actual}/{formato_total} [{formato_velocidad}]"
        else: # unzip / copia
            detalle = f"{self.actual}/{self.total} archivos [{self._formato_tiempo(tiempo_transcurrido)}]"

        # Calcula espacios para la barra de progreso
        prefijo = f"{porcentaje:3d}%  "
        sufijo = f"  {detalle}"
        ancho_barra = max(10, ancho_disponible - len(prefijo) - len(sufijo))
        ancho_completado = int((self.actual / self.total) * ancho_barra) if self.total > 0 else 0
        barra = "●" * ancho_completado + "○" * (ancho_barra - ancho_completado)

        texto_progreso = f"{prefijo}{barra}{sufijo}"

        # Acorta si es muy larga
        if len(texto_progreso) > ancho_disponible:
            texto_progreso = texto_progreso[:ancho_disponible-3] + "..."

        # Agrega padding
        padding_relleno = " " * (ancho_disponible - len(texto_progreso))
        linea_interna = f'{" " * PADDING_INT}{texto_progreso}{padding_relleno}{" " * PADDING_INT}'

        # Print con carriage return para sobreescribir la línea
        print(f'\r{" " * PADDING_EXT}│ {linea_interna} │', end='', flush=True)

    def finaliza(self):
        """ Completa el progreso y continua con la línea siguiente """
        self.muestra_progreso()
        print() # Nueva línea luego de finalizar

def limpia_pantalla():
    """
    Limpia la pantalla
    """
    sys.stdout.write('\x1b[2J\x1b[H\n\n')
    sys.stdout.flush()


def borde_superior(texto_izq="", texto_der=""):
    """
    Muestra el borde superior con texto a la izquierda y derecha para armar la caja de contenido

    Formato: ╭─ texto_izq ───── texto_der ─╮

    Args:
        texto_izq (str): Texto que se muestra en la izquierda
        texto_der (str): Texto que se muestra en la derecha
    """
    ancho_total = ANCHO_PANTALLA - 2

    # Limpia el texto de códigos de color para calcular longitud real
    texto_izq_limpio = limpia_codigos_color_para_longitud(texto_izq)
    texto_der_limpio = limpia_codigos_color_para_longitud(texto_der)

    # Calcula la línea respecto a los textos que existen
    if texto_izq_limpio and texto_der_limpio:
        espacios_libres = max(5, ancho_total - len(texto_izq_limpio) - len(texto_der_limpio) - 6)
        borde_medio = CARACTER_BORDE * espacios_libres
        texto_izq_mostrar = preparar_texto_para_mostrar(texto_izq)
        texto_der_mostrar = preparar_texto_para_mostrar(texto_der)
        linea_superior = f"╭{CARACTER_BORDE} {texto_izq_mostrar} {borde_medio} {texto_der_mostrar} {CARACTER_BORDE}╮"
    elif texto_izq_limpio:
        espacios_libres = ancho_total - len(texto_izq_limpio) - 3
        borde_resto = CARACTER_BORDE * espacios_libres
        texto_izq_mostrar = preparar_texto_para_mostrar(texto_izq)
        linea_superior = f"╭{CARACTER_BORDE} {texto_izq_mostrar} {borde_resto}╮"
    elif texto_der_limpio:
        espacios_libres = ancho_total - len(texto_der_limpio) - 3
        borde_resto = CARACTER_BORDE * espacios_libres
        texto_der_mostrar = preparar_texto_para_mostrar(texto_der)
        linea_superior = f"╭{borde_resto} {texto_der_mostrar} {CARACTER_BORDE}╮"
    else:
        linea_superior = "╭" + CARACTER_BORDE * ancho_total + "╮"

    sys.stdout.write(" " * PADDING_EXT + linea_superior + Style.RESET_ALL + '\n')
    sys.stdout.flush()


def borde_inferior():
    """
    Muestra el borde inferior para armar la caja de contenido

    Formato: ╰───────────────────────╯
    """
    sys.stdout.write(" " * PADDING_EXT + "╰" + CARACTER_BORDE * (ANCHO_PANTALLA - 2) + "╯\n")
    sys.stdout.flush()

def extrae_codigos_color_activos(texto):
    """
    Extrae todos los códigos de color que están activos al final del texto

    Args:
        texto (str): Texto al que se le extrae el código de color
    """
    # Busca todos los códigos ANSI en el texto
    codigos = _COLOR_CODE_PATTERN.findall(texto)

    if not codigos:
        return ""

    ultimo_codigo = codigos[-1]

    # Si es un reset, no hay colores activos
    if ultimo_codigo == '\x1b[0m' or 'RESET' in ultimo_codigo:
        return ""

    return ultimo_codigo

def muestra_contenido(texto):
    """
    Muestra el texto dentro de la caja de contenido redondeada y agrega padding por dentro y fuera
    Acumula output y hace un solo write al final

    Args:
        texto (str): El texto del contenido
    """
    lineas = texto.split("\n")
    colores_heredados = ""
    output_lines = [] # Junta todas las líneas
    ancho_disponible = ANCHO_PANTALLA - 4 - PADDING_INT * 2

    for linea in lineas:
        # Si la línea está vacía, muestra una línea vacía y mantiene colores heredados
        if not linea.strip():
            output_lines.append(" " * PADDING_EXT + "│" + " " * (ANCHO_PANTALLA - 2) + "│")
            continue

        # Busca códigos de color en la línea actual
        codigos_en_linea = _COLOR_CODE_PATTERN.findall(linea)

        # Si la línea tiene códigos de color, se usan; si no, usa los colores heredados
        if codigos_en_linea:
            linea_con_colores = linea
            colores_heredados = extrae_codigos_color_activos(linea)
        else:
            linea_con_colores = colores_heredados + linea

        # Extrae solo el texto visible (sin códigos de color)
        linea_visible = limpia_codigos_color_para_longitud(linea_con_colores)

        # Envuelve el texto si es necesario
        if len(linea_visible) > ancho_disponible:
            lineas_envueltas = _ENVOLVEDOR.fill(linea_visible).split("\n")

            for linea_envuelta in lineas_envueltas:
                color_a_usar = "".join(codigos_en_linea) if codigos_en_linea else colores_heredados
                linea_envuelta_traducida = preparar_texto_para_mostrar(linea_envuelta)
                texto_coloreado = f"{color_a_usar}{linea_envuelta_traducida}{Style.RESET_ALL}"
                len_visible_actual = len(linea_envuelta)
                padding_relleno = " " * (ancho_disponible - len_visible_actual)
                linea_interna = f'{" " * PADDING_INT}{texto_coloreado}{padding_relleno}{" " * PADDING_INT}'
                output_lines.append(f'{" " * PADDING_EXT}│ {linea_interna} │{Style.RESET_ALL}')
        else:
            color_a_usar = "".join(codigos_en_linea) if codigos_en_linea else colores_heredados
            linea_visible_traducida = preparar_texto_para_mostrar(linea_visible)
            texto_coloreado = f"{color_a_usar}{linea_visible_traducida}{Style.RESET_ALL}"
            len_visible_actual = len(linea_visible)
            padding_relleno = " " * (ancho_disponible - len_visible_actual)
            linea_interna = f'{" " * PADDING_INT}{texto_coloreado}{padding_relleno}{" " * PADDING_INT}'
            output_lines.append(f'{" " * PADDING_EXT}│ {linea_interna} │{Style.RESET_ALL}')

    # Escribe output
    sys.stdout.write('\n'.join(output_lines) + '\n')
    sys.stdout.flush()

def titulo_subrayado(texto, caracter_subrayado="─", color=""):
    """
    Subraya el texto según su longitud, para usar en los títulos de los menús

    Args:
        texto (str): El texto del título
        caracter_subrayado (str): Caracter para el subrayado (default: ─)
        color (str, opcional): Código de color de Colorama

    Returns:
        str: Texto subrayado para usar en los títulos
    """
    # Quita códigos de color para calcular la longitud real
    texto_limpio = _COLOR_CODE_PATTERN.sub('', texto)

    # Crea la línea de subrayado con la misma longitud
    subrayado = caracter_subrayado * len(texto_limpio)

    # Aplica un color si se especifica
    if color:
        return f"{color}{texto}{Style.RESET_ALL}\n{subrayado}"
    else:
        return f"{texto}\n{subrayado}"

def muestra_input_usuario(mensaje=None):
    """
    Pide input al usuario para los diferentes menús y funciones

    Args:
        mensaje (str): Texto del input

    Returns:
        str: Mensaje que se muestra al usuario
    """
    padding_total = PADDING_EXT + 1
    texto_prompt = mensaje if mensaje is not None else TEXTOS['input_opcion']
    sys.stdout.write("\n" + (" " * padding_total) + texto_prompt + '\n')
    sys.stdout.write(" " * padding_total + "> ")
    sys.stdout.flush()

    return input()
