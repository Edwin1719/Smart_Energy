# -*- coding: utf-8 -*-
"""
Regulatory Compliance Tool - Cumplimiento normativo especifico por pais
Basado en requisitos regulatorios de la Guia SFD y normativas locales
"""

from typing import Dict, Any, List
import json
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


def get_colombia_requirements() -> Dict[str, Any]:
    """
    Requisitos regulatorios especificos para Colombia
    Basado en normativa RETIE y procedimientos SFD
    """
    return {
        "codigo_electrico": "RETIE (Reglamento Tecnico de Instalaciones Electricas)",
        "autoridad_competente": "UPME (Unidad de Planeacion Minero Energetica)",
        "permisos_requeridos": [
            {
                "permiso": "Licencia de construccion",
                "aplica_cuando": "Sistemas >1kWp segun municipio",
                "entidad": "Municipio local",
                "tiempo_tramite": "15-30 dias habiles"
            },
            {
                "permiso": "Registro ante UPME",
                "aplica_cuando": "Sistemas >1kWp",
                "entidad": "UPME",
                "tiempo_tramite": "10-15 dias habiles"
            },
            {
                "permiso": "Autorizacion conexion red",
                "aplica_cuando": "Sistemas on-grid",
                "entidad": "Operador de red local",
                "tiempo_tramite": "20-45 dias habiles"
            },
            {
                "permiso": "Certificado conformidad RETIE",
                "aplica_cuando": "Todos los sistemas",
                "entidad": "Organismo certificado",
                "tiempo_tramite": "5-10 dias habiles"
            }
        ],
        "inspecciones_obligatorias": [
            {
                "inspeccion": "Pre-energizacion",
                "responsable": "Empresa certificadora RETIE",
                "momento": "Antes de conectar a red",
                "documentos": ["Memoria de calculo", "Planos as-built"]
            },
            {
                "inspeccion": "Cumplimiento RETIE",
                "responsable": "Organismo acreditado ONAC",
                "momento": "Post-instalacion",
                "documentos": ["Certificados conformidad equipos"]
            },
            {
                "inspeccion": "Verificacion operador red",
                "responsable": "Empresa distribuidora",
                "momento": "Para conexion on-grid",
                "documentos": ["Protocolo pruebas electricas"]
            }
        ],
        "documentacion_tecnica": [
            "Memoria de calculo electrico certificada",
            "Planos as-built con sello profesional",
            "Certificados de conformidad de todos los equipos",
            "Protocolo de pruebas electricas completo",
            "Manual de operacion y mantenimiento",
            "Estudio de cortocircuito y coordinacion protecciones"
        ],
        "profesionales_requeridos": [
            "Ingeniero electricista matriculado",
            "Tecnico electricista certificado",
            "Inspector RETIE acreditado"
        ]
    }


def get_peru_requirements() -> Dict[str, Any]:
    """
    Requisitos regulatorios especificos para Peru
    """
    return {
        "codigo_electrico": "CNE (Codigo Nacional de Electricidad)",
        "autoridad_competente": "MINEM (Ministerio de Energia y Minas)",
        "permisos_requeridos": [
            {
                "permiso": "Autorizacion municipal",
                "aplica_cuando": "Instalaciones permanentes",
                "entidad": "Municipio local",
                "tiempo_tramite": "10-20 dias habiles"
            },
            {
                "permiso": "Registro MINEM",
                "aplica_cuando": "Sistemas >500W",
                "entidad": "MINEM",
                "tiempo_tramite": "15-30 dias habiles"
            },
            {
                "permiso": "Autorizacion distribuidora",
                "aplica_cuando": "Conexion a red",
                "entidad": "Empresa distribuidora",
                "tiempo_tramite": "30-60 dias habiles"
            }
        ],
        "inspecciones_obligatorias": [
            {
                "inspeccion": "Verificacion tecnica",
                "responsable": "Ingeniero colegiado",
                "momento": "Post-instalacion",
                "documentos": ["Proyecto electrico", "Memoria descriptiva"]
            },
            {
                "inspeccion": "Conformidad CNE",
                "responsable": "Inspector certificado",
                "momento": "Antes de energizacion",
                "documentos": ["Certificado instalacion electrica"]
            }
        ],
        "documentacion_tecnica": [
            "Proyecto electrico con sello CIP",
            "Memoria descriptiva del sistema",
            "Certificado de conformidad CNE",
            "Manual de operacion especifico",
            "Protocolo de puesta en servicio"
        ],
        "profesionales_requeridos": [
            "Ingeniero electricista CIP",
            "Tecnico electricista certificado"
        ]
    }


def get_chile_requirements() -> Dict[str, Any]:
    """
    Requisitos regulatorios especificos para Chile
    """
    return {
        "codigo_electrico": "NCh Elec 4/2003",
        "autoridad_competente": "SEC (Superintendencia de Electricidad y Combustibles)",
        "permisos_requeridos": [
            {
                "permiso": "Permiso municipal edificacion",
                "aplica_cuando": "Modificaciones estructurales",
                "entidad": "Municipio",
                "tiempo_tramite": "15-30 dias habiles"
            },
            {
                "permiso": "Declaracion instalacion SEC",
                "aplica_cuando": "Todos los sistemas",
                "entidad": "SEC",
                "tiempo_tramite": "10-15 dias habiles"
            },
            {
                "permiso": "Autorizacion distribuidora",
                "aplica_cuando": "Inyeccion a red",
                "entidad": "Empresa distribuidora",
                "tiempo_tramite": "45-90 dias habiles"
            }
        ],
        "inspecciones_obligatorias": [
            {
                "inspeccion": "SEC pre-energizacion",
                "responsable": "Inspector SEC",
                "momento": "Antes de conexion",
                "documentos": ["Proyecto electrico timbrado"]
            },
            {
                "inspeccion": "Verificacion distribuidora",
                "responsable": "Tecnico distribuidora",
                "momento": "Para inyeccion",
                "documentos": ["Certificado instalacion"]
            }
        ],
        "documentacion_tecnica": [
            "Proyecto electrico timbrado",
            "Certificado instalacion electrica",
            "Informe puesta en servicio",
            "Manual operacion y mantenimiento"
        ],
        "profesionales_requeridos": [
            "Instalador electrico clase A",
            "Ingeniero electricista"
        ]
    }


def get_general_certifications() -> List[str]:
    """
    Certificaciones generales requeridas independiente del pais
    """
    return [
        "Certificado de garantia del sistema completo",
        "Certificado de capacitacion del usuario final",
        "Certificado de conformidad con normas tecnicas locales",
        "Poliza de seguro responsabilidad civil del instalador",
        "Certificado de puesta a tierra (sistemas >100Wp)",
        "Protocolo de pruebas de aceptacion",
        "Manual de operacion en idioma local",
        "Plan de mantenimiento preventivo certificado"
    ]


def assess_compliance_timeline(
    country: str,
    system_power_kwp: float,
    is_offgrid: bool
) -> Dict[str, Any]:
    """
    Evalua cronograma de cumplimiento regulatorio
    """
    base_timeline = {
        "Colombia": {
            "tramites_previos": 45,  # dias
            "inspecciones": 15,
            "certificaciones": 10
        },
        "Peru": {
            "tramites_previos": 60,
            "inspecciones": 20,
            "certificaciones": 10
        },
        "Chile": {
            "tramites_previos": 90,
            "inspecciones": 15,
            "certificaciones": 15
        }
    }

    # Timeline por defecto
    default_timeline = {
        "tramites_previos": 30,
        "inspecciones": 10,
        "certificaciones": 10
    }

    timeline = base_timeline.get(country, default_timeline)

    # Ajustes por caracteristicas del sistema
    if system_power_kwp > 5.0:
        timeline["tramites_previos"] += 15
        timeline["inspecciones"] += 5

    if not is_offgrid:  # Sistemas on-grid requieren mas tiempo
        timeline["tramites_previos"] += 30
        timeline["inspecciones"] += 10

    total_days = sum(timeline.values())

    return {
        "cronograma_regulatorio": timeline,
        "tiempo_total_dias": total_days,
        "recomendacion": f"Iniciar tramites {total_days + 15} dias antes de instalacion"
    }


def create_compliance_checklist(
    country: str,
    system_power_kwp: float,
    is_offgrid: bool
) -> List[Dict[str, Any]]:
    """
    Crea checklist especifico de cumplimiento regulatorio
    """
    checklist = []

    # Requisitos previos a instalacion
    checklist.append({
        "categoria": "Pre-instalacion",
        "items": [
            " Permisos municipales obtenidos",
            " Registro ante autoridad competente",
            " Profesionales certificados contratados",
            " Equipos con certificacion local",
            " Proyecto electrico aprobado"
        ]
    })

    # Durante instalacion
    checklist.append({
        "categoria": "Durante instalacion",
        "items": [
            " Supervision profesional permanente",
            " Cumplimiento codigos electricos",
            " Documentacion progreso diario",
            " Verificacion calidad materiales",
            " Protocolos seguridad implementados"
        ]
    })

    # Post-instalacion
    checklist.append({
        "categoria": "Post-instalacion",
        "items": [
            " Inspecciones obligatorias completadas",
            " Protocolo pruebas ejecutado",
            " Certificaciones obtenidas",
            " Documentacion tecnica entregada",
            " Usuario capacitado y certificado"
        ]
    })

    return checklist


# Funcion principal para registro en toolkit
def get_regulatory_compliance(project_data: str, system_results: str) -> ToolResponse:
    """
    Genera analisis completo de cumplimiento regulatorio
    """
    try:
        project_input = json.loads(project_data)
        results_data = json.loads(system_results)

        # Extraer datos especificos
        panel_data = results_data.get('panel_optimization', {})
        country = project_input.get('pais', '')
        system_power = panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)
        is_offgrid = project_input.get('tipo_instalacion') == 'off-grid'

        # Seleccionar requisitos por pais
        if "Colombia" in country:
            requirements = get_colombia_requirements()
        elif "Peru" in country:
            requirements = get_peru_requirements()
        elif "Chile" in country:
            requirements = get_chile_requirements()
        else:
            requirements = {
                "codigo_electrico": "Codigos electricos locales",
                "autoridad_competente": "Autoridad electrica local",
                "permisos_requeridos": ["Consultar normativa local"],
                "inspecciones_obligatorias": ["Segun regulacion local"],
                "documentacion_tecnica": ["Documentacion tecnica estandar"]
            }

        # Evaluacion cronograma
        timeline = assess_compliance_timeline(country, system_power, is_offgrid)

        # Checklist cumplimiento
        checklist = create_compliance_checklist(country, system_power, is_offgrid)

        result = {
            "cumplimiento_regulatorio": {
                "pais_aplicacion": country,
                "sistema_caracteristicas": {
                    "potencia_kwp": system_power,
                    "tipo": "off-grid" if is_offgrid else "on-grid"
                },
                "requisitos_especificos": requirements,
                "certificaciones_generales": get_general_certifications(),
                "cronograma_cumplimiento": timeline,
                "checklist_cumplimiento": checklist,
                "recomendaciones": [
                    f"Iniciar tramites regulatorios {timeline['tiempo_total_dias'] + 15} dias antes",
                    "Contratar profesionales certificados localmente",
                    "Verificar codigos electricos vigentes",
                    "Mantener documentacion actualizada durante proyecto",
                    "Coordinar inspecciones con cronograma instalacion"
                ],
                "contactos_importantes": {
                    "autoridad_electrica": requirements.get("autoridad_competente", "Consultar local"),
                    "organismos_certificacion": "Segun pais de instalacion",
                    "profesionales_requeridos": requirements.get("profesionales_requeridos", [])
                }
            }
        }

        result_json = json.dumps(result, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=result
        )

    except Exception as e:
        error_response = {"error": f"Error en analisis de cumplimiento regulatorio: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )


def verify_equipment_certifications(equipment_list: str) -> ToolResponse:
    """
    Verifica certificaciones requeridas para equipos
    """
    try:
        equipment = json.loads(equipment_list)

        certifications_required = {
            "paneles_fotovoltaicos": [
                "IEC 61215 (Modulos cristalinos)",
                "IEC 61730 (Seguridad)",
                "Certificacion local (RETIE/CNE/NCh segun pais)"
            ],
            "inversores": [
                "IEC 62109 (Seguridad)",
                "IEC 61727 (Caracteristicas)",
                "Certificacion anti-islanding"
            ],
            "baterias": [
                "IEC 61427 (Aplicaciones fotovoltaicas)",
                "Certificacion transporte ADR/IMDG",
                "Certificacion local aplicable"
            ],
            "controladores_carga": [
                "IEC 62509 (Controladores PWM)",
                "Certificacion EMC",
                "Marcado CE"
            ]
        }

        result = {
            "verificacion_certificaciones": {
                "equipos_verificar": equipment,
                "certificaciones_requeridas": certifications_required,
                "proceso_verificacion": [
                    "Solicitar certificados originales a proveedores",
                    "Verificar vigencia de certificaciones",
                    "Confirmar aplicabilidad en pais destino",
                    "Mantener copias certificadas para inspecciones"
                ]
            }
        }

        result_json = json.dumps(result, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=result
        )

    except Exception as e:
        error_response = {"error": f"Error en verificacion de certificaciones: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )