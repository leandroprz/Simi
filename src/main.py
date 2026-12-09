#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Main script con menús y pantalla principal

Copyright (C) Leandro Pérez
Este proyecto está bajo la Licencia GPLv2 - ver LICENSE para más detalles
"""

# Imports Simi
import shared_state
from i18n import TEXTOS
from utils_app import set_idioma, inicializar_idioma
from interfaz import limpia_pantalla, titulo_subrayado, borde_superior, borde_inferior, muestra_contenido, muestra_input_usuario
from config import VERSION_ACTUAL_SIMI, CONFIG_PROGRAMAS_ADOBE

# Importaremos Colorama solo cuando se necesite más abajo
def get_fore():
    from colorama import Fore
    return Fore

# Años de Adobe que se muestran en el menú, del más nuevo al más viejo (2027-2018)
ANIOS_ADOBE = range(2027, 2017, -1)

def _linea_menu(numero, texto):
    """ Helper para alinear las opciones del menú con 1 y 2 dígitos """
    etiqueta = f"[{numero}]"
    return f"{etiqueta:>4} {texto}\n"

def pide_opcion(opciones_validas):
    """ Pide una opción al usuario y repite el input (sin limpiar la pantalla) hasta que sea válida """
    seleccion = muestra_input_usuario().strip()
    while seleccion not in opciones_validas:
        seleccion = muestra_input_usuario(f"{TEXTOS['input_error_menu']}").strip()
    return seleccion

def pantalla_splash():
    """ Muestra mensaje sobre uso de las locales en Simi """
    # Detecta idioma antes de mostrar la interfaz
    shared_state.idioma_simi = inicializar_idioma()

    Fore = get_fore()
    titulo_menu = titulo_subrayado(f"{TEXTOS['aviso_importante_1']}")

    while True:
        limpia_pantalla()
        borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")
        muestra_contenido(
            f"\n{TEXTOS['simi_descripcion']}\n\n"
            f"\n{titulo_menu}\n\n"
            f"{Fore.LIGHTCYAN_EX}{TEXTOS['aviso_importante_2']}\n\n{TEXTOS['aviso_importante_3']}\n"
        )
        borde_inferior()
        muestra_input_usuario(f"{TEXTOS['input_continuar']}").strip()
        menu_principal()
        return

def menu_principal():
    """
    Muestra el menú principal de Simi y permite ir a otros menús mediante inputs del usuario
    Guarda info de idiomas para usar posteriormente
    """
    while True:
        titulo_menu = titulo_subrayado(f"{TEXTOS['menu_principal']}")
        limpia_pantalla()
        borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")
        muestra_contenido(
            f"\n{TEXTOS['simi_descripcion']}\n\n"
            f"\n{titulo_menu}\n\n"
            f"[1] {TEXTOS['menu_cambio_espanol']}\n"
            f"[2] {TEXTOS['menu_cambio_ingles']}\n"
            f"[3] {TEXTOS['menu_restaurar_xml']} {TEXTOS['menu_usando_bak']}\n"
            f"[4] {TEXTOS['menu_buscar_version']}\n"
            f"[5] {TEXTOS['menu_cambiar_idioma_simi']}\n"
            f"[6] {TEXTOS['menu_ayuda']}\n"
            f"[7] {TEXTOS['menu_reportar_error']}\n"
            f"[8] {TEXTOS['menu_salir']}\n"
        )
        borde_inferior()

        seleccion = pide_opcion({str(n) for n in range(1, 9)})

        if seleccion == '1':
            shared_state.idioma_menu_ui = 'español' if shared_state.idioma_simi == 'es' else 'Spanish'
            shared_state.locale_xml = 'es_ES'
            menu_secundario(modo='cambiar')
        elif seleccion == '2':
            shared_state.idioma_menu_ui = 'inglés' if shared_state.idioma_simi == 'es' else 'English'
            shared_state.locale_xml = 'en_US'
            menu_secundario(modo='cambiar')
        elif seleccion == '3':
            shared_state.idioma_menu_ui = ""
            menu_secundario(modo='restaurar')
        elif seleccion == '4':
            from utils_app import version_update
            version_update()
        elif seleccion == '5':
            menu_idioma_simi()
        elif seleccion == '6':
            from utils_app import abre_url_ayuda
            abre_url_ayuda()
        elif seleccion == '7':
            from utils_app import abre_url_reportar_error
            abre_url_reportar_error()
        elif seleccion == '8':
            from utils_app import cierra_programa
            cierra_programa()

def menu_idioma_simi():
    """
    Permite cambiar el idioma de la interfaz de Simi
    """
    titulo_menu = titulo_subrayado(f"{TEXTOS['menu_cambiar_idioma_simi']}")

    while True:
        limpia_pantalla()
        borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")
        muestra_contenido(
            f"\n{TEXTOS['simi_descripcion']}\n\n"
            f"\n{titulo_menu}\n\n"
            f"[1] {TEXTOS['idioma_espanol']}\n"
            f"[2] {TEXTOS['idioma_ingles']}\n"
            f"[3] {TEXTOS['menu_principal']}\n"
        )
        borde_inferior()

        seleccion = pide_opcion({'1', '2', '3'})

        if seleccion == '1':
            shared_state.idioma_simi = 'es'
            set_idioma('es')
            _mostrar_idioma_cambiado(TEXTOS['idioma_espanol'])
            return
        elif seleccion == '2':
            shared_state.idioma_simi = 'en'
            set_idioma('en')
            _mostrar_idioma_cambiado(TEXTOS['idioma_ingles'])
            return
        elif seleccion == '3':
            return

def _mostrar_idioma_cambiado(nombre_idioma: str) -> None:
    """ Helper para mostrar confirmación de cambio de idioma """
    Fore = get_fore()
    titulo_menu = titulo_subrayado(f"{TEXTOS['menu_cambiar_idioma_simi']}")
    limpia_pantalla()
    borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")

    muestra_contenido(
        f"\n{TEXTOS['simi_descripcion']}\n\n"
        f"\n{titulo_menu}\n"
        f"\n{Fore.LIGHTGREEN_EX}{TEXTOS['idioma_cambiado']} {nombre_idioma.lower()}.\n"
    )
    borde_inferior()
    muestra_input_usuario(f"{TEXTOS['input_menu_anterior']}").strip()

def menu_secundario(modo='cambiar'):
    """
    Muestra el menú secundario de Simi con las versiones de Adobe y permite ir a otros menús mediante inputs del usuario
    Guarda info de la versión de los programas de Adobe para usar posteriormente

    Args:
        modo: 'cambiar' para cambiar idioma, 'restaurar' para restaurar desde backup
    """
    # Mapeo de números a años y opciones de navegación (van después de los años)
    opciones_anio = {str(n): anio for n, anio in enumerate(ANIOS_ADOBE, 1)}
    opcion_principal = len(opciones_anio) + 1
    opcion_ayuda = opcion_principal + 1
    opcion_reportar = opcion_principal + 2
    opcion_salir = opcion_principal + 3
    opciones_validas = set(opciones_anio) | {str(n) for n in range(opcion_principal, opcion_salir + 1)}

    menu_anios = "".join(_linea_menu(n, f"Adobe {anio}") for n, anio in enumerate(ANIOS_ADOBE, 1))

    while True:
        if modo == 'cambiar':
            titulo_menu = titulo_subrayado(f"{TEXTOS['cambiar_programas']} {shared_state.idioma_menu_ui}")
        else:
            titulo_menu = titulo_subrayado(f"{TEXTOS['menu_restaurar_xml']} {TEXTOS['menu_usando_bak']}")

        limpia_pantalla()
        borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")
        muestra_contenido(
            f"\n{TEXTOS['simi_descripcion']}\n\n"
            f"\n{titulo_menu}\n\n"
            f"{menu_anios}"
            f"{_linea_menu(opcion_principal, TEXTOS['menu_principal'])}"
            f"{_linea_menu(opcion_ayuda, TEXTOS['menu_ayuda'])}"
            f"{_linea_menu(opcion_reportar, TEXTOS['menu_reportar_error'])}"
            f"{_linea_menu(opcion_salir, TEXTOS['menu_salir'])}"
        )
        borde_inferior()

        seleccion = pide_opcion(opciones_validas)

        if seleccion in opciones_anio:
            shared_state.version_adobe = opciones_anio[seleccion]
            menu_terciario(modo)
        elif seleccion == str(opcion_principal):
            menu_principal()
            return
        elif seleccion == str(opcion_ayuda):
            from utils_app import abre_url_ayuda
            abre_url_ayuda()
        elif seleccion == str(opcion_reportar):
            from utils_app import abre_url_reportar_error
            abre_url_reportar_error()
        elif seleccion == str(opcion_salir):
            from utils_app import cierra_programa
            cierra_programa()

def menu_terciario(modo='cambiar'):
    """
    Muestra el menú terciario de Simi con los programas de Adobe y permite ir a otros menús mediante inputs del usuario
    """
    from idiomas_adobe import cambiar_idioma_programa, restaurar_xml_programa
    from utils_app import abre_url_ayuda, abre_url_reportar_error, cierra_programa

    if modo == 'cambiar':
        titulo_menu = titulo_subrayado(f"Adobe {shared_state.version_adobe} - {TEXTOS['cambiar_a']} {shared_state.idioma_menu_ui}")
    else:
        titulo_menu = titulo_subrayado(f"Adobe {shared_state.version_adobe} - {TEXTOS['menu_restaurar_xml']} {TEXTOS['menu_usando_bak']}")

    # Define el orden de los programas en el menú
    ORDEN_PROGRAMAS = [
        'after_effects', 'premiere_pro', 'audition', 'indesign', 'media_encoder',
        'photoshop', 'illustrator', 'incopy', 'character_animator', 'animate'
    ]

    # Reglas de disponibilidad por programa
    REGLAS_DISPONIBILIDAD = {
        'animate': lambda v: v not in (2025, 2026), # Sin 2025/2026
        'character_animator': lambda v: v < 2027 # Sin versión 2027 por ahora
    }

    while True:
        limpia_pantalla()
        borde_superior(f"{TEXTOS['simi_titulo']}", f"v{VERSION_ACTUAL_SIMI}")

        # Construye menú usando info de config.py
        menu_items = [f"\n{TEXTOS['simi_descripcion']}\n\n", f"\n{titulo_menu}\n\n"]

        # Mapeo de números a program keys
        numero_a_key = {}
        num_actual = 1

        for prog_key in ORDEN_PROGRAMAS:
            # Chequea disponibilidad
            if prog_key in REGLAS_DISPONIBILIDAD:
                if not REGLAS_DISPONIBILIDAD[prog_key](shared_state.version_adobe):
                    continue

            # Verifica que existe en config.py
            if prog_key not in CONFIG_PROGRAMAS_ADOBE:
                continue

            nombre = CONFIG_PROGRAMAS_ADOBE[prog_key]['nombre']
            espaciado = ' ' if num_actual < 10 else ''
            menu_items.append(f"{espaciado}[{num_actual}] {nombre}\n")
            numero_a_key[str(num_actual)] = prog_key
            num_actual += 1

        ultima_opcion = num_actual - 1

        # Opciones de navegación
        opcion_menu_principal = ultima_opcion + 1
        opcion_ayuda = ultima_opcion + 2
        opcion_reportar = ultima_opcion + 3
        opcion_salir = ultima_opcion + 4

        menu_items.extend([
            f"{' ' if opcion_menu_principal < 10 else ''}[{opcion_menu_principal}] {TEXTOS['menu_principal']}\n",
            f"{' ' if opcion_ayuda < 10 else ''}[{opcion_ayuda}] {TEXTOS['menu_ayuda']}\n",
            f"{' ' if opcion_reportar < 10 else ''}[{opcion_reportar}] {TEXTOS['menu_reportar_error']}\n",
            f"{' ' if opcion_salir < 10 else ''}[{opcion_salir}] {TEXTOS['menu_salir']}\n"
        ])

        muestra_contenido(''.join(menu_items))
        borde_inferior()

        seleccion = pide_opcion(set(numero_a_key) | {str(n) for n in range(opcion_menu_principal, opcion_salir + 1)})

        # Menús
        if seleccion == str(opcion_menu_principal):
            menu_principal()
            return
        elif seleccion == str(opcion_ayuda):
            abre_url_ayuda()
        elif seleccion == str(opcion_reportar):
            abre_url_reportar_error()
        elif seleccion == str(opcion_salir):
            cierra_programa()
        # Selección de programa de Adobe
        elif seleccion in numero_a_key:
            prog_key = numero_a_key[seleccion]
            if modo == 'cambiar':
                cambiar_idioma_programa(prog_key)
            else:
                restaurar_xml_programa(prog_key)

if __name__ == "__main__":
    try:
        pantalla_splash()
    except KeyboardInterrupt:
        from utils_app import cierra_programa
        cierra_programa()
