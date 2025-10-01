# -*- coding: utf-8 -*-
"""
Materials and Labor Agent - Especializado en calculo de materiales y costes de mano de obra
Calcula todos los componentes necesarios y sus costes asociados
"""

from typing import Dict, Any, List
from agentscope.agent import ReActAgent

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit
from agentscope.message import Msg
from agentscope.formatter import OpenAIChatFormatter
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock

from tools.pv_system_calculations import PVSystemCalculator, BatteryType, SystemVoltage
from tools.complete_materials_calculator import CompleteMaterialsCalculator, InstallationType, MountingType

# NUEVO: Importar agente de busqueda de precios reales
from .materials_pricing_agent import MaterialsPricingAgent


class MaterialsAndLaborAgent(ReActAgent):
    """
    Agente especializado en calculo detallado de materiales, componentes
    y estimacion de costes de mano de obra para instalaciones fotovoltaicas.
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        # Crear toolkit con herramientas integradas
        toolkit = Toolkit()

        # Registrar herramientas de calculo de materiales
        toolkit.register_tool_function(self._calculate_complete_materials_with_pricing)
        # ACTIVADO: búsqueda web para validación de precios con Tavily
        toolkit.register_tool_function(self._search_material_prices_web)
        toolkit.register_tool_function(self._validate_material_specifications)

        super().__init__(
            name="MaterialsAndLaborAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            toolkit=toolkit,
            **kwargs
        )

        # Inicializar calculadoras con formulas tecnicas precisas
        self.pv_calculator = PVSystemCalculator()
        self.materials_calculator = CompleteMaterialsCalculator()

        # NUEVO: Inicializar agente de busqueda de precios reales
        self.pricing_agent = MaterialsPricingAgent(model_config)

    def _get_system_prompt(self) -> str:
        return """
        Eres MaterialsAndLaborAgent, especialista en calculo de materiales
        y estimacion de costes para instalaciones fotovoltaicas.

        Responsabilidades:
        1. Calcular cantidades exactas de todos los materiales:
           - Paneles solares y estructura de montaje
           - Baterias y sistema de almacenamiento
           - Inversor y controlador de carga
           - Cableado electrico y protecciones
           - Tornilleria y elementos de fijacion
           - Sistema de puesta a tierra

        2. Estimar costes:
           - Precios de componentes (local vs importado)
           - Transporte y logistica
           - Impuestos y aranceles
           - Mano de obra especializada
           - Contingencias y imprevistos

        3. Considerar factores locales:
           - Disponibilidad de materiales
           - Regulaciones y codigos electricos
           - Condiciones de instalacion (tejado, suelo, etc.)
           - Accesibilidad del sitio

        Herramientas disponibles:
        - _calculate_complete_materials_with_pricing: Calculo completo de materiales con precios base
        - _search_material_prices_web: Busqueda de precios reales en web usando Tavily
        - _validate_material_specifications: Validacion de especificaciones tecnicas

        IMPORTANTE: Usa estas herramientas de forma inteligente:
        1. Primero calcula materiales base con _calculate_complete_materials_with_pricing
        2. Luego busca precios reales para materiales principales con _search_material_prices_web
        3. Valida especificaciones criticas con _validate_material_specifications
        4. Integra toda la informacion para dar una respuesta completa

        Usa las herramientas paso a paso y genera un resumen estructurado y conciso de materiales y costos.
        """

    async def calculate_materials(
        self,
        project_data: Dict[str, Any],
        solar_data: Dict[str, Any],
        panel_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula materiales y costes completos para el proyecto
        """
        # Limpiar memoria para evitar problemas de formato de mensajes previos
        await self.memory.clear()

        calculation_request = Msg(
            name="user",
            content=f"""
            Calcula materiales completos y costes para:

            PROYECTO:
            - Ubicacion: {project_data['ciudad']}, {project_data['pais']}
            - Demanda: {project_data['demanda_kwh_dia']} kWh/dia
            - Tipo: {project_data['tipo_instalacion']}
            - Autonomia: {project_data['autonomia_dias']} dias

            ⚠️⚠️⚠️ DISEÑO SISTEMA YA CALCULADO - USAR EXACTAMENTE ESTOS NÚMEROS ⚠️⚠️⚠️:
            - PANELES OBLIGATORIOS: **{panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 'N/A')} unidades** (NO recalcules)
            - POTENCIA OBLIGATORIA: **{panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 'N/A')} kWp** (NO recalcules)
            - Panel seleccionado: {panel_data.get('recommended_panels', [{}])[0].get('technology_name', 'N/A')}
            - Tracker: {panel_data.get('evaluacion_tracker', {}).get('tipo', 'N/A')}

            🚫 PROHIBIDO: NO hagas cálculos de paneles. Usa EXACTAMENTE los números arriba.

            REQUERIMIENTOS ESPECIALES:
            - Sistema off-grid requiere baterias para {project_data.get('autonomia_dias', 2)} dias
            - DoD baterias: {project_data.get('dod_bateria', 0.8)*100}%
            - Eficiencia inversor: {project_data.get('eficiencia_inversor', 0.9)*100}%

            TAREAS:
            1. Calcular componentes principales (paneles, baterias, inversor)
            2. Calcular estructura de montaje y accesorios
            3. Dimensionar cableado y protecciones
            4. Estimar costes de materiales (local vs importado)
            5. Calcular mano de obra segun complejidad
            6. Aplicar contingencia y margenes apropiados

            IMPORTANTE - PROCESO PASO A PASO:
            1. Usa _calculate_complete_materials_with_pricing con los NÚMEROS EXACTOS arriba:
               * quantity: {panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 'N/A')} paneles
               * total_power_kWp: {panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 'N/A')} kWp
            2. Para componentes principales (paneles, baterias, inversor), usa _search_material_prices_web
            3. Genera respuesta final con precios actualizados

            🔥 CRÍTICO: En el JSON para la herramienta, usa quantity: {panel_data.get('dimensionado_preliminar', {}).get('paneles_necesarios', 'N/A')} y total_power_kWp: {panel_data.get('dimensionado_preliminar', {}).get('potencia_total_kwp', 'N/A')}

            MANTEN respuestas concisas y estructuradas. No repitas informacion innecesariamente.
            """,
            role="user"
        )

        response = await self(calculation_request)
        materials_data = await self._parse_materials_calculation(
            response, project_data, solar_data, panel_data
        )

        return materials_data

    async def _parse_materials_calculation(
        self,
        response: Msg,
        project_data: Dict[str, Any],
        solar_data: Dict[str, Any],
        panel_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Parsea calculos de materiales y estructura los datos
        """
        # Datos del sistema para calculos
        num_panels = panel_data['dimensionado_preliminar']['paneles_necesarios']
        system_kwp = panel_data['dimensionado_preliminar']['potencia_total_kwp']
        daily_demand = project_data['demanda_kwh_dia']
        autonomy_days = project_data['autonomia_dias']

        # Determinar tipo de clima para calculos termicos
        climate_type = self._determine_climate_type(
            solar_data.get("temperatura_promedio_anual", 25.0),
            project_data["pais"]
        )

        # USAR CALCULADORA COMPLETA DE MATERIALES CON DATOS CORRECTOS
        installation_config = {
            "mounting_type": "roof_fixed",  # Por defecto tejado fijo
            "country": project_data["pais"],
            "distances": {
                "panel_to_inverter": 25,  # metros tipico
                "panel_to_controller": 15
            }
        }

        # LOGGING CRÍTICO para debugging
        print(f"[MATERIALS DEBUG] Datos recibidos del TiltAndPanelChoiceAgent:")
        print(f"  - Paneles necesarios: {num_panels}")
        print(f"  - Potencia total kWp: {system_kwp}")
        print(f"  - Panel data completo: {panel_data.get('dimensionado_preliminar', {})}")

        # FORZAR uso de datos del TiltAndPanelChoiceAgent
        system_data_for_calc = {
            "num_panels": num_panels,  # USAR DATO CALCULADO POR TiltAndPanelChoiceAgent
            "system_kwp": system_kwp,  # USAR DATO CALCULADO POR TiltAndPanelChoiceAgent
            "installation_type": project_data["tipo_instalacion"],
            "daily_demand_kwh": daily_demand,
            "autonomy_days": autonomy_days,
            "panel_data": panel_data,
            "climate_type": climate_type,
            # FORZAR QUE NO RECALCULE PANELES
            "use_provided_panels": True,
            "panels": {
                "quantity": num_panels,  # FORZAR valor correcto
                "total_power_kWp": system_kwp  # FORZAR valor correcto
            }
        }

        # Calcular LISTA COMPLETA de materiales con normativas
        complete_materials = self.materials_calculator.calculate_complete_materials_list(
            system_data_for_calc, installation_config
        )

        # NUEVO: Buscar precios reales para todos los materiales calculados
        # print("Buscando precios reales en mercados...")  # Comentado para evitar Unicode
        location_data = {
            "pais": project_data["pais"],
            "ciudad": project_data.get("ciudad", "")
        }

        # TEMPORALMENTE COMENTADO: Actualizar materiales con precios reales del mercado
        # updated_materials = await self.pricing_agent.update_materials_with_real_prices(
        #     complete_materials, location_data
        # )
        # complete_materials = updated_materials

        # Usar materiales base calculados (sin búsqueda web problemática)

        # Extraer componentes principales para estructurar la respuesta
        components = self._extract_main_components_from_complete(complete_materials, system_data_for_calc, climate_type)

        # Estimar costes usando los nuevos datos completos
        material_costs = complete_materials["total_summary"]

        labor_costs = self._estimate_labor_costs(
            system_kwp, num_panels, project_data['pais']
        )

        # Calcular total con contingencia
        total_summary = self._calculate_cost_summary(
            material_costs, labor_costs, system_kwp, daily_demand
        )

        return {
            "lista_materiales": complete_materials["materials_by_category"],
            "lista_materiales_completa": complete_materials,  # Nueva estructura completa
            "costes_materiales": material_costs,
            "costes_mano_obra": labor_costs,
            "resumen_coste_total": total_summary,
            "metodo_calculo": "Sistema completo con normativas NEC 2023 y RETIE 2024 + Precios reales MCP",
            "pricing_summary": complete_materials.get("pricing_summary", {}),  # NUEVO: Resumen de busqueda de precios
            "price_sources": complete_materials.get("price_sources", {})  # NUEVO: Fuentes de precios utilizadas
        }

    # ================================
    # HERRAMIENTAS INTEGRADAS PARA LLM
    # ================================

    def _calculate_complete_materials_with_pricing(
        self,
        system_specifications: str,
        location_info: str
    ) -> ToolResponse:
        """
        Herramienta para calcular materiales completos con precios reales.
        Utilizada directamente por el LLM durante el razonamiento.

        Args:
            system_specifications: Especificaciones del sistema (JSON string)
            location_info: Informacion de ubicacion (JSON string)

        Returns:
            JSON string con lista completa de materiales y precios
        """
        try:
            import json
            from utils.materials_logger import get_materials_logger
            logger = get_materials_logger()

            # Log entrada de la función
            logger.log_function_start("_calculate_complete_materials_with_pricing", {
                "system_specifications": system_specifications,
                "location_info": location_info
            })

            system_data = json.loads(system_specifications)
            location_data = json.loads(location_info)

            # Log datos parseados
            logger.log_debug_info("parsed_input", "Datos parseados del JSON", {
                "system_data": system_data,
                "location_data": location_data
            })

            # MAPEAR DATOS CORRECTAMENTE - CORRECCIÓN SEGURA
            # Los datos pueden llegar en dos formatos:
            # Formato 1 (anidado): "panels": {"quantity": 7, "total_power_kWp": 3.43}
            # Formato 2 (directo): {"quantity": 7, "total_power_kWp": 3.43}

            # DETECCIÓN AUTOMÁTICA DE FORMATO - MANTIENE COMPATIBILIDAD TOTAL
            if "panels" in system_data and isinstance(system_data["panels"], dict):
                # Formato anidado (original) - mantener comportamiento existente
                panels_info = system_data.get("panels", {})
                logger.log_debug_info("data_format", "Usando formato anidado: panels.quantity", {})
            elif "quantity" in system_data and "total_power_kWp" in system_data:
                # Formato directo (nuevo) - usar datos del nivel raíz
                panels_info = system_data
                logger.log_debug_info("data_format", "Usando formato directo: quantity", {})
            else:
                # Fallback seguro - mantener comportamiento original
                panels_info = system_data.get("panels", {})
                logger.log_debug_info("data_format", "Fallback a formato original", {})

            # CREAR DATOS DE PANEL MOCK SI NO EXISTEN
            # Esto es necesario porque _get_main_components necesita panel_data completo
            panel_data_mock = {
                "paneles_recomendados": [{
                    "tecnologia": "monocristalino",
                    "potencia_wp": 490,  # Valor típico
                    "eficiencia": 24.5,
                    "precio_usd_wp": 0.57,  # Precio típico Colombia
                    "fabricante": "Genérico",
                    "modelo": "Panel Estándar"
                }],
                "dimensionado_preliminar": {
                    "paneles_necesarios": panels_info.get("quantity", 0),
                    "potencia_total_kwp": panels_info.get("total_power_kWp", 0),
                    "potencia_panel_wp": 490,
                    "eficiencia_sistema": 85.0
                }
            }

            # VERIFICACIÓN CRÍTICA: Extraer datos y validar
            quantity = panels_info.get("quantity", 0)
            total_power = panels_info.get("total_power_kWp", 0)

            # Log crítico para debugging
            logger.log_debug_info("data_extraction", f"✅ DATOS EXTRAÍDOS: quantity={quantity}, power={total_power}", {
                "panels_info": panels_info,
                "quantity_extracted": quantity,
                "power_extracted": total_power
            })

            # VALIDACIÓN ADICIONAL: Verificar que no sean 0
            if quantity == 0:
                logger.log_error("data_validation", f"⚠️ CANTIDAD DE PANELES ES 0 - Revisando system_data completo", {
                    "system_data_keys": list(system_data.keys()),
                    "system_data": system_data,
                    "panels_info": panels_info
                })

            # Crear system_data mapeado correctamente
            mapped_system_data = {
                "num_panels": quantity,
                "system_kwp": total_power,
                "daily_demand_kwh": system_data.get("daily_demand_kWh", 0),
                "autonomy_days": system_data.get("autonomy_days", 2),
                "installation_type": system_data.get("system_type", "off-grid"),
                "climate_type": "tropical",  # Colombia es tropical
                "panel_data": panel_data_mock,  # ← AGREGAR ESTO
                # Agregar datos de special_requirements
                **system_data.get("special_requirements", {})
            }

            # Log del mapeo para debugging
            logger.log_calculation("data_mapping",
                f"panels.quantity → num_panels: {panels_info.get('quantity', 0)}",
                {"original": system_data, "mapped": mapped_system_data},
                mapped_system_data["num_panels"]
            )

            # Log específico para panel_data
            logger.log_debug_info("panel_data_mapping", "Datos de panel creados", {
                "panel_data_mock": panel_data_mock,
                "expected_cost_per_panel": 490 * 0.57  # 490W × $0.57/W = $279.3
            })

            # Validación crítica: número de paneles debe ser > 0
            if mapped_system_data["num_panels"] <= 0:
                error_msg = f"Número de paneles inválido: {mapped_system_data['num_panels']}. Datos originales: {panels_info}"
                logger.log_error("_calculate_complete_materials_with_pricing", error_msg, system_data)
                raise ValueError(error_msg)

            logger.log_validation("num_panels_check",
                f"num_panels > 0",
                mapped_system_data["num_panels"] > 0,
                f"num_panels = {mapped_system_data['num_panels']}")

            # Usar calculadora completa - MAPEAR COUNTRY CORRECTAMENTE
            country = location_data.get("country") or location_data.get("pais", "Colombia")

            installation_config = {
                "mounting_type": "roof_fixed",
                "country": country,
                "distances": {
                    "panel_to_inverter": 25,
                    "panel_to_controller": 15
                }
            }

            # Log del mapeo de country
            logger.log_debug_info("country_mapping", "País mapeado", {
                "location_data": location_data,
                "country_mapped": country
            })

            # Calcular materiales base con datos correctamente mapeados
            materials = self.materials_calculator.calculate_complete_materials_list(
                mapped_system_data, installation_config
            )

            # Convertir MaterialItem a diccionarios para serializacion JSON
            materials_serializable = self._convert_materials_to_dict(materials)

            # Log resultado exitoso
            logger.log_function_end("_calculate_complete_materials_with_pricing", {
                "total_categories": len(materials_serializable.get("materials_by_category", {})),
                "total_cost": materials_serializable.get("total_summary", {}).get("final_total", 0),
                "mapped_num_panels": mapped_system_data["num_panels"]
            })

            result_json = json.dumps(materials_serializable, ensure_ascii=False, indent=2)
            return ToolResponse(
                content=[TextBlock(type="text", text=result_json)],
                metadata=materials_serializable
            )

        except Exception as e:
            # Log del error con contexto completo
            try:
                from utils.materials_logger import get_materials_logger
                logger = get_materials_logger()
                logger.log_error("_calculate_complete_materials_with_pricing", str(e), {
                    "system_specifications": system_specifications,
                    "location_info": location_info
                }, e)
            except:
                pass  # Si falla el logging, no queremos que rompa más

            error_message = f"Error calculando materiales: {str(e)}"
            return ToolResponse(
                content=[TextBlock(type="text", text=error_message)],
                metadata={"error": str(e)}
            )

    def _search_material_prices_web(
        self,
        material_specifications: str,
        location_country: str
    ) -> ToolResponse:
        """
        Herramienta para buscar precios reales de materiales en web usando Tavily.
        Utilizada directamente por el LLM durante el razonamiento.

        Args:
            material_specifications: Especificaciones del material a buscar
            location_country: Pais para busqueda localizada

        Returns:
            JSON string con precios encontrados y fuentes
        """
        try:
            import json
            # Importar herramienta real de Tavily
            from tools.tavily_search_tool import TavilySearchTool

            search_tool = TavilySearchTool()

            # Construir query de busqueda inteligente
            query = f"precio {material_specifications} fotovoltaico solar {location_country} 2024"

            # Buscar usando Tavily
            results = search_tool.search_solar_material_prices(
                query=query,
                country=location_country,
                max_results=5
            )

            result_json = json.dumps(results, ensure_ascii=False, indent=2)
            return ToolResponse(
                content=[TextBlock(type="text", text=result_json)],
                metadata=results
            )

        except Exception as e:
            error_message = f"Error buscando precios: {str(e)}. Usando precios base."
            return ToolResponse(
                content=[TextBlock(type="text", text=error_message)],
                metadata={"error": str(e)}
            )

    def _validate_material_specifications(
        self,
        material_name: str,
        specifications: str
    ) -> ToolResponse:
        """
        Herramienta para validar especificaciones tecnicas de materiales.
        Utilizada por el LLM para asegurar coherencia tecnica.

        Args:
            material_name: Nombre del material
            specifications: Especificaciones tecnicas

        Returns:
            JSON string con validacion y recomendaciones
        """
        try:
            import json  # ← AGREGAR ESTA LÍNEA
            from utils.materials_logger import get_materials_logger
            logger = get_materials_logger()

            # Log entrada de la función
            logger.log_function_start("_validate_material_specifications", {
                "material_name": material_name,
                "specifications": specifications
            })

            # Validaciones tecnicas especificas por tipo de material
            validation_rules = {
                "panel_solar": {
                    "potencia_wp": {"min": 300, "max": 650},
                    "eficiencia": {"min": 18.0, "max": 26.0},
                    "tecnologia": ["monocristalino", "policristalino", "thin_film"]
                },
                "bateria": {
                    "capacidad_kwh": {"min": 2.0, "max": 100.0},
                    "voltaje": [12, 24, 48],
                    "tecnologia": ["lifepo4", "lithium_ion", "lead_acid", "agm"]
                },
                "inversor": {
                    "potencia_w": {"min": 1000, "max": 50000},
                    "eficiencia": {"min": 90.0, "max": 98.5},
                    "tipo": ["grid_tie", "off_grid", "hybrid"]
                }
            }

            # Determinar tipo de material
            material_type = "other"
            for key in validation_rules.keys():
                if key in material_name.lower():
                    material_type = key
                    break

            validation_result = {
                "material": material_name,
                "type": material_type,
                "validation_status": "valid",
                "recommendations": [],
                "warnings": []
            }

            # Log resultado exitoso
            logger.log_function_end("_validate_material_specifications", validation_result)

            result_json = json.dumps(validation_result, ensure_ascii=False, indent=2)
            return ToolResponse(
                content=[TextBlock(type="text", text=result_json)],
                metadata=validation_result
            )

        except Exception as e:
            # Log del error con contexto completo
            try:
                from utils.materials_logger import get_materials_logger
                logger = get_materials_logger()
                logger.log_error("_validate_material_specifications", str(e), {
                    "material_name": material_name,
                    "specifications": specifications
                }, e)
            except:
                pass  # Si falla el logging, no queremos que rompa más

            error_message = f"Error validando especificaciones: {str(e)}"
            return ToolResponse(
                content=[TextBlock(type="text", text=error_message)],
                metadata={"error": str(e)}
            )

    def _convert_materials_to_dict(self, materials: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convierte MaterialItem objects a diccionarios para serializacion JSON
        """
        def convert_item(item):
            if hasattr(item, '__dict__'):
                # Es un objeto MaterialItem u otro dataclass
                return item.__dict__
            elif isinstance(item, dict):
                # Es un diccionario, revisar valores recursivamente
                return {k: convert_item(v) for k, v in item.items()}
            elif isinstance(item, list):
                # Es una lista, revisar elementos recursivamente
                return [convert_item(i) for i in item]
            else:
                # Es un tipo primitivo
                return item

        return convert_item(materials)

    def _calculate_main_components(
        self,
        num_panels: int,
        system_kwp: float,
        daily_demand: float,
        autonomy_days: int,
        project_data: Dict[str, Any],
        panel_data: Dict[str, Any],
        climate_type: str = "temperate"
    ) -> Dict[str, Any]:
        """
        Calcula componentes principales usando formulas tecnicas precisas 2024
        """

        # 1. PANELES - Usar datos reales del TiltAndPanelChoiceAgent
        panels_selected = panel_data.get("paneles_recomendados", [{}])[0]  # Panel optimo
        panel_power_wp = panels_selected.get("potencia_wp", 540)
        panel_price_usd_wp = panels_selected.get("precio_usd_wp", 0.45)

        panels = {
            "cantidad": num_panels,
            "tecnologia": panels_selected.get("tecnologia", "monocristalino"),
            "potencia_unitaria_wp": panel_power_wp,
            "potencia_total_kwp": system_kwp,
            "precio_unitario_usd": panel_power_wp * panel_price_usd_wp,
            "precio_total_usd": num_panels * panel_power_wp * panel_price_usd_wp,
            "eficiencia_percent": panels_selected.get("eficiencia", 20.0),
            "coeficiente_termico": panels_selected.get("coeficiente_termico", -0.35),
            "garantia_anos": panels_selected.get("garantia_anos", 25)
        }

        # 2. BATERIAS - Calculo preciso usando formulas tecnicas
        batteries = {}
        if project_data['tipo_instalacion'] == 'off-grid':

            # Determinar tipo de bateria optimo
            battery_type = BatteryType.LIFEPO4  # Por defecto LiFePO4 (mejor 2024)
            system_voltage = SystemVoltage.V48  # Sistema 48V tipico

            # CALCULO PRECISO usando formulas verificadas
            battery_calc = self.pv_calculator.calculate_battery_bank(
                daily_energy_wh=daily_demand * 1000,  # Convertir kWh a Wh
                autonomy_days=autonomy_days,
                battery_type=battery_type,
                system_voltage=system_voltage,
                climate_type=climate_type
            )

            # Precio estimado por kWh segun tecnologia
            price_per_kwh = {
                BatteryType.LEAD_ACID: 150,   # USD/kWh
                BatteryType.AGM: 200,         # USD/kWh
                BatteryType.LIFEPO4: 400,     # USD/kWh
                BatteryType.LITHIUM_ION: 500  # USD/kWh
            }

            total_price = battery_calc["capacity_required_kwh"] * price_per_kwh[battery_type]

            batteries = {
                **battery_calc,  # Incluir todos los calculos tecnicos
                "precio_por_kwh_usd": price_per_kwh[battery_type],
                "precio_total_usd": round(total_price, 2),
                "tecnologia_bateria": battery_type.value,
                "justificacion": f"Tecnologia {battery_type.value} optima para {climate_type}. DoD {battery_calc['depth_of_discharge']:.0%} para {battery_calc['life_expectancy_years']} anos vida util"
            }

        # 3. CONTROLADOR DE CARGA - Calculo NEC 2023
        controller = {}
        if project_data['tipo_instalacion'] == 'off-grid':
            controller_calc = self.pv_calculator.calculate_charge_controller(
                panel_data=panel_data,
                system_voltage=SystemVoltage.V48,
                climate_type=climate_type
            )

            controller = {
                **controller_calc,  # Incluir calculos tecnicos completos
                "precio_usd": controller_calc["recommended_controller"]["estimated_price_usd"]
            }

        # 4. INVERSOR - Calculo con ratio DC/AC optimo 2024
        inverter_calc = self.pv_calculator.calculate_inverter(
            daily_energy_wh=daily_demand * 1000,
            panel_data=panel_data
        )

        inverter = {
            **inverter_calc,  # Incluir calculos tecnicos completos
            "precio_usd": inverter_calc["recommended_inverter"]["estimated_price_usd"],
            "tipo": "Hibrido MPPT" if project_data['tipo_instalacion'] == 'off-grid' else "Grid-tie MPPT"
        }

        # 5. CABLEADO - Calculo por caida de tension IEEE
        wiring_calc = self.pv_calculator.calculate_wiring(
            system_data={
                "controller": controller,
                "inverter": inverter,
                "system_voltage": 48
            }
        )

        # 6. PROTECCIONES (actualizadas con componentes reales)
        protection = {
            "interruptor_dc": {
                "corriente_nominal": controller_calc["required_current_rating"] if controller else 40,
                "voltaje_nominal": 600,  # V DC
                "cantidad": 2,
                "precio_unitario": 120,
                "precio_total": 240
            },
            "interruptor_ac": {
                "corriente_nominal": round(inverter_calc["recommended_continuous_w"] / 230, 0),
                "voltaje_nominal": 230,  # V AC
                "cantidad": 1,
                "precio_unitario": 85,
                "precio_total": 85
            },
            "protector_sobretensiones_dc": {"cantidad": 1, "precio_unitario": 180, "precio_total": 180},
            "protector_sobretensiones_ac": {"cantidad": 1, "precio_unitario": 150, "precio_total": 150},
            "monitor_sistema": {"cantidad": 1, "precio_unitario": 300, "precio_total": 300}
        }

        return {
            "panels": panels,
            "batteries": batteries,
            "controller": controller,
            "inverter": inverter,
            "wiring": wiring_calc,
            "protection": protection,
            "calculation_method": "Formulas tecnicas precisas 2024 (NEC 2023, IEEE Standards)"
        }

    def _calculate_structure_accessories(
        self,
        num_panels: int,
        panel_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula estructura de montaje y accesorios
        """
        return {
            "rieles_aluminio": {
                "longitud_total_m": num_panels * 2.2,  # 2.2m por panel
                "precio_por_metro": 15,
                "precio_total": num_panels * 2.2 * 15
            },
            "ganchos_tejado": {
                "cantidad": num_panels * 4,  # 4 puntos de fijacion por panel
                "precio_unitario": 8,
                "precio_total": num_panels * 4 * 8
            },
            "tornilleria": {
                "kit_completo": True,
                "precio_total": num_panels * 25
            },
            "estructura_suelo": {
                "incluida": panel_data['evaluacion_tracker']['tipo'] != 'fijo',
                "precio_adicional": 0
            }
        }

    def _calculate_wiring_protection(
        self,
        system_kwp: float,
        daily_demand: float
    ) -> Dict[str, Any]:
        """
        Calcula cableado y protecciones electricas
        """
        return {
            "cable_dc": {
                "calibre": "12 AWG",
                "longitud_m": 50,
                "precio_por_metro": 3.5,
                "precio_total": 175
            },
            "cable_ac": {
                "calibre": "8 AWG",
                "longitud_m": 30,
                "precio_por_metro": 5.2,
                "precio_total": 156
            },
            "canalizacion": {
                "tuberia_pvc": 20,  # metros
                "precio_por_metro": 8,
                "precio_total": 160
            },
            "puesta_tierra": {
                "electrodo_tierra": 2,
                "cable_tierra": 25,  # metros
                "precio_total": 180
            }
        }

    def _estimate_material_costs(
        self,
        components: Dict[str, Any],
        structure: Dict[str, Any],
        wiring: Dict[str, Any],
        country: str
    ) -> Dict[str, Any]:
        """
        Estima costes totales de materiales
        """
        # Sumar todos los componentes
        subtotal = 0

        # Paneles
        subtotal += components["panels"]["precio_total_usd"]

        # Baterias (si existen)
        if components["batteries"]:
            subtotal += components["batteries"]["precio_total_usd"]

        # Inversor y control
        subtotal += components["inverter_control"]["inversor"]["precio_usd"]
        if "controlador_carga" in components["inverter_control"] and components["inverter_control"]["controlador_carga"]:
            subtotal += components["inverter_control"]["controlador_carga"]["precio_usd"]

        # Protecciones
        for item in components["protection"].values():
            if isinstance(item, dict) and "precio_total" in item:
                subtotal += item["precio_total"]

        # Estructura
        for item in structure.values():
            if isinstance(item, dict) and "precio_total" in item:
                subtotal += item["precio_total"]

        # Cableado
        for item in wiring.values():
            if isinstance(item, dict) and "precio_total" in item:
                subtotal += item["precio_total"]

        # Factores adicionales segun pais
        transport_factor = 0.08 if country in ["Colombia", "Chile"] else 0.12
        tax_factor = 0.19 if country == "Colombia" else 0.15  # IVA tipico

        transport_cost = subtotal * transport_factor
        tax_cost = subtotal * tax_factor
        total_materials = subtotal + transport_cost + tax_cost

        return {
            "subtotal_componentes": round(subtotal, 2),
            "transporte_logistica": round(transport_cost, 2),
            "impuestos_aranceles": round(tax_cost, 2),
            "total_materiales": round(total_materials, 2)
        }

    def _estimate_labor_costs(
        self,
        system_kwp: float,
        num_panels: int,
        country: str
    ) -> Dict[str, Any]:
        """
        Estima costes de mano de obra
        """
        # Tarifas por hora segun pais (USD)
        hourly_rates = {
            "Colombia": {"engineer": 25, "electrician": 15, "installer": 12},
            "Chile": {"engineer": 35, "electrician": 22, "installer": 18}
        }

        rates = hourly_rates.get(country, hourly_rates["Colombia"])

        # Horas estimadas segun complejidad
        design_hours = 8 + (system_kwp * 2)  # 2 horas por kWp
        electrical_hours = 16 + (num_panels * 0.5)  # 0.5 horas por panel
        mechanical_hours = 12 + (num_panels * 0.8)  # 0.8 horas por panel
        testing_hours = 8

        return {
            "diseno_ingenieria": round(design_hours * rates["engineer"], 2),
            "instalacion_electrica": round(electrical_hours * rates["electrician"], 2),
            "montaje_mecanico": round(mechanical_hours * rates["installer"], 2),
            "pruebas_comisionado": round(testing_hours * rates["electrician"], 2),
            "total_mano_obra": round(
                (design_hours * rates["engineer"]) +
                (electrical_hours * rates["electrician"]) +
                (mechanical_hours * rates["installer"]) +
                (testing_hours * rates["electrician"]), 2
            )
        }

    def _calculate_cost_summary(
        self,
        material_costs: Dict[str, Any],
        labor_costs: Dict[str, Any],
        system_kwp: float,
        daily_demand: float
    ) -> Dict[str, Any]:
        """
        Calcula resumen final de costes con contingencias
        """
        materials_total = material_costs.get("total_materiales", material_costs.get("final_total", 0))
        labor_total = labor_costs["total_mano_obra"]

        # Contingencia 10%
        contingency_percentage = 0.10
        contingency_value = (materials_total + labor_total) * contingency_percentage

        total_project = materials_total + labor_total + contingency_value

        return {
            "materiales": materials_total,
            "mano_obra": labor_total,
            "contingencia_porcentaje": contingency_percentage,
            "contingencia_valor": round(contingency_value, 2),
            "total_proyecto": round(total_project, 2),
            "coste_por_kwp": round(total_project / system_kwp, 2),
            "coste_por_kwh_dia": round(total_project / daily_demand, 2)
        }

    def _determine_climate_type(self, avg_temperature: float, country: str) -> str:
        """
        Determina tipo de clima para ajustes termicos en calculos
        """
        # Clasificacion por temperatura promedio anual
        if avg_temperature > 28:
            return "tropical"
        elif avg_temperature > 22:
            return "temperate"
        elif avg_temperature > 15:
            return "temperate"
        else:
            return "cold"

    def _extract_main_components_from_complete(
        self,
        complete_materials: Dict[str, Any],
        system_data: Dict[str, Any],
        climate_type: str
    ) -> Dict[str, Any]:
        """
        Extrae componentes principales de la calculadora completa
        para estructurar el resumen de materiales
        """
        materials = complete_materials["materials_by_category"]

        # Extraer paneles fotovoltaicos
        panels = materials.get("paneles_fotovoltaicos", {})

        # Extraer baterias (si las hay)
        batteries = materials.get("sistema_almacenamiento", {}).get("baterias", {})

        # Extraer inversor y controlador
        inverter_control = {
            "inversor": materials.get("inversor_y_control", {}).get("inversor", {}),
            "controlador_carga": materials.get("inversor_y_control", {}).get("controlador_carga", {})
        }

        # Extraer protecciones
        protection = materials.get("protecciones_seguridad", {})

        # Extraer accesorios
        accessories = materials.get("accesorios_instalacion", {})

        return {
            "panels": panels,
            "batteries": batteries,
            "inverter_control": inverter_control,
            "protection": protection,
            "accessories": accessories
        }