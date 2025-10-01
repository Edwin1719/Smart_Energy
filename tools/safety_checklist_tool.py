# -*- coding: utf-8 -*-
"""
Safety Checklist Tool - Protocolos de seguridad especificos
Basado en los protocolos de la Guia de Instalacion SFD y normativas de seguridad
"""

from typing import Dict, Any, List
import json
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


def get_epp_requirements_sfd() -> List[str]:
    """
    EPP requerido segun Guia SFD pagina 23
    """
    return [
        "Casco de seguridad con barboquejo",
        "Arnes de seguridad completo con linea de vida",
        "Guantes dielectricos clase 0 (1000V)",
        "Calzado de seguridad con suela dielectrica",
        "Gafas de seguridad con proteccion UV",
        "Ropa de trabajo manga larga (proteccion UV)",
        "Protector solar factor 50+ para areas expuestas"
    ]


def analyze_site_specific_risks(
    location: str,
    panel_count: int,
    system_power_kwp: float,
    is_offgrid: bool,
    irradiation: float
) -> List[str]:
    """
    Analisis de riesgos especificos del sitio segun datos reales
    """
    risks = [
        "Caidas de altura durante instalacion en techos/postes",
        "Electrocucion por voltajes DC elevados (hasta 21V segun SFD)",
        f"Lesiones por manipulacion de {panel_count} paneles pesados",
        "Quemaduras por exposicion prolongada al sol",
        "Cortes por bordes afilados de componentes metalicos"
    ]

    # Riesgos especificos por ubicacion
    if "montana" in location.lower() or "sierra" in location.lower():
        risks.extend([
            "Condiciones climaticas extremas en altura",
            "Vientos fuertes en zonas elevadas",
            "Acceso limitado para evacuacion medica"
        ])

    if "costa" in location.lower():
        risks.extend([
            "Corrosion acelerada por salinidad del ambiente",
            "Humedad alta que afecta equipos electricos"
        ])

    # Riesgos por alta irradiacion
    if irradiation > 6.0:
        risks.extend([
            f"Radiacion UV extrema (irradiacion {irradiation:.1f} kWh/m2/dia)",
            "Calentamiento excesivo de superficies metalicas"
        ])

    # Riesgos por complejidad del sistema
    if system_power_kwp > 2.0:
        risks.append(f"Manejo de sistema de alta potencia ({system_power_kwp:.1f} kWp)")

    if is_offgrid:
        risks.append("Manipulacion de baterias de ciclo profundo")

    return risks


def get_emergency_procedures_by_country(location: str) -> Dict[str, Any]:
    """
    Procedimientos de emergencia segun pais (basado en Guia SFD)
    """
    procedures = {
        "Colombia": {
            "numero_emergencias": "123",
            "procedimientos": [
                "Contacto inmediato: 123 (Colombia)",
                "Protocolo primeros auxilios para electrocucion",
                "Procedimiento rescate en altura con equipo especializado",
                "Punto encuentro seguro alejado de equipos energizados",
                "Kit primeros auxilios obligatorio en sitio trabajo"
            ],
            "recursos_medicos": [
                "Botiquin completo con materiales para quemaduras",
                "Equipo de reanimacion basico",
                "Contacto hospital mas cercano",
                "Plan de evacuacion medica"
            ]
        },
        "Peru": {
            "numero_emergencias": "105",
            "procedimientos": [
                "Contacto emergencias: 105 (Peru)",
                "Protocolo primeros auxilios electrocucion",
                "Procedimiento rescate altura especializado",
                "Evacuacion medica segun disponibilidad local",
                "Kit primeros auxilios completo en sitio"
            ],
            "recursos_medicos": [
                "Botiquin especializado para trabajo electrico",
                "Equipo basico reanimacion",
                "Contacto centro salud local",
                "Plan evacuacion a hospital"
            ]
        }
    }

    # Default para otros paises
    default_procedures = {
        "numero_emergencias": "Servicios emergencia locales",
        "procedimientos": [
            "Contactar servicios emergencia locales",
            "Protocolo primeros auxilios basico",
            "Evacuacion medica segun disponibilidad",
            "Kit primeros auxilios estandar"
        ],
        "recursos_medicos": [
            "Botiquin basico",
            "Contacto servicios medicos locales"
        ]
    }

    if "Colombia" in location:
        return procedures["Colombia"]
    elif "Peru" in location:
        return procedures["Peru"]
    else:
        return default_procedures


def create_pre_work_safety_checklist() -> List[str]:
    """
    Checklist pre-trabajo segun protocolos SFD
    """
    return [
        "Condiciones climaticas favorables (sin lluvia/viento fuerte)",
        "Verificacion funcionamiento multimetro (escala 20VDC)",
        "Disponibilidad completa de EPP para todo el equipo",
        "Kit primeros auxilios completo y accesible",
        "Comunicacion establecida con supervisor/respaldo",
        "Verificacion estado herramientas de seguridad",
        "Inspeccion visual del sitio de trabajo",
        "Plan de evacuacion definido y comunicado",
        "Verificacion voltajes seguros antes de trabajar",
        "Identificacion y senalizacion area de trabajo"
    ]


def create_work_safety_procedures() -> Dict[str, List[str]]:
    """
    Procedimientos especificos de trabajo seguro segun fases SFD
    """
    return {
        "montaje_mecanico": [
            "Usar arnes en todo momento para trabajo en altura",
            "Verificar estabilidad estructura antes de subir",
            "Mantener tres puntos de contacto al trabajar en altura",
            "No trabajar con vientos superiores a 30 km/h",
            "Revisar herramientas antes de cada uso",
            "Trabajar en parejas, nunca solo"
        ],
        "instalacion_electrica": [
            "Verificar ausencia de voltaje antes de conectar",
            "Usar guantes dielectricos para todas las conexiones",
            "Conectar primero NEGATIVO (-), luego POSITIVO (+)",
            "Verificar polaridad con multimetro antes de energizar",
            "Mantener area de trabajo seca y limpia",
            "No trabajar durante tormentas electricas"
        ],
        "puesta_en_marcha": [
            "Verificar todas las conexiones antes de energizar",
            "Medir voltajes gradualmente (DC primero, luego AC)",
            "Usar multimetro en escala correcta (20VDC)",
            "Mantener distancia de seguridad al energizar",
            "Tener plan de desconexion rapida preparado",
            "Documentar todos los valores medidos"
        ]
    }


def create_training_requirements() -> List[str]:
    """
    Requisitos de capacitacion del personal segun SFD
    """
    return [
        "Certificacion en trabajo seguro en alturas",
        "Capacitacion en riesgos electricos y primeros auxilios",
        "Entrenamiento especifico en sistemas fotovoltaicos",
        "Procedimientos de uso correcto de EPP",
        "Reconocimiento de condiciones climaticas peligrosas",
        "Plan de comunicaciones y reporte de incidentes",
        "Manejo de herramientas especializadas (multimetro)",
        "Procedimientos de emergencia especificos del sitio"
    ]


# Funcion principal para registro en toolkit
def get_safety_protocol(project_data: str, system_results: str) -> ToolResponse:
    """
    Genera protocolo de seguridad completo basado en Guia SFD
    y condiciones especificas del proyecto
    """
    try:
        project_input = json.loads(project_data)
        results_data = json.loads(system_results)

        # Extraer datos especificos
        solar_data = results_data.get('solar_resource', {})
        panel_data = results_data.get('panel_optimization', {})

        location = f"{project_input.get('ciudad', '')}, {project_input.get('pais', '')}"
        panel_count = panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)
        system_power = panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)
        irradiation = solar_data.get('irradiacion_promedio_anual', 0)
        is_offgrid = project_input.get('tipo_instalacion') == 'off-grid'

        # Generar protocolo completo
        safety_protocol = {
            "protocolo_seguridad": {
                "referencia_base": "Guia de Instalacion SFD - EnDev/GIZ",
                "ubicacion_especifica": location,
                "caracteristicas_proyecto": {
                    "paneles": panel_count,
                    "potencia_kwp": system_power,
                    "irradiacion": irradiation,
                    "tipo_sistema": "off-grid" if is_offgrid else "on-grid"
                },
                "epp_obligatorio": get_epp_requirements_sfd(),
                "analisis_riesgos": {
                    "riesgos_identificados": analyze_site_specific_risks(
                        location, panel_count, system_power, is_offgrid, irradiation
                    ),
                    "nivel_riesgo": "ALTO" if irradiation > 6.0 or panel_count > 20 else "MEDIO"
                },
                "procedimientos_emergencia": get_emergency_procedures_by_country(location),
                "checklist_pre_trabajo": create_pre_work_safety_checklist(),
                "procedimientos_trabajo_seguro": create_work_safety_procedures(),
                "capacitacion_requerida": create_training_requirements(),
                "verificaciones_continuas": [
                    "Inspeccion EPP cada 2 horas",
                    "Verificacion condiciones climaticas cada hora",
                    "Control de fatiga del personal",
                    "Revision herramientas antes de cada uso",
                    "Comunicacion con supervisor cada fase"
                ],
                "plan_comunicaciones": {
                    "frecuencia_radio": "Canal especifico del proyecto",
                    "contactos_emergencia": "Segun ubicacion del proyecto",
                    "puntos_verificacion": "Inicio y fin de cada fase",
                    "escalation": "Supervisor -> Coordinador -> Emergencias"
                }
            }
        }

        result_json = json.dumps(safety_protocol, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=safety_protocol
        )

    except Exception as e:
        error_response = {"error": f"Error en generacion de protocolo de seguridad: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )


def get_safety_checklist_by_phase(phase: str) -> ToolResponse:
    """
    Checklist de seguridad especifico por fase de instalacion
    """
    try:
        checklists = {
            "preparacion": [
                " EPP completo verificado",
                " Herramientas en buen estado",
                " Condiciones climaticas favorables",
                " Kit primeros auxilios disponible",
                " Comunicaciones establecidas"
            ],
            "montaje_mecanico": [
                " Arnes de seguridad puesto",
                " Linea de vida conectada",
                " Estructura estable verificada",
                " Area de trabajo senalizada",
                " Trabajo en parejas"
            ],
            "instalacion_electrica": [
                " Guantes dielectricos puestos",
                " Ausencia de voltaje verificada",
                " Multimetro funcionando",
                " Area de trabajo seca",
                " Polaridad verificada"
            ],
            "puesta_en_marcha": [
                " Todas las conexiones revisadas",
                " Plan de desconexion preparado",
                " Distancia de seguridad mantenida",
                " Valores dentro de rangos esperados",
                " Personal no esencial alejado"
            ]
        }

        result = {
            "checklist_fase": phase,
            "verificaciones": checklists.get(phase, []),
            "referencia": "Basado en Guia SFD protocolos de seguridad"
        }

        result_json = json.dumps(result, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=result
        )

    except Exception as e:
        error_response = {"error": f"Error en checklist de seguridad: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )