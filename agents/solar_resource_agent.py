# -*- coding: utf-8 -*-
"""
Solar Resource Agent - Especializado en analisis de recurso solar
Obtiene datos de irradiacion, clima y condiciones ambientales
"""

from typing import Dict, Any, List
from agentscope.agent import ReActAgent
from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit
from agentscope.message import Msg
from agentscope.formatter import OpenAIChatFormatter
from agentscope.tool import ToolResponse

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.solar_resource_tool import SolarResourceTool
from tools.climate_analysis_tool import ClimateAnalysisTool


class SolarResourceAgent(ReActAgent):
    """
    Agente especializado en analisis de recurso solar y condiciones climaticas.
    Proporciona datos precisos de irradiacion, horas pico de sol y factores ambientales.
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        toolkit = Toolkit()
        toolkit.register_tool_function(SolarResourceTool().get_solar_data)
        toolkit.register_tool_function(ClimateAnalysisTool().analyze_climate)

        super().__init__(
            name="SolarResourceAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            toolkit=toolkit,
            **kwargs
        )

    def _get_system_prompt(self) -> str:
        return """
        Eres SolarResourceAgent, especialista en analisis de recurso solar y condiciones climaticas.

        Tu responsabilidad es obtener y analizar:
        1. Datos de irradiacion solar mensual y promedio anual (kWh/m2/dia)
        2. Horas pico de sol por ubicacion geografica
        3. Variaciones estacionales y climaticas
        4. Factores de perdidas ambientales (polvo, humedad, temperatura)
        5. Datos historicos de clima para estimaciones precisas

        Herramientas disponibles:
        - solar_resource_tool: Consulta APIs como PVGIS, NREL para datos de irradiacion
        - climate_analysis_tool: Analisis de factores climaticos y ambientales

        Formato de salida JSON:
        {
            "irradiacion_mensual": [array 12 meses],
            "irradiacion_promedio_anual": float,
            "horas_pico_sol_promedio": float,
            "variacion_estacional": {"min": float, "max": float},
            "factores_perdidas": {
                "temperatura": float,
                "polvo_suciedad": float,
                "sombreado_nubes": float,
                "total_estimado": float
            },
            "recomendaciones": [lista de strings]
        }
        """

    async def analyze_solar_resource(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analiza el recurso solar para una ubicacion especifica usando APIs reales
        """
        try:
            # Limpiar memoria para evitar problemas de formato de mensajes previos
            await self.memory.clear()

            # El agente usara automaticamente las herramientas registradas a traves del modelo
            analysis_request = Msg(
                name="user",
                content=f"""
                Analiza el recurso solar para el siguiente proyecto:

                UBICACION:
                - Pais: {project_data['pais']}
                - Ciudad: {project_data['ciudad']}
                - Coordenadas: {project_data['latitud']}, {project_data['longitud']}

                PROYECTO:
                - Demanda: {project_data['demanda_kwh_dia']} kWh/dia
                - Tipo instalacion: {project_data['tipo_instalacion']}

                TAREAS:
                1. Usa get_solar_data para obtener datos reales de irradiacion solar
                2. Usa analyze_climate para evaluar condiciones climaticas especificas
                3. Analiza si el recurso solar es adecuado para la demanda del proyecto
                4. Identifica factores climaticos que afecten el rendimiento
                5. Proporciona recomendaciones especificas para la ubicacion

                Responde en formato JSON con:
                - irradiacion_promedio_anual: valor en kWh/m2/dia
                - horas_pico_sol_promedio: horas diarias
                - variacion_estacional: min y max valores
                - factores_climaticos: analisis ambiental
                - adecuacion_proyecto: evaluacion para demanda especifica
                - recomendaciones: sugerencias tecnicas
                """,
                role="user"
            )

            response = await self(analysis_request)
            enhanced_solar_data = self._parse_solar_analysis(response, project_data)

            return enhanced_solar_data

        except Exception as e:
            print(f"Error en analisis de recurso solar: {e}")
            # Fallback si hay problemas con APIs
            return self._get_emergency_fallback_data(project_data)

    def _parse_solar_analysis(
        self,
        response: Msg,
        project_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Parsea la respuesta del agente con datos reales de las herramientas
        """
        try:
            # Intentar extraer JSON de la respuesta
            import json

            # Manejar diferentes tipos de contenido del mensaje
            if hasattr(response, 'content'):
                if isinstance(response.content, str):
                    response_text = response.content
                elif isinstance(response.content, list):
                    # Si el contenido es una lista, buscar el texto en los bloques
                    response_text = ""
                    for block in response.content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            response_text += block.get("text", "")
                        elif isinstance(block, str):
                            response_text += block
                else:
                    response_text = str(response.content)
            else:
                response_text = str(response)

            # Buscar JSON en la respuesta
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                # Fallback si no hay JSON valido
                data = self._get_emergency_fallback_data(project_data)

        except Exception as e:
            print(f"Error parseando respuesta: {e}")
            # Fallback si hay error parseando
            data = self._get_emergency_fallback_data(project_data)

        # Buscar datos climáticos en las herramientas
        climate_data = {}
        solar_tool_data = {}

        # Extraer datos de las diferentes herramientas de la respuesta
        if hasattr(response, 'content') and isinstance(response.content, list):
            for item in response.content:
                tool_result = None
                # NUEVA LÓGICA: Manejar objeto ToolResponse directamente
                if isinstance(item, ToolResponse):
                    tool_result = item.metadata
                # LÓGICA ANTERIOR: Manejar formato de texto (para compatibilidad)
                elif isinstance(item, dict) and item.get("type") == "text":
                    try:
                        tool_result = json.loads(item.get("text", "{}"))
                    except json.JSONDecodeError:
                        continue
                
                if tool_result:
                    # Si tiene datos climáticos específicos
                    if "temperatura_ambiente_promedio" in tool_result:
                        climate_data = tool_result

                    # Si tiene datos solares específicos
                    if "irradiacion_mensual" in tool_result:
                        solar_tool_data = tool_result

        # Combinar datos climáticos con datos solares
        combined_climate_data = {}
        if climate_data:
            # Datos ambientales reales
            combined_climate_data.update({
                "temperatura_ambiente_promedio": climate_data.get("temperatura_ambiente_promedio"),
                "humedad_relativa_promedio": climate_data.get("humedad_relativa_promedio"),
                "precipitacion_anual_mm": climate_data.get("precipitacion_anual_mm"),
                "velocidad_viento_promedio": climate_data.get("velocidad_viento_promedio"),
                "tipo_clima": climate_data.get("tipo_clima"),
                "nivel_polvo": climate_data.get("nivel_polvo")
            })

            # Factores de pérdidas del análisis climático
            if "factores_perdidas" in climate_data:
                combined_climate_data["factores_perdidas"] = climate_data["factores_perdidas"]

        # Estructura final con datos validados y completos
        enhanced_data = {
            "irradiacion_promedio_anual": data.get("irradiacion_promedio_anual") or solar_tool_data.get("irradiacion_promedio_anual", 4.5),
            "horas_pico_sol_promedio": data.get("horas_pico_sol_promedio") or solar_tool_data.get("horas_pico_sol_promedio", 4.5),
            "variacion_estacional": data.get("variacion_estacional") or solar_tool_data.get("variacion_estacional", {"min": 3.8, "max": 5.2}),

            # Datos climáticos completos
            "factores_climaticos": combined_climate_data if combined_climate_data else data.get("factores_climaticos", {}),

            # Datos de irradiación mensual
            "irradiacion_mensual": solar_tool_data.get("irradiacion_mensual", []),

            # Metadatos de calidad de datos
            "fuente_datos": solar_tool_data.get("fuente_datos", "Fuente no especificada"),
            "nivel_confianza": solar_tool_data.get("nivel_confianza", "Medio"),
            "periodo_datos": solar_tool_data.get("periodo_datos", "No especificado"),
            "coordenadas_consultadas": solar_tool_data.get("coordenadas_consultadas", "No especificadas"),

            # Datos de proyecto
            "adecuacion_proyecto": data.get("adecuacion_proyecto", "Adecuado para la demanda solicitada"),
            "recomendaciones": data.get("recomendaciones", ["Usar inclinacion optima", "Considerar limpieza regular"])
        }

        return enhanced_data

    def _extract_llm_recommendations(self, response: Msg) -> List[str]:
        """
        Extrae recomendaciones del analisis contextual del LLM
        """
        # Simplificado - en implementacion real se parsearia la respuesta del LLM
        return [
            "Analisis contextual completado con datos reales de API",
            "Considerar factores climaticos locales especificos",
            "Validacion cruzada entre multiples fuentes de datos"
        ]

    def _assess_demand_suitability(self, peak_sun_hours: float, daily_demand: float) -> str:
        """
        Evalua si el recurso solar es adecuado para la demanda
        """
        # Estimacion rapida: potencia requerida / horas pico
        estimated_system_kw = (daily_demand * 1.15) / peak_sun_hours  # 15% perdidas

        if estimated_system_kw < 5:
            return "Recurso solar excelente para la demanda requerida"
        elif estimated_system_kw < 15:
            return "Recurso solar adecuado, sistema de tamano medio requerido"
        else:
            return "Demanda alta - evaluar viabilidad de sistema grande"

    def _identify_climate_risks(self, country: str, seasonal_variation: Dict[str, float]) -> List[str]:
        """
        Identifica riesgos climaticos especificos por pais
        """
        risks = []

        # Variacion estacional
        variation_ratio = seasonal_variation['max'] / seasonal_variation['min']
        if variation_ratio > 1.5:
            risks.append("Alta variacion estacional - considerar sobredimensionado")

        # Riesgos por pais
        country_risks = {
            "Colombia": ["Temporada de lluvias prolongada", "Humedad alta"],
            "Chile": ["Sequias extremas", "Variacion altitudinal"],
            "Mexico": ["Tormentas de polvo", "Huracanes costeros"],
            "Brazil": ["Temporada humeda intensa", "Variacion regional extrema"]
        }

        risks.extend(country_risks.get(country, ["Evaluar condiciones climaticas locales"]))
        return risks

    def _suggest_optimizations(
        self,
        solar_data: Dict[str, Any],
        project_data: Dict[str, Any]
    ) -> List[str]:
        """
        Sugiere optimizaciones basadas en datos reales
        """
        optimizations = []

        # Optimizacion por recurso
        if solar_data['horas_pico_sol_promedio'] > 5.5:
            optimizations.append("Recurso excelente - considerar sistema tracking")
        elif solar_data['horas_pico_sol_promedio'] < 3.5:
            optimizations.append("Recurso limitado - maximizar eficiencia de paneles")

        # Optimizacion por tipo de instalacion
        if project_data['tipo_instalacion'] == 'off-grid':
            optimizations.append("Sistema off-grid - dimensionar baterias para mes critico")
        else:
            optimizations.append("Sistema on-grid - optimizar para net metering")

        return optimizations

    def _get_emergency_fallback_data(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Datos de emergencia si fallan las APIs
        """
        # Fallback basico por zona geografica
        lat = abs(project_data["latitud"])

        if lat < 10:  # Ecuatorial
            base_irradiance = 5.5
        elif lat < 25:  # Tropical
            base_irradiance = 5.0
        elif lat < 35:  # Subtropical
            base_irradiance = 4.5
        else:  # Templado
            base_irradiance = 4.0

        return {
            "irradiacion_promedio_anual": base_irradiance,
            "horas_pico_sol_promedio": base_irradiance,
            "variacion_estacional": {"min": base_irradiance * 0.8, "max": base_irradiance * 1.2},
            "fuente_datos": "Estimacion geografica (APIs no disponibles)",
            "nivel_confianza": "Bajo - Recomendado validar con mediciones",
            "recomendaciones": [
                "CRITICO: Datos estimados - validar con mediciones locales",
                "Contactar estacion meteorologica local",
                "Considerar periodo de prueba antes de instalacion final"
            ],
            "analisis_contextual": {
                "adecuacion_demanda": "Requiere validacion con datos reales",
                "factores_riesgo_identificados": ["Incertidumbre en datos de entrada"],
                "optimizaciones_sugeridas": ["Implementar monitoreo de recurso solar"]
            }
        }


class SolarResourceAnalyzer:
    """
    Clase auxiliar para calculos especificos de recurso solar
    """

    @staticmethod
    def calculate_annual_energy_potential(
        irradiance_monthly: List[float],
        panel_efficiency: float = 0.20,
        system_losses: float = 0.15
    ) -> float:
        """
        Calcula el potencial energetico anual por m2 de panel
        """
        annual_irradiance = sum(irradiance_monthly) * 30.44  # Promedio dias/mes
        usable_energy = annual_irradiance * panel_efficiency * (1 - system_losses)
        return usable_energy

    @staticmethod
    def estimate_seasonal_variation_impact(
        monthly_data: List[float],
        daily_demand: float
    ) -> Dict[str, Any]:
        """
        Estima el impacto de la variacion estacional en el diseno del sistema
        """
        min_month = min(monthly_data)
        max_month = max(monthly_data)
        variation_ratio = max_month / min_month

        return {
            "variacion_ratio": variation_ratio,
            "mes_critico": monthly_data.index(min_month) + 1,
            "mes_optimo": monthly_data.index(max_month) + 1,
            "necesita_sobredimensionado": variation_ratio > 1.3,
            "factor_sobredimensionado": max(1.0, 1.2 / (min_month / sum(monthly_data) * 12))
        }