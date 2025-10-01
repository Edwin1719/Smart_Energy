# -*- coding: utf-8 -*-
"""
Installation Planning Tool - Cronograma detallado de instalacion
Basado en la Guia de Instalacion SFD para planificacion especifica segun datos reales
"""

from typing import Dict, Any, List
import json
from datetime import datetime, timedelta
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


def calculate_installation_duration(
    panel_count: int,
    system_power_kwp: float,
    is_offgrid: bool,
    autonomy_days: int,
    location: str,
    irradiation: float
) -> Dict[str, Any]:
    """
    Calcula duracion de instalacion segun datos reales del proyecto
    Basado en la metodologia de la Guia SFD (paginas 23-32)
    """

    # Duracion base segun Guia SFD
    base_days = 3  # Instalacion base pequena (pagina 24)

    # Factor por cantidad de paneles (cada 10 paneles adicionales = 1 dia)
    panel_factor = max(1, (panel_count - 10) // 10)

    # Factor de complejidad segun tipo de sistema
    complexity_factor = 2 if is_offgrid else 1
    if autonomy_days > 3:
        complexity_factor += 1

    # Factor climatico segun irradiacion y ubicacion
    climate_factor = 0
    if irradiation < 3.0:  # Baja irradiacion requiere mas ajustes
        climate_factor += 1
    elif irradiation > 6.0:  # Alta irradiacion, condiciones favorables
        climate_factor -= 1

    # Factores geograficos especificos
    if "montana" in location.lower() or "sierra" in location.lower():
        climate_factor += 1

    total_days = max(3, base_days + panel_factor + complexity_factor + climate_factor)

    return {
        "duracion_total_dias": total_days,
        "factores_calculo": {
            "base_days": base_days,
            "panel_factor": panel_factor,
            "complexity_factor": complexity_factor,
            "climate_factor": climate_factor
        },
        "justificacion": f"Calculado segun Guia SFD para {panel_count} paneles, sistema {system_power_kwp:.1f} kWp"
    }


def create_detailed_phases(
    panel_count: int,
    system_power_kwp: float,
    is_offgrid: bool,
    panel_model: str,
    location: str,
    total_cost: float,
    irradiation: float
) -> List[Dict[str, Any]]:
    """
    Crea fases detalladas basadas en procedimientos reales de la Guia SFD
    """

    # Calcular duracion por fase segun datos reales
    panel_factor = max(1, (panel_count - 10) // 10)
    complexity_factor = 2 if is_offgrid else 1

    phases = [
        {
            "fase": "1. Preparacion y logistica",
            "duracion_dias": 1,
            "referencia_guia_sfd": "Paso 1 - Pagina 23",
            "actividades_especificas": [
                f"Recepcion y verificacion de {panel_count} paneles {panel_model}",
                "Preparacion herramientas segun lista Guia SFD: multimetro, destornilladores, alicate",
                "Verificacion EPP obligatorio: casco con barboquejo, arnes completo, guantes dielectricos",
                f"Verificacion condiciones del sitio en {location}",
                f"Coordinacion logistica para sistema {system_power_kwp:.1f} kWp",
                "Marcado ubicacion segun orientacion Norte (Peru/Colombia)"
            ],
            "verificaciones_guia_sfd": [
                "Multimetro funcionando en escala 20VDC (pagina 11)",
                "Bateria entre 12.3V (media) y 12.6V (llena)",
                f"Panel {panel_model} genera voltaje segun especificaciones",
                "Herramientas segun lista pagina 22"
            ],
            "personal_requerido": ["Supervisor", "Tecnico electricista"],
            "dependencias": []
        },
        {
            "fase": "2. Montaje mecanico con datos reales",
            "duracion_dias": max(2, panel_factor + 1),
            "referencia_guia_sfd": "Paginas 24-28",
            "actividades_especificas": [
                f"Instalacion estructura para {panel_count} paneles {panel_model}",
                "Perforacion agujero 0.4m profundidad para poste (Guia SFD pagina 27)",
                "Montaje panel en estructura metalica con torque uniforme",
                "Orientacion hacia Norte segun procedimiento pagina 28",
                f"Inclinacion segun latitud de {location}",
                "Fijacion cables con cintillos a estructura metalica",
                "Verificacion ausencia sombras durante horas pico (10:00-14:00)"
            ],
            "verificaciones_guia_sfd": [
                "Panel orientado hacia Norte (pagina 28)",
                "Sin sombras durante horas pico",
                "Estructura firme y nivelada",
                "Inclinacion paralela al sol del mediodia"
            ],
            "adaptaciones_especificas": {
                "cantidad_paneles": panel_count,
                "modelo_panel": panel_model,
                "ubicacion": location,
                "irradiacion_esperada": irradiation
            },
            "personal_requerido": ["Supervisor", "2 Instaladores mecanicos"],
            "dependencias": ["1. Preparacion y logistica"]
        },
        {
            "fase": "3. Instalacion electrica segun SFD",
            "duracion_dias": max(2, complexity_factor + 1),
            "referencia_guia_sfd": "Paginas 25-26, 32-33",
            "actividades_especificas": [
                "Conexion cables segun Guia SFD: primero NEGATIVO (-), luego POSITIVO (+)",
                "Uso cables estandar 14 AWG: rojo positivo, negro negativo",
                f"Instalacion regulador para sistema {system_power_kwp:.1f} kWp",
                "Conexion bateria a regulador verificando polaridad",
                f"Configuracion para {'off-grid' if is_offgrid else 'on-grid'}: autonomia especifica",
                "Instalacion borneras distribucion con puentes rojo/negro",
                "Cableado interno segun esquema pagina 33"
            ],
            "verificaciones_guia_sfd": [
                "Voltaje bateria: 12V nominal (pagina 39)",
                f"Voltaje panel: cerca al voltaje bateria cuando conectado",
                "LEDs regulador indican funcionamiento correcto",
                "Continuidad en todas las conexiones",
                "Verificacion polaridad segun diagrama pagina 32"
            ],
            "componentes_reales": {
                "paneles": panel_count,
                "potencia_total": system_power_kwp,
                "modelo_panel": panel_model,
                "tipo_sistema": "off-grid" if is_offgrid else "on-grid"
            },
            "personal_requerido": ["Electricista certificado", "Ayudante tecnico"],
            "dependencias": ["2. Montaje mecanico con datos reales"]
        },
        {
            "fase": "4. Puesta en marcha segun protocolos SFD",
            "duracion_dias": 1,
            "referencia_guia_sfd": "Pagina 39-41",
            "actividades_especificas": [
                f"Verificacion indicadores LED regulador segun pagina 40",
                "Medicion voltajes DC con multimetro escala 20VDC",
                f"Prueba funcionamiento con irradiacion {irradiation:.1f} kWh/m2/dia",
                "Verificacion tomacorrientes polarizados 12V",
                "Comprobacion encendido luminarias (focos ahorradores CFL)",
                "Verificacion sistema protecciones y fusibles",
                f"Configuracion autonomia {is_offgrid and 'especifica' or 'red'}"
            ],
            "verificaciones_guia_sfd": [
                "LED carga: indica estado bateria correcto",
                "LED panel: indica generacion solar",
                "LED consumo: responde a cargas conectadas",
                "Voltaje salida regulador: 12V estable",
                "Medicion entre 17-21V panel en circuito abierto (pagina 41)"
            ],
            "parametros_reales": {
                "irradiacion_local": irradiation,
                "ubicacion_exacta": location,
                "sistema_kwp": system_power_kwp
            },
            "personal_requerido": ["Tecnico especialista", "Electricista"],
            "dependencias": ["3. Instalacion electrica segun SFD"]
        },
        {
            "fase": "5. Pruebas finales y entrega segun SFD",
            "duracion_dias": 1,
            "referencia_guia_sfd": "Paginas 42-44",
            "actividades_especificas": [
                "Ejecucion protocolo verificacion completo pagina 39",
                "Capacitacion usuario en lectura indicadores LED",
                f"Entrega manual personalizado para {panel_count} paneles {panel_model}",
                f"Explicacion mantenimiento especifico clima {location}",
                "Cronograma mantenimiento mensual segun pagina 42-44",
                "Documentacion instalacion con fotografias",
                f"Entrega analisis financiero: inversion ${total_cost:,.0f}",
                f"Proyecciones produccion segun irradiacion {irradiation:.1f} kWh/m2/dia"
            ],
            "verificaciones_guia_sfd": [
                "Sistema genera energia durante dia soleado",
                "Bateria mantiene carga durante noche",
                f"Sistema produce segun expectativa: {system_power_kwp:.1f} kWp",
                "Usuario comprende operacion basica",
                "Documentacion tecnica completa segun SFD"
            ],
            "entregables_finales": {
                "documentacion_tecnica": f"Manual especifico sistema {system_power_kwp:.1f} kWp",
                "analisis_financiero": f"Inversion total: ${total_cost:,.0f}",
                "proyecciones_produccion": f"Basado en irradiacion real {irradiation:.1f} kWh/m2/dia",
                "garantias_sfd": f"Garantia especifica para {panel_count} paneles {panel_model}",
                "mantenimiento_local": f"Cronograma adaptado a {location}"
            },
            "personal_requerido": ["Supervisor", "Tecnico especialista"],
            "dependencias": ["4. Puesta en marcha segun protocolos SFD"]
        }
    ]

    return phases


def create_resource_planning(
    total_days: int,
    panel_count: int,
    system_power_kwp: float,
    is_offgrid: bool
) -> Dict[str, Any]:
    """
    Planificacion de recursos segun procedimientos Guia SFD
    """
    return {
        "recursos_necesarios": {
            "personal_total": 4,
            "especialidades_sfd": [
                "Supervisor (responsable proyecto)",
                "Electricista certificado (conexiones electricas)",
                "Instaladores mecanicos (montaje estructura)",
                "Tecnico especialista (puesta en marcha)"
            ],
            "herramientas_guia_sfd": [
                "Multimetro con escalas DC (pagina 11)",
                "Destornilladores plano y estrella",
                "Alicate universal y de punta",
                "Llave mixta para terminales bateria",
                "Martillo para fijaciones",
                "Pinza amperimetrica (diagnostico)"
            ],
            "vehiculos": [
                "Camion para transporte materiales",
                "Vehiculo tecnico para personal"
            ]
        },
        "puntos_criticos_sfd": [
            "Condiciones climaticas durante montaje exterior",
            "Verificacion orientacion Norte segun pagina 28",
            "Acceso seguro para trabajo en altura",
            "Disponibilidad herramientas especializadas",
            "Cumplimiento protocolos seguridad pagina 23"
        ]
    }


# Funcion principal para registro en toolkit
def get_installation_planning(project_data: str, system_results: str) -> ToolResponse:
    """
    Genera cronograma detallado de instalacion basado en Guia SFD
    y datos reales del proyecto
    """
    try:
        project_input = json.loads(project_data)
        results_data = json.loads(system_results)

        # Extraer datos especificos
        solar_data = results_data.get('solar_resource', {})
        panel_data = results_data.get('panel_optimization', {})
        materials_data = results_data.get('materials_labor', {})

        panel_count = panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)
        system_power = panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)
        panel_model = panel_data.get('panel_seleccionado', {}).get('modelo', 'Panel generico')
        irradiation = solar_data.get('irradiacion_promedio_anual', 0)
        location = f"{project_input.get('ciudad', '')}, {project_input.get('pais', '')}"
        total_cost = materials_data.get('resumen_coste_total', {}).get('total_proyecto', 0)
        is_offgrid = project_input.get('tipo_instalacion') == 'off-grid'
        autonomy_days = project_input.get('autonomia_dias', 2)

        # Calcular duracion
        duration_calc = calculate_installation_duration(
            panel_count, system_power, is_offgrid, autonomy_days, location, irradiation
        )

        # Crear fases detalladas
        phases = create_detailed_phases(
            panel_count, system_power, is_offgrid, panel_model,
            location, total_cost, irradiation
        )

        # Planificacion recursos
        resources = create_resource_planning(
            duration_calc["duracion_total_dias"], panel_count, system_power, is_offgrid
        )

        result = {
            "cronograma_instalacion": {
                **duration_calc,
                "fases_detalladas": phases,
                **resources,
                "referencia": "Basado en Guia de Instalacion SFD - EnDev/GIZ",
                "adaptacion": f"Personalizado para {location} - {system_power:.1f} kWp"
            }
        }

        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))],
            metadata=result
        )

    except Exception as e:
        error_response = {"error": f"Error en planificacion de instalacion: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )