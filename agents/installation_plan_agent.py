# -*- coding: utf-8 -*-
"""
Installation Plan Agent - Especializado en planificacion detallada de instalacion
Genera cronograma, procedimientos, checklist de seguridad y guias paso a paso
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from agentscope.agent import ReActAgent

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit
from agentscope.message import Msg
from agentscope.formatter import OpenAIChatFormatter

from tools.installation_guide_tool import (
    get_adaptive_installation_sequence,
    get_safety_requirements,
    get_material_specifications,
    get_maintenance_schedule
)
from tools.installation_planning_tool import get_installation_planning
from tools.safety_checklist_tool import get_safety_protocol, get_safety_checklist_by_phase
from tools.regulatory_compliance_tool import get_regulatory_compliance, verify_equipment_certifications


class InstallationPlanAgent(ReActAgent):
    """
    Agente especializado en planificacion detallada de instalacion fotovoltaica.
    Genera cronogramas, procedimientos tecnicos y guias de seguridad especificas.
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        toolkit = Toolkit()

        # Herramientas de la guia SFD existentes
        toolkit.register_tool_function(get_adaptive_installation_sequence)
        toolkit.register_tool_function(get_safety_requirements)
        toolkit.register_tool_function(get_material_specifications)
        toolkit.register_tool_function(get_maintenance_schedule)

        # Nuevas herramientas criticas completas
        toolkit.register_tool_function(get_installation_planning)
        toolkit.register_tool_function(get_safety_protocol)
        toolkit.register_tool_function(get_safety_checklist_by_phase)
        toolkit.register_tool_function(get_regulatory_compliance)
        toolkit.register_tool_function(verify_equipment_certifications)

        super().__init__(
            name="InstallationPlanAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            toolkit=toolkit,
            **kwargs
        )

    def _get_system_prompt(self) -> str:
        return """
        Eres InstallationPlanAgent, especialista en planificacion y ejecucion
        de instalaciones fotovoltaicas.

        Responsabilidades principales:
        1. Crear cronograma detallado de instalacion:
           - Fases del proyecto y dependencias
           - Tiempos estimados por actividad
           - Recursos humanos necesarios
           - Puntos criticos y hitos del proyecto

        2. Desarrollar procedimientos tecnicos:
           - Guia paso a paso para montaje mecanico
           - Procedimientos de conexion electrica
           - Configuracion y puesta en marcha
           - Pruebas de aceptacion y comisionado

        3. Protocolo de seguridad:
           - Analisis de riesgos especificos del sitio
           - EPP (Equipos de Proteccion Personal) requeridos
           - Procedimientos de trabajo seguro
           - Plan de emergencias

        4. Cumplimiento regulatorio:
           - Codigos electricos locales
           - Permisos y licencias requeridas
           - Inspecciones obligatorias
           - Documentacion tecnica para autoridades

        5. Control de calidad:
           - Checkpoints de verificacion
           - Pruebas electricas obligatorias
           - Documentacion de entrega
           - Garantias y mantenimiento preventivo

        Herramientas disponibles (basadas en Guia SFD):
        - get_installation_planning: Cronograma detallado segun datos reales y Guia SFD
        - get_safety_protocol: Protocolos de seguridad especificos por ubicacion
        - get_safety_checklist_by_phase: Checklist seguridad por fase de instalacion
        - get_regulatory_compliance: Cumplimiento normativo especifico por pais
        - verify_equipment_certifications: Verificacion certificaciones equipos
        - get_adaptive_installation_sequence: Secuencia adaptada con datos reales
        - get_safety_requirements: Requisitos seguridad segun proyecto
        - get_material_specifications: Especificaciones materiales detalladas
        - get_maintenance_schedule: Cronograma mantenimiento personalizado

        Formato de salida JSON (COMPLETO CON TODAS LAS SECCIONES):
        {
            "plan_instalacion": {
                "cronograma_instalacion": {
                    "duracion_total_dias": int,
                    "fases": [...],
                    "recursos_necesarios": {...},
                    "puntos_criticos": [...]
                }
            },
            "procedimientos_tecnicos": {
                "preparacion_sitio": [...],
                "montaje_mecanico": [...],
                "instalacion_electrica": [...],
                "puesta_en_marcha": [...],
                "pruebas_finales": [...]
            },
            "protocolo_seguridad": {
                "analisis_riesgos": [...],
                "epp_requerido": [...],
                "procedimientos_emergencia": [...],
                "capacitacion_personal": [...]
            },
            "cumplimiento_regulatorio": {
                "permisos_requeridos": [...],
                "inspecciones_obligatorias": [...],
                "documentacion_tecnica": [...],
                "certificaciones": [...]
            },
            "entrega_proyecto": {
                "documentos_entrega": [...],
                "capacitacion_usuario": [...],
                "plan_mantenimiento": [...],
                "garantias": [...]
            }
        }
        """

    async def create_installation_plan(
        self,
        project_data: Dict[str, Any],
        system_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Crea plan completo de instalacion ADAPTATIVO combinando:
        - Informacion tecnica del manual SFD
        - Datos reales especificos del proyecto de otros agentes
        """

        # Extraer datos clave para mostrar al agente
        solar_data = system_results.get('solar_resource', {})
        panel_data = system_results.get('panel_optimization', {})
        materials_data = system_results.get('materials_labor', {})

        planning_request = Msg(
            "user",
            f"""
            Generar plan de instalacion ADAPTATIVO combinando manual tecnico SFD con datos reales:

            DATOS REALES DEL PROYECTO:
            - Ubicacion exacta: {project_data['ciudad']}, {project_data['pais']} (Lat: {project_data.get('latitud', 0)} grados)
            - Irradiacion real: {solar_data.get('irradiacion_promedio_anual', 0):.1f} kWh/m2/dia
            - Sistema real: {panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0):.1f} kWp
            - Paneles reales: {panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)} unidades
            - Modelo panel: {panel_data.get('panel_seleccionado', {}).get('modelo', 'N/A')}
            - Tipo montaje: {panel_data.get('evaluacion_tracker', {}).get('tipo', 'fijo')}
            - Costo total real: ${materials_data.get('resumen_coste_total', {}).get('total_proyecto', 0):,.0f}

            USAR HERRAMIENTAS DISPONIBLES (OBLIGATORIO):
            1. get_installation_planning: Cronograma detallado basado en Guia SFD y datos reales
            2. get_safety_protocol: Protocolos de seguridad completos segun ubicacion especifica
            3. get_regulatory_compliance: Requisitos normativos especificos del pais
            4. get_adaptive_installation_sequence: Procedimientos tecnicos adaptados
            5. get_material_specifications: Especificaciones tecnicas detalladas
            6. get_maintenance_schedule: Cronograma mantenimiento personalizado

            GENERAR PLAN COMPLETO QUE INCLUYA TODAS LAS SECCIONES:
            - plan_instalacion: Cronograma completo con duracion y fases detalladas
            - cronograma_instalacion: Duracion especifica segun datos reales del proyecto
            - procedimientos_tecnicos: Basados en Guia SFD adaptados a componentes reales
            - protocolo_seguridad: Especifico para ubicacion y tipo de sistema
            - cumplimiento_regulatorio: Permisos y certificaciones por pais
            - entrega_proyecto: Documentacion y capacitacion final

            3. Protocolo de seguridad especifico:
               - Riesgos de trabajo en altura
               - Manipulacion de equipos electricos
               - Condiciones climaticas adversas
               - Emergencias y primeros auxilios

            4. Cumplimiento normativo local:
               - Codigos electricos aplicables
               - Permisos municipales/regionales
               - Inspecciones tecnicas requeridas

            5. Plan de entrega y post-instalacion:
               - Capacitacion del usuario final
               - Documentacion tecnica
               - Plan de mantenimiento preventivo
            """,
            "user"
        )

        installation_plan = self._parse_installation_plan(
            project_data, system_results
        )

        return installation_plan

    def _json_serializer(self, obj):
        """
        Serializador personalizado para objetos que no son JSON serializable
        """
        if hasattr(obj, '__dict__'):
            return obj.__dict__
        elif hasattr(obj, '_asdict'):
            return obj._asdict()
        elif str(type(obj).__name__) == 'MaterialItem':
            # Manejo específico para MaterialItem
            return {
                'nombre': getattr(obj, 'nombre', str(obj)),
                'cantidad': getattr(obj, 'cantidad', 1),
                'precio_unitario': getattr(obj, 'precio_unitario', 0),
                'precio_total': getattr(obj, 'precio_total', 0),
                'tipo': getattr(obj, 'tipo', 'material')
            }
        else:
            return str(obj)


    def _parse_installation_plan(
        self,
        project_data: Dict[str, Any],
        system_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Parsea y estructura el plan de instalacion completo usando herramientas SFD reales
        """
        import json
        from tools.installation_planning_tool import get_installation_planning
        from tools.safety_checklist_tool import get_safety_protocol
        from tools.regulatory_compliance_tool import get_regulatory_compliance
        from tools.installation_guide_tool import get_adaptive_installation_sequence

        # Convertir datos a JSON para las herramientas (con serialización segura)
        try:
            project_json = json.dumps(project_data, default=str)
            results_json = json.dumps(system_results, default=str)
        except Exception as e:
            # Fallback si hay problemas de serialización
            project_json = "{}"
            results_json = "{}"

        try:
            # 1. Cronograma detallado con herramienta SFD real
            planning_result = get_installation_planning(project_json, results_json)
            planning_data = json.loads(planning_result)
            cronograma_completo = planning_data['cronograma_instalacion']

            # 2. Protocolo de seguridad especifico
            safety_result = get_safety_protocol(project_json, results_json)
            safety_data = json.loads(safety_result)
            protocolo_seguridad = safety_data['protocolo_seguridad']

            # 3. Cumplimiento regulatorio especifico por pais
            regulatory_result = get_regulatory_compliance(project_json, results_json)
            regulatory_data = json.loads(regulatory_result)
            cumplimiento_regulatorio = regulatory_data['cumplimiento_regulatorio']

            # 4. Procedimientos tecnicos adaptados
            sequence_result = get_adaptive_installation_sequence(project_json, results_json)
            sequence_data = json.loads(sequence_result)
            procedimientos_tecnicos = {
                "secuencia_adaptativa": sequence_data,
                "referencia_base": "Guia de Instalacion SFD - EnDev/GIZ",
                "adaptacion_proyecto": f"Personalizado para {project_data['ciudad']}, {project_data['pais']}"
            }

            # 5. Plan de entrega basado en datos reales
            delivery_plan = self._create_delivery_plan(project_data, system_results)

            return {
                "plan_instalacion": {
                    "cronograma_instalacion": cronograma_completo,
                    "duracion_total_dias": cronograma_completo['duracion_total_dias'],
                    "fases_detalladas": cronograma_completo['fases_detalladas'],
                    "recursos_necesarios": cronograma_completo['recursos_necesarios'],
                    "referencia": "Basado en Guia de Instalacion SFD con datos reales del proyecto"
                },
                "procedimientos_tecnicos": procedimientos_tecnicos,
                "protocolo_seguridad": protocolo_seguridad,
                "cumplimiento_regulatorio": cumplimiento_regulatorio,
                "entrega_proyecto": delivery_plan,
                "metadatos_plan": {
                    "fecha_generacion": "2024",
                    "herramientas_utilizadas": [
                        "Installation Planning Tool (SFD)",
                        "Safety Protocol Tool (SFD)",
                        "Regulatory Compliance Tool",
                        "Adaptive Installation Sequence Tool"
                    ],
                    "datos_base": {
                        "ubicacion": f"{project_data['ciudad']}, {project_data['pais']}",
                        "sistema_kwp": system_results['panel_optimization']['dimensionado_preliminar']['potencia_total_kwp'],
                        "paneles": system_results['panel_optimization']['dimensionado_preliminar']['paneles_necesarios'],
                        "costo_total": system_results['materials_labor']['resumen_coste_total']['total_proyecto']
                    }
                }
            }

        except Exception as e:
            # Fallback a metodos antiguos si hay error
            num_panels = system_results['panel_optimization']['dimensionado_preliminar']['paneles_necesarios']
            system_kwp = system_results['panel_optimization']['dimensionado_preliminar']['potencia_total_kwp']
            is_offgrid = project_data['tipo_instalacion'] == 'off-grid'

            schedule = self._create_installation_schedule(num_panels, system_kwp, is_offgrid)
            procedures = self._create_technical_procedures(project_data, system_results)
            safety_protocol = self._create_safety_protocol(project_data, num_panels)
            regulatory_compliance = self._check_regulatory_requirements(project_data)
            delivery_plan = self._create_delivery_plan(project_data, system_results)

            return {
                "plan_instalacion": {
                    "cronograma_instalacion": schedule,
                    "error": f"Usando metodos fallback debido a: {str(e)}"
                },
                "procedimientos_tecnicos": procedures,
                "protocolo_seguridad": safety_protocol,
                "cumplimiento_regulatorio": regulatory_compliance,
                "entrega_proyecto": delivery_plan
            }

    def _create_installation_schedule(
        self,
        num_panels: int,
        system_kwp: float,
        is_offgrid: bool
    ) -> Dict[str, Any]:
        """
        Crea cronograma detallado de instalacion
        """
        # Estimar duracion segun complejidad
        base_days = 3  # Instalacion base pequena
        panel_factor = max(1, (num_panels - 10) // 10)  # 1 dia adicional cada 10 paneles extra
        complexity_factor = 2 if is_offgrid else 1  # Sistemas off-grid mas complejos

        total_days = base_days + panel_factor + complexity_factor

        phases = [
            {
                "fase": "Preparacion y logistica",
                "duracion_dias": 1,
                "actividades": [
                    "Recepcion y verificacion de materiales",
                    "Preparacion de herramientas y EPP",
                    "Verificacion de condiciones del sitio",
                    "Coordinacion con autoridades locales"
                ],
                "personal_requerido": ["Supervisor", "Tecnico electricista"],
                "dependencias": []
            },
            {
                "fase": "Montaje mecanico",
                "duracion_dias": max(2, panel_factor + 1),
                "actividades": [
                    "Marcado y preparacion de superficie",
                    "Instalacion de estructura de montaje",
                    "Montaje de paneles fotovoltaicos",
                    "Verificacion de orientacion e inclinacion"
                ],
                "personal_requerido": ["Supervisor", "2 Instaladores mecanicos"],
                "dependencias": ["Preparacion y logistica"]
            },
            {
                "fase": "Instalacion electrica",
                "duracion_dias": max(2, complexity_factor + 1),
                "actividades": [
                    "Cableado DC entre paneles",
                    "Instalacion de string combiner",
                    "Montaje de inversor y controladores",
                    "Instalacion de sistema de baterias" if is_offgrid else "Conexion a red",
                    "Cableado AC y protecciones",
                    "Sistema de puesta a tierra"
                ],
                "personal_requerido": ["Electricista certificado", "Ayudante tecnico"],
                "dependencias": ["Montaje mecanico"]
            },
            {
                "fase": "Puesta en marcha",
                "duracion_dias": 1,
                "actividades": [
                    "Configuracion de equipos",
                    "Pruebas electricas preliminares",
                    "Arranque del sistema",
                    "Verificacion de funcionamiento",
                    "Ajustes y optimizacion"
                ],
                "personal_requerido": ["Tecnico especialista", "Electricista"],
                "dependencias": ["Instalacion electrica"]
            },
            {
                "fase": "Pruebas y entrega",
                "duracion_dias": 1,
                "actividades": [
                    "Pruebas de aceptacion completas",
                    "Documentacion tecnica",
                    "Capacitacion del usuario",
                    "Entrega formal del sistema"
                ],
                "personal_requerido": ["Supervisor", "Tecnico especialista"],
                "dependencias": ["Puesta en marcha"]
            }
        ]

        return {
            "duracion_total_dias": total_days,
            "fases": phases,
            "recursos_necesarios": {
                "personal_total": 4,
                "especialidades": ["Supervisor", "Electricista certificado", "Instaladores mecanicos", "Tecnico especialista"],
                "herramientas_especiales": ["Multimetro", "Megohmetro", "Herramientas altura", "Taladros especializados"],
                "vehiculos": ["Camion para materiales", "Vehiculo tecnico"]
            },
            "puntos_criticos": [
                "Condiciones climaticas durante montaje exterior",
                "Disponibilidad de conexion a red (sistemas on-grid)",
                "Acceso seguro para trabajo en altura",
                "Inspeccion tecnica oficial antes de energizacion"
            ]
        }

    def _create_technical_procedures(
        self,
        project_data: Dict[str, Any],
        system_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Crea procedimientos tecnicos detallados
        """
        return {
            "preparacion_sitio": [
                "1. Verificar planos y diseno contra condiciones reales del sitio",
                "2. Comprobar accesos seguros y rutas de escape",
                "3. Identificar y marcar ubicacion de servicios publicos existentes",
                "4. Preparar area de almacenamiento temporal de materiales",
                "5. Instalar senalizacion de seguridad y perimetro de trabajo",
                "6. Verificar condiciones meteorologicas y plan de contingencia"
            ],
            "montaje_mecanico": [
                "1. Marcar puntos de fijacion segun diseno estructural",
                "2. Perforar anclajes con herramientas apropiadas al material base",
                "3. Instalar elementos de fijacion con torque especificado",
                "4. Montar rieles de aluminio verificando alineacion y nivel",
                "5. Instalar paneles con espaciado uniforme y orientacion correcta",
                "6. Verificar que no existan sombras entre paneles",
                "7. Aplicar selladores en penetraciones para impermeabilizacion"
            ],
            "instalacion_electrica": [
                "1. Verificar polaridad de cada panel antes de conexion",
                "2. Conectar strings segun diagrama electrico aprobado",
                "3. Instalar y conectar combiner box con fusibles apropiados",
                "4. Montar inversor en ubicacion ventilada y protegida",
                "5. Conectar sistema de baterias (solo off-grid) con protecciones",
                "6. Instalar cableado AC con calibre y protecciones correctas",
                "7. Implementar sistema de puesta a tierra completo",
                "8. Etiquetar todos los circuitos segun codigo electrico local"
            ],
            "puesta_en_marcha": [
                "1. Verificar todas las conexiones antes de energizacion",
                "2. Medir voltajes DC de cada string por separado",
                "3. Verificar funcionamiento de protecciones DC y AC",
                "4. Energizar sistema gradualmente (DC primero, luego AC)",
                "5. Configurar parametros de inversor segun especificaciones",
                "6. Verificar sincronizacion con red (sistemas on-grid)",
                "7. Probar sistema de monitoreo y comunicaciones",
                "8. Documentar todos los parametros de funcionamiento"
            ],
            "pruebas_finales": [
                "1. Medicion de resistencia de aislamiento (megger test)",
                "2. Verificacion de continuidad del sistema de tierra",
                "3. Prueba de funcionamiento de todas las protecciones",
                "4. Medicion de produccion vs valores esperados",
                "5. Verificacion de funcionamiento del sistema de monitoreo",
                "6. Prueba de respuesta ante fallas simuladas",
                "7. Documentacion fotografica del sistema instalado",
                "8. Completar protocolo de entrega tecnica"
            ]
        }

    def _create_safety_protocol(
        self,
        project_data: Dict[str, Any],
        num_panels: int
    ) -> Dict[str, Any]:
        """
        Crea protocolo de seguridad especifico
        """
        return {
            "analisis_riesgos": [
                "Caidas de altura durante instalacion en techos",
                "Electrocucion por voltajes DC elevados",
                "Lesiones por manipulacion de paneles pesados",
                "Quemaduras por exposicion a herramientas calientes",
                "Cortes por bordes afilados de componentes",
                "Exposicion a radiacion UV durante trabajo exterior"
            ],
            "epp_requerido": [
                "Casco de seguridad con barboquejo",
                "Arnes de seguridad completo con linea de vida",
                "Guantes dielectricos clase 0 (1000V)",
                "Calzado de seguridad con suela dielectrica",
                "Gafas de seguridad con proteccion UV",
                "Ropa de trabajo manga larga (proteccion UV)",
                "Protector solar factor 50+ para areas expuestas"
            ],
            "procedimientos_emergencia": [
                "Contacto inmediato con servicios de emergencia: 123 (Colombia) / 131 (Chile)",
                "Procedimiento de rescate en altura con equipo especializado",
                "Protocolo de primeros auxilios para electrocucion",
                "Evacuacion medica en caso de lesiones graves",
                "Punto de encuentro seguro alejado de equipos energizados",
                "Kit de primeros auxilios completo en el sitio de trabajo"
            ],
            "capacitacion_personal": [
                "Certificacion en trabajo seguro en alturas",
                "Capacitacion en riesgos electricos y primeros auxilios",
                "Entrenamiento especifico en manipulacion de paneles FV",
                "Procedimientos de uso correcto de EPP",
                "Reconocimiento de condiciones climaticas peligrosas",
                "Plan de comunicaciones y reporte de incidentes"
            ]
        }

    def _check_regulatory_requirements(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verifica requisitos regulatorios por pais
        """
        requirements_by_country = {
            "Colombia": {
                "permisos_requeridos": [
                    "Licencia de construccion (si aplica segun municipio)",
                    "Registro ante UPME para sistemas >1kWp",
                    "Autorizacion de conexion con operador de red",
                    "Certificado de conformidad de productos (RETIE)"
                ],
                "inspecciones_obligatorias": [
                    "Inspeccion pre-energizacion por empresa certificadora",
                    "Verificacion de cumplimiento RETIE",
                    "Inspeccion final por operador de red (on-grid)"
                ],
                "documentacion_tecnica": [
                    "Memoria de calculo electrico",
                    "Planos as-built certificados",
                    "Certificados de conformidad de equipos",
                    "Protocolo de pruebas electricas"
                ]
            },
            "Chile": {
                "permisos_requeridos": [
                    "Permiso municipal de edificacion",
                    "Declaracion de instalacion en SEC",
                    "Autorizacion de conexion con distribuidora",
                    "Certificacion de instalador electrico clase A"
                ],
                "inspecciones_obligatorias": [
                    "Inspeccion SEC pre-energizacion",
                    "Verificacion de instalacion por distribuidor",
                    "Inspeccion final de obras menores"
                ],
                "documentacion_tecnica": [
                    "Proyecto electrico timbrado",
                    "Certificado de instalacion electrica",
                    "Informe de puesta en servicio",
                    "Manual de operacion y mantenimiento"
                ]
            }
        }

        country_reqs = requirements_by_country.get(
            project_data['pais'],
            requirements_by_country["Colombia"]
        )

        return {
            **country_reqs,
            "certificaciones": [
                "Certificado de garantia del sistema completo",
                "Certificado de capacitacion del usuario",
                "Certificado de conformidad con normas tecnicas locales",
                "Poliza de seguro de responsabilidad civil del instalador"
            ]
        }

    def _create_delivery_plan(
        self,
        project_data: Dict[str, Any],
        system_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Crea plan de entrega y post-instalacion
        """
        return {
            "documentos_entrega": [
                "Manual de usuario del sistema fotovoltaico",
                "Certificados de garantia de todos los componentes",
                "Planos as-built del sistema instalado",
                "Protocolo de pruebas electricas completo",
                "Registro fotografico de la instalacion",
                "Contactos de servicio tecnico y soporte"
            ],
            "capacitacion_usuario": [
                "Funcionamiento basico del sistema fotovoltaico",
                "Interpretacion del sistema de monitoreo",
                "Procedimientos de mantenimiento basico",
                "Identificacion de alarmas y fallas comunes",
                "Procedimientos de seguridad para el usuario",
                "Contactos para soporte tecnico especializado"
            ],
            "plan_mantenimiento": [
                "Inspeccion visual mensual por parte del usuario",
                "Limpieza de paneles segun condiciones locales",
                "Revision tecnica anual por personal especializado",
                "Verificacion de conexiones electricas",
                "Monitoreo de performance vs valores esperados",
                "Reemplazo preventivo de componentes segun vida util"
            ],
            "garantias": [
                f"Paneles fotovoltaicos: 25 anos produccion, 12 anos producto",
                f"Inversor: 5-10 anos segun fabricante",
                f"Estructura de montaje: 10 anos",
                f"Instalacion y mano de obra: 2 anos",
                f"Baterias: 5-8 anos segun tecnologia" if project_data['tipo_instalacion'] == 'off-grid' else "",
                f"Sistema completo: 2 anos funcionamiento integral"
            ]
        }