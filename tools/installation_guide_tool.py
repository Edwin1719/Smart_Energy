# -*- coding: utf-8 -*-
"""
Installation Guide Tool - Extrae informacion especifica del PDF de instalacion SFD
Integra procedimientos reales de instalacion con datos de otros agentes
"""

from typing import Dict, Any, List
import json
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


class InstallationGuideTool:
    """
    Herramienta que proporciona informacion detallada de instalacion
    basada en el contenido de la Guia de Instalacion SFD
    """

    def __init__(self):
        self.installation_procedures = self._load_installation_procedures()
        self.safety_protocols = self._load_safety_protocols()
        self.material_specifications = self._load_material_specs()
        self.maintenance_schedules = self._load_maintenance_info()
        self.troubleshooting = self._load_troubleshooting_guide()

    def get_installation_sequence(self, project_input: Dict[str, Any], system_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera secuencia detallada de instalacion ADAPTADA combinando:
        - Procedimientos estandar del manual SFD
        - Datos reales especificos del proyecto (otros agentes)
        """
        # DATOS REALES DEL PROYECTO (de otros agentes)
        solar_data = system_results.get('solar_resource', {})
        panel_data = system_results.get('panel_optimization', {})
        materials_data = system_results.get('materials_labor', {})

        # Extraer informacion especifica real
        real_location = f"{project_input.get('ciudad', '')}, {project_input.get('pais', '')}"
        real_irradiation = solar_data.get('irradiacion_promedio_anual', 0)
        real_panel_count = panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)
        real_system_power = panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)
        real_panel_type = panel_data.get('panel_seleccionado', {}).get('modelo', 'generico')
        real_mounting = panel_data.get('evaluacion_tracker', {}).get('tipo', 'fijo')
        real_total_cost = materials_data.get('resumen_coste_total', {}).get('total_proyecto', 0)
        real_complexity = self._assess_project_complexity(project_input, system_results)

        # ADAPTACION INTELIGENTE: Manual + Datos Reales
        # Calcular duracion segun datos reales del proyecto
        base_days = 3  # Del manual: instalacion base
        panel_factor = max(1, (real_panel_count - 10) // 10)  # Datos reales: cantidad paneles
        complexity_factor = self._calculate_complexity_factor(project_input, real_complexity)
        climate_factor = self._calculate_climate_factor(real_location, real_irradiation)
        total_days = base_days + panel_factor + complexity_factor + climate_factor

        # Adaptar orientacion segun ubicacion real
        orientation_data = self._get_optimal_orientation(project_input.get('latitud', 0), real_location)

        sequence = {
            "duracion_total_dias": total_days,
            "fases_detalladas": [
                {
                    "fase": "Preparacion y logistica",
                    "duracion_dias": 1,
                    "procedimientos_especificos": [
                        f"UBICACION ESPECIFICA: {real_location}",
                        f"Verificar orientacion optima: {orientation_data['direccion']} ({orientation_data['angulo']} grados)",
                        f"Inclinacion recomendada: {orientation_data['inclinacion']} grados segun latitud {project_input.get('latitud', 0)} grados",
                        "Preparar herramientas del manual: multimetro, alicate, destornilladores",
                        "Verificar EPP segun manual SFD: casco con barboquejo, arnes completo, guantes dielectricos clase 0",
                        f"MATERIALES REALES: cables para {real_panel_count} paneles, sistema {real_system_power:.1f} kWp",
                        f"Verificar condiciones climaticas locales - irradiacion promedio: {real_irradiation:.1f} kWh/m2/dia",
                        f"TIPO DE SISTEMA REAL: {project_input.get('tipo_instalacion', 'off-grid')} con autonomia {project_input.get('autonomia_dias', 2)} dias"
                    ],
                    "verificaciones": [
                        "Multimetro funcionando correctamente (manual SFD)",
                        "Bateria entre 12.3V (media) y 12.6V (llena) - manual SFD",
                        f"Panel especifico {real_panel_type} genera voltaje segun especificaciones reales",
                        f"Verificar {real_panel_count} paneles recibidos segun lista de materiales real"
                    ],
                    "adaptaciones_especificas": {
                        "clima_local": self._get_climate_considerations(real_location, real_irradiation),
                        "complejidad_proyecto": real_complexity,
                        "tipo_montaje": real_mounting
                    }
                },
                {
                    "fase": "Montaje mecanico adaptado",
                    "duracion_dias": max(2, panel_factor + 1),
                    "procedimientos_especificos": self._adapt_procedures_to_real_system([
                        f"Marcar ubicacion para {real_panel_count} paneles segun diseno real",
                        f"Preparar estructura para sistema {real_system_power:.1f} kWp",
                        "Perforar agujero 0.4m profundidad para poste (instalacion en poste)",
                        "Montar paneles en estructura metalica con torque uniforme",
                        f"Orientar segun datos reales: {orientation_data['direccion']} a {orientation_data['inclinacion']} grados",
                        "Asegurar cables con cintillos a estructura metalica",
                        "Verificar inclinacion paralela al sol del mediodia",
                        "Rellenar agujero afirmando terreno para estabilidad",
                        f"TIPO MONTAJE REAL: {real_mounting} segun analisis previo"
                    ], project_input, system_results),
                    "verificaciones": [
                        f"Panel orientado hacia {orientation_data['direccion']} (ubicacion real {real_location})",
                        "Sin sombras durante horas pico (10:00-14:00)",
                        "Estructura firme y nivelada",
                        f"Distancia entre paneles apropiada para {real_panel_count} unidades",
                        f"Montaje {real_mounting} correctamente implementado"
                    ],
                    "adaptaciones_especificas": {
                        "cantidad_paneles": real_panel_count,
                        "potencia_sistema": real_system_power,
                        "tipo_montaje": real_mounting,
                        "consideraciones_climaticas": self._get_climate_considerations(real_location, real_irradiation)
                    }
                },
                {
                    "fase": "Instalacion electrica con datos reales",
                    "duracion_dias": max(2, complexity_factor + 1),
                    "procedimientos_especificos": self._adapt_procedures_to_real_system([
                        "SISTEMA ESPECIFICO: Conectar configuracion para sistema {:.1f} kWp".format(real_system_power),
                        f"Conectar {real_panel_count} paneles en configuracion optima",
                        "Conectar primero polo NEGATIVO (-), luego POSITIVO (+)",
                        "Usar cables estandar 14 AWG: rojo positivo, negro negativo",
                        f"Instalar regulador dimensionado para {real_system_power:.1f} kWp",
                        "Conectar bateria a regulador verificando polaridad",
                        f"TIPO INSTALACION: {project_input.get('tipo_instalacion', 'off-grid')} con autonomia {project_input.get('autonomia_dias', 2)} dias",
                        "Instalar borneras de distribucion con puentes rojo/negro",
                        "Realizar cableado interno segun esquema de distribucion",
                        f"Considerar panel seleccionado: {real_panel_type}"
                    ], project_input, system_results),
                    "verificaciones": [
                        "Voltaje bateria: 12V nominal",
                        f"Voltaje total sistema: verificar segun {real_panel_count} paneles conectados",
                        "LEDs del regulador indican funcionamiento correcto",
                        "Continuidad en todas las conexiones",
                        f"Sistema genera potencia esperada: {real_system_power:.1f} kWp",
                        f"Verificacion especifica para {real_panel_type}"
                    ],
                    "componentes_reales": {
                        "paneles": real_panel_count,
                        "potencia_total": real_system_power,
                        "modelo_panel": real_panel_type,
                        "costo_total": real_total_cost,
                        "ubicacion": real_location
                    }
                },
                {
                    "fase": "Puesta en marcha especifica",
                    "duracion_dias": 1,
                    "procedimientos_especificos": self._adapt_procedures_to_real_system([
                        f"PUESTA EN MARCHA SISTEMA {real_system_power:.1f} kWp EN {real_location}",
                        "Verificar indicadores LED del regulador de carga",
                        "Medir voltajes DC con multimetro en escala 20VDC",
                        f"Probar funcionamiento con irradiacion real: {real_irradiation:.1f} kWh/m2/dia",
                        "Probar funcionamiento de tomacorrientes polarizados 12V",
                        "Verificar encendido de luminarias (focos ahorradores CFL)",
                        "Comprobar sistema de protecciones y fusibles",
                        f"Configurar para autonomia {project_input.get('autonomia_dias', 2)} dias",
                        f"Optimizar segun condiciones climaticas de {real_location}"
                    ], project_input, system_results),
                    "verificaciones": [
                        "LED carga: indica estado bateria correcto",
                        "LED panel: indica generacion solar",
                        "LED consumo: responde a cargas conectadas",
                        "Voltaje salida regulador: 12V estable",
                        f"Sistema produce energia esperada segun irradiacion {real_irradiation:.1f} kWh/m2/dia",
                        f"Verificacion especifica {real_panel_count} paneles modelo {real_panel_type}",
                        f"Autonomia real alcanza {project_input.get('autonomia_dias', 2)} dias segun diseno"
                    ],
                    "parametros_reales": {
                        "irradiacion_local": real_irradiation,
                        "ubicacion_exacta": real_location,
                        "latitud": project_input.get('latitud', 0),
                        "longitud": project_input.get('longitud', 0)
                    }
                },
                {
                    "fase": "Pruebas y entrega personalizada",
                    "duracion_dias": 1,
                    "procedimientos_especificos": self._adapt_procedures_to_real_system([
                        f"ENTREGA SISTEMA COMPLETO {real_system_power:.1f} kWp PARA {real_location}",
                        "Ejecutar protocolo completo de verificacion",
                        "Capacitar usuario en lectura de indicadores LED",
                        f"Explicar mantenimiento especifico para clima de {real_location}",
                        f"Entregar manual personalizado para {real_panel_count} paneles {real_panel_type}",
                        "Explicar mantenimiento mensual: limpieza, verificaciones",
                        "Entregar cronograma mantenimiento adaptado a condiciones locales",
                        "Documentar instalacion con fotografias",
                        f"Entregar analisis financiero: inversion ${real_total_cost:,.0f}",
                        f"Entregar proyecciones de produccion segun irradiacion {real_irradiation:.1f} kWh/m2/dia"
                    ], project_input, system_results),
                    "verificaciones": [
                        "Sistema genera energia durante dia soleado",
                        "Bateria mantiene carga durante noche",
                        f"Sistema produce segun expectativa: {real_system_power:.1f} kWp",
                        "Usuario comprende operacion basica",
                        "Documentacion tecnica completa",
                        f"Verificacion performance vs irradiacion {real_irradiation:.1f} kWh/m2/dia",
                        f"Usuario capacitado en mantenimiento especifico para {real_location}"
                    ],
                    "entregables_finales": {
                        "documentacion_tecnica": f"Manual especifico sistema {real_system_power:.1f} kWp",
                        "analisis_financiero": f"Inversion total: ${real_total_cost:,.0f}",
                        "proyecciones_produccion": f"Basado en irradiacion real {real_irradiation:.1f} kWh/m2/dia",
                        "garantias": f"Garantia especifica para {real_panel_count} paneles {real_panel_type}",
                        "mantenimiento_local": f"Cronograma adaptado a condiciones de {real_location}"
                    }
                }
            ]
        }

        return sequence

    def get_safety_protocol(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera protocolo de seguridad especifico segun ubicacion y tipo de sistema
        """
        location = project_data.get('pais', 'Peru')

        return {
            "epp_obligatorio": [
                "Casco de seguridad con barboquejo",
                "Arnes de seguridad completo con linea de vida",
                "Guantes dielectricos clase 0 (1000V)",
                "Calzado de seguridad con suela dielectrica",
                "Gafas de seguridad con proteccion UV",
                "Ropa de trabajo manga larga (proteccion UV)",
                "Protector solar factor 50+ para areas expuestas"
            ],
            "riesgos_identificados": [
                "Caidas de altura durante instalacion en techos/postes",
                "Electrocucion por voltajes DC elevados (hasta 21V)",
                "Lesiones por manipulacion de paneles pesados",
                "Quemaduras por exposicion prolongada al sol",
                "Cortes por bordes afilados de componentes metalicos"
            ],
            "procedimientos_emergencia": self._get_emergency_procedures(location),
            "verificaciones_pre_trabajo": [
                "Condiciones climaticas favorables (sin lluvia/viento fuerte)",
                "Disponibilidad de kit primeros auxilios",
                "Comunicacion con supervisor/equipo de respaldo",
                "Verificacion funcionamiento de equipos de seguridad"
            ]
        }

    def get_material_specifications(self, components: List[str]) -> Dict[str, Any]:
        """
        Obtiene especificaciones exactas de materiales segun la guia
        """
        return {
            "cables_electricos": {
                "tipo_principal": "Cable mellizo 2x14 AWG",
                "colores": "Rojo (positivo) y Negro (negativo)",
                "aplicacion": "Conexiones DC principales",
                "caracteristicas": "Vulcanizado, resistente a intemperie"
            },
            "herramientas_obligatorias": [
                "Multimetro con escalas DC (20V minimo)",
                "Destornilladores plano y estrella",
                "Alicate universal y de punta",
                "Llave mixta para terminales bateria",
                "Martillo para fijaciones",
                "Pinza amperimetrica (opcional para diagnostico)"
            ],
            "componentes_conexion": [
                "Borneras de baquelita con puentes rojo/negro",
                "Terminales para bateria (tipo borne)",
                "Caja octagonal para tomacorrientes",
                "Sockets/portalamparas para focos ahorradores",
                "Interruptores simples para control luminarias",
                "Cintillos plasticos para sujecion cables"
            ],
            "materiales_fijacion": [
                "Estructura metalica para panel (segun modelo)",
                "Pernos y tornillos con tuercas",
                "Caja de madera o plastico para bateria",
                "Tablero/gabinete para regulador de carga",
                "Poste de madera tratada (instalacion en poste)"
            ]
        }

    def get_maintenance_schedule(self) -> Dict[str, Any]:
        """
        Cronograma de mantenimiento basado en la guia (pagina 42-44)
        """
        return {
            "mantenimiento_mensual": {
                "revision_panel": [
                    "Verificar orientacion e inclinacion correcta",
                    "Limpiar superficie con trapo limpio (sin detergentes)",
                    "Revisar ausencia de sombras durante horas pico",
                    "Verificar conexiones y pernos bien fijados",
                    "Inspeccionar celdas fotovoltaicas sin rayones"
                ],
                "revision_bateria": [
                    "Examinar ausencia de roturas o fugas",
                    "Medir voltaje: 11.7V minimo, 12.6V optimo",
                    "Limpiar terminales con lija fina si hay corrosion",
                    "Verificar conectores bien sujetos"
                ],
                "revision_regulador": [
                    "Limpiar con pano seco, libre de polvo",
                    "Verificar conexiones no sueltas",
                    "Comprobar indicadores LED funcionamiento",
                    "Medir voltaje salida: 12V estable"
                ],
                "revision_instalacion": [
                    "Verificar cableado bien ajustado, sin roturas",
                    "Limpiar sockets y verificar tomacorrientes",
                    "Probar interruptores y estado luminarias",
                    "Limpiar focos ahorradores (especialmente cocina)"
                ]
            },
            "diagnostico_fallas": self._get_troubleshooting_guide()
        }

    def _get_emergency_procedures(self, location: str) -> List[str]:
        """Procedimientos de emergencia segun ubicacion"""
        if location in ["Colombia", "Peru"]:
            return [
                "Contacto emergencias: 123 (Colombia) / 105 (Peru)",
                "Protocolo primeros auxilios electrocucion",
                "Procedimiento rescate en altura con equipo especializado",
                "Punto encuentro seguro alejado de equipos energizados",
                "Kit primeros auxilios obligatorio en sitio trabajo"
            ]
        else:
            return [
                "Contactar servicios emergencia locales",
                "Protocolo primeros auxilios basico",
                "Evacuacion medica segun disponibilidad local"
            ]

    def _get_troubleshooting_guide(self) -> Dict[str, Any]:
        """Guia de solucion de problemas basada en paginas 42-45 del PDF"""
        return {
            "no_hay_energia_consumo": {
                "causas_probables": [
                    "Bateria descargada (voltaje < 11.4V)",
                    "Cortocircuito en consumos",
                    "Conexiones sueltas en regulador"
                ],
                "soluciones": [
                    "Esperar recarga bateria con sol",
                    "Desconectar cargas y verificar cortocircuito",
                    "Revisar y ajustar todas las conexiones"
                ]
            },
            "bateria_descarga_rapido": {
                "causas_probables": [
                    "Bateria con poca capacidad o danada",
                    "Consumo excesivo vs capacidad sistema",
                    "Conexion defectuosa o polaridad inversa"
                ],
                "soluciones": [
                    "Evaluar reemplazo bateria",
                    "Reducir consumos o aumentar capacidad",
                    "Verificar polaridad y estado conexiones"
                ]
            },
            "panel_no_carga": {
                "causas_probables": [
                    "Sombras sobre panel durante dia",
                    "Conexiones flojas en regulador",
                    "Panel defectuoso o regulador danado"
                ],
                "soluciones": [
                    "Eliminar sombras y limpiar panel",
                    "Revisar y ajustar conexiones panel-regulador",
                    "Verificar con multimetro: panel debe dar 17-21V"
                ]
            }
        }

    def _load_installation_procedures(self) -> Dict[str, Any]:
        """Carga procedimientos detallados desde el contenido del PDF"""
        # Esta funcion encapsularia la informacion especifica del PDF
        return {}

    def _load_safety_protocols(self) -> Dict[str, Any]:
        """Carga protocolos de seguridad desde el PDF"""
        return {}

    def _load_material_specs(self) -> Dict[str, Any]:
        """Carga especificaciones de materiales desde el PDF"""
        return {}

    def _load_maintenance_info(self) -> Dict[str, Any]:
        """Carga informacion de mantenimiento desde el PDF"""
        return {}

    def _load_troubleshooting_guide(self) -> Dict[str, Any]:
        """Carga guia de solucion de problemas desde el PDF"""
        return {}

    # ========== FUNCIONES DE ADAPTACION INTELIGENTE ==========

    def _assess_project_complexity(self, project_input: Dict[str, Any], system_results: Dict[str, Any]) -> str:
        """
        Evalua la complejidad del proyecto combinando datos reales
        """
        panel_count = system_results.get('panel_optimization', {}).get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)
        system_power = system_results.get('panel_optimization', {}).get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)
        is_offgrid = project_input.get('tipo_instalacion') == 'off-grid'
        autonomy_days = project_input.get('autonomia_dias', 2)

        complexity_score = 0

        # Factores de complejidad basados en datos reales
        if panel_count > 20: complexity_score += 2
        elif panel_count > 10: complexity_score += 1

        if system_power > 5.0: complexity_score += 2
        elif system_power > 2.0: complexity_score += 1

        if is_offgrid: complexity_score += 2
        if autonomy_days > 3: complexity_score += 1

        if complexity_score >= 5:
            return "alta"
        elif complexity_score >= 3:
            return "media"
        else:
            return "baja"

    def _calculate_complexity_factor(self, project_input: Dict[str, Any], complexity: str) -> int:
        """
        Calcula factor de dias adicionales segun complejidad real
        """
        base_factors = {"baja": 0, "media": 1, "alta": 2}
        additional = 0

        # Factores adicionales basados en datos especificos
        if project_input.get('tipo_instalacion') == 'off-grid':
            additional += 1
        if project_input.get('autonomia_dias', 2) > 3:
            additional += 1

        return base_factors.get(complexity, 1) + additional

    def _calculate_climate_factor(self, location: str, irradiation: float) -> int:
        """
        Ajusta cronograma segun condiciones climaticas reales del sitio
        """
        climate_factor = 0

        # Factores basados en irradiacion real
        if irradiation < 3.0:  # Baja irradiacion, mas dias para ajustes
            climate_factor += 1
        elif irradiation > 6.0:  # Alta irradiacion, condiciones favorables
            climate_factor -= 1

        # Factores geograficos especificos
        if "montana" in location.lower() or "cordillera" in location.lower():
            climate_factor += 1
        if "costa" in location.lower() or "desierto" in location.lower():
            climate_factor += 0  # Neutral

        return max(0, climate_factor)  # No permitir factores negativos

    def _get_optimal_orientation(self, latitude: float, location: str) -> Dict[str, Any]:
        """
        Calcula orientacion optima basada en latitud real del proyecto
        """
        # Hemisferio Sur (como Peru, Colombia)
        if latitude < 0:
            direction = "Norte"
            optimal_angle = 180
        else:
            direction = "Sur"
            optimal_angle = 0

        # Inclinacion optima = latitud + ajuste
        optimal_inclination = abs(latitude)
        if optimal_inclination < 15:
            optimal_inclination = 15  # Minimo recomendado

        return {
            "direccion": direction,
            "angulo": optimal_angle,
            "inclinacion": round(optimal_inclination, 1),
            "metodo_verificacion": f"Usar brujula o metodo manual del sol para verificar {direction}"
        }

    def _get_climate_considerations(self, location: str, irradiation: float) -> List[str]:
        """
        Obtiene consideraciones climaticas especificas del sitio
        """
        considerations = []

        # Basado en irradiacion real
        if irradiation > 6.0:
            considerations.append("Alta irradiacion: usar proteccion UV extra, evitar horas 11:00-15:00")
        elif irradiation < 3.0:
            considerations.append("Baja irradiacion: optimizar angulos, considerar dias nublados en cronograma")

        # Basado en ubicacion geografica
        if "colombia" in location.lower():
            considerations.extend([
                "Temporada de lluvias: evitar instalacion durante abril-noviembre",
                "Humedad alta: proteger conexiones electricas extra"
            ])
        elif "peru" in location.lower():
            considerations.extend([
                "Costa: considerar salinidad del ambiente",
                "Sierra: temperatura variable, trabajo temprano en manana"
            ])

        # Consideraciones generales
        considerations.append("Verificar pronostico 48h antes de instalacion")

        return considerations

    def _adapt_procedures_to_real_system(self, base_procedures: List[str],
                                       project_input: Dict[str, Any],
                                       system_results: Dict[str, Any]) -> List[str]:
        """
        Adapta procedimientos genericos del manual a sistema especifico real
        """
        adapted = []

        panel_data = system_results.get('panel_optimization', {})
        materials_data = system_results.get('materials_labor', {})

        for procedure in base_procedures:
            # Sustituir informacion generica con datos reales
            adapted_procedure = procedure

            # Reemplazar datos especificos del proyecto
            real_panel_count = panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 1)
            real_power = panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 0)

            adapted_procedure = adapted_procedure.replace("X paneles", f"{real_panel_count} paneles")
            adapted_procedure = adapted_procedure.replace("X kWp", f"{real_power:.1f} kWp")

            adapted.append(adapted_procedure)

        return adapted


# Funcion para ser registrada en el toolkit del agente
def get_adaptive_installation_sequence(project_input: str, system_results: str) -> ToolResponse:
    """
    Genera secuencia de instalacion ADAPTADA combinando:
    - Datos especificos del proyecto (ubicacion, tipo, etc.)
    - Resultados de analisis de otros agentes (solar, paneles, materiales, financiero)
    - Procedimientos tecnicos del manual SFD
    """
    try:
        input_data = json.loads(project_input)
        results_data = json.loads(system_results)

        tool = InstallationGuideTool()
        sequence = tool.get_installation_sequence(input_data, results_data)

        result_json = json.dumps(sequence, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=sequence
        )
    except Exception as e:
        error_response = {"error": f"Error al generar secuencia adaptada de instalacion: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )

def get_safety_requirements(project_data: str) -> ToolResponse:
    """
    Obtiene requisitos de seguridad especificos para el proyecto
    """
    try:
        data = json.loads(project_data)
        tool = InstallationGuideTool()
        safety = tool.get_safety_protocol(data)
        result_json = json.dumps(safety, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=safety
        )
    except Exception as e:
        error_response = {"error": f"Error al generar protocolo de seguridad: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )

def get_material_specifications(components: str) -> ToolResponse:
    """
    Obtiene especificaciones detalladas de materiales
    """
    try:
        components_list = json.loads(components)
        tool = InstallationGuideTool()
        specs = tool.get_material_specifications(components_list)
        result_json = json.dumps(specs, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=specs
        )
    except Exception as e:
        error_response = {"error": f"Error al obtener especificaciones de materiales: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )

def get_maintenance_schedule() -> ToolResponse:
    """
    Obtiene cronograma completo de mantenimiento
    """
    try:
        tool = InstallationGuideTool()
        schedule = tool.get_maintenance_schedule()
        result_json = json.dumps(schedule, ensure_ascii=False, indent=2)
        return ToolResponse(
            content=[TextBlock(type="text", text=result_json)],
            metadata=schedule
        )
    except Exception as e:
        error_response = {"error": f"Error al generar cronograma de mantenimiento: {str(e)}"}
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(error_response, ensure_ascii=False))],
            metadata=error_response
        )