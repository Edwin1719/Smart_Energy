# -*- coding: utf-8 -*-
"""
Tilt and Panel Choice Agent - Especializado en optimizacion de orientacion y seleccion de paneles
Calcula inclinacion optima, azimuth, evalua trackers y selecciona paneles adecuados
"""

import math
from typing import Dict, Any, List, Tuple
from agentscope.agent import ReActAgent

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit
from agentscope.message import Msg
from agentscope.formatter import OpenAIChatFormatter

from tools.tilt_calc_tool import TiltCalculationTool
from tools.panel_catalog_tool import PanelCatalogTool
from tools.tracker_evaluation_tool import TrackerEvaluationTool
from tools.panel_standards_2024 import PANEL_STANDARDS


class TiltAndPanelChoiceAgent(ReActAgent):
    """
    Agente especializado en optimizacion de orientacion de paneles y seleccion
    de tecnologia fotovoltaica mas adecuada para cada proyecto.
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        toolkit = Toolkit()
        toolkit.register_tool_function(TiltCalculationTool().calculate_optimal_tilt)
        toolkit.register_tool_function(PanelCatalogTool().search_panels_with_individual_params)
        toolkit.register_tool_function(TrackerEvaluationTool().evaluate_tracker_viability)

        super().__init__(
            name="TiltAndPanelChoiceAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            toolkit=toolkit,
            **kwargs
        )

    def _get_system_prompt(self) -> str:
        return """
        Eres TiltAndPanelChoiceAgent, especialista en optimizacion de orientacion
        y seleccion de tecnologia fotovoltaica.

        Tus responsabilidades:
        1. Calcular inclinacion optima de paneles segun latitud y estacionalidad
        2. Determinar azimuth optimo (generalmente Sur en hemisferio norte)
        3. Evaluar viabilidad de sistemas de tracking (1 eje / 2 ejes)
        4. Seleccionar 2-3 alternativas de paneles solares adecuados
        5. Considerar eficiencia, temperatura, coste, disponibilidad local

        Herramientas disponibles:
        - calculate_optimal_tilt: Calculo de inclinacion optima y azimuth
        - search_panels_with_individual_params: Busqueda en catalogo de paneles
        - evaluate_tracker_viability: Evaluacion tecnico-economica de trackers

        Criterios de evaluacion trackers:
        - Solo recomendar si mejora de produccion > 15%
        - Considerar complejidad, mantenimiento, coste adicional
        - Evaluar condiciones climaticas (viento, granizo)

        Formato de salida JSON:
        {
            "orientacion_optima": {
                "inclinacion_grados": float,
                "azimuth_grados": float,
                "justificacion": string
            },
            "evaluacion_tracker": {
                "recomendado": boolean,
                "tipo": "fijo|1_eje|2_ejes",
                "mejora_produccion_porcentaje": float,
                "coste_adicional_estimado": float,
                "justificacion": string
            },
            "paneles_recomendados": [
                {
                    "fabricante": string,
                    "modelo": string,
                    "potencia_wp": float,
                    "eficiencia": float,
                    "precio_usd_wp": float,
                    "garantia_anos": int,
                    "tecnologia": "mono|poli|amorfo",
                    "disponibilidad": "local|importado",
                    "justificacion": string
                }
            ],
            "dimensionado_preliminar": {
                "paneles_necesarios": int,
                "potencia_total_kwp": float,
                "area_total_m2": float
            }
        }
        """

    async def optimize_tilt_and_panels(
        self,
        project_data: Dict[str, Any],
        solar_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimiza orientacion y selecciona paneles para el proyecto
        """
        # Limpiar memoria para evitar problemas de formato de mensajes previos
        await self.memory.clear()

        # Preparar datos de manera segura para evitar problemas de formato
        variacion_estacional_str = f"Min: {solar_data['variacion_estacional']['min']:.2f}, Max: {solar_data['variacion_estacional']['max']:.2f}"

        optimization_request = Msg(
            name="user",
            content=f"""
            Optimiza orientacion y selecciona paneles para:

            PROYECTO:
            - Ubicacion: {project_data['ciudad']}, {project_data['pais']}
            - Latitud: {project_data['latitud']} grados
            - Demanda: {project_data['demanda_kwh_dia']} kWh/dia
            - Tipo: {project_data['tipo_instalacion']}
            - Presupuesto: {project_data.get('presupuesto', 'No especificado')}

            CONFIGURACION SISTEMA:
            - Voltaje sistema: {project_data.get('voltaje_sistema', '24V')}
            - Tipo bateria: {project_data.get('tipo_bateria', 'AGM')}
            - Patron consumo nocturno: {project_data.get('patron_consumo_nocturno', 30)}%

            RECURSO SOLAR:
            - Irradiacion promedio: {solar_data['irradiacion_promedio_anual']:.2f} kWh/m2/dia
            - Horas pico sol: {solar_data['horas_pico_sol_promedio']:.2f}
            - Variacion estacional: {variacion_estacional_str}

            TAREAS:
            1. Usa calculate_optimal_tilt para calcular inclinacion y azimuth optimos
            2. Usa evaluate_tracker_viability para evaluar si conviene tracker
            3. Usa search_panels_with_individual_params para seleccionar paneles con:
               - power_requirement_wp: {int(project_data['demanda_kwh_dia'] * 1000)}
               - climate_conditions: "tropical"
               - space_limited: false
               - min_efficiency: 18.0
               - max_budget_usd_wp: 1.0
            4. Calcula dimensionado preliminar considerando voltaje sistema, tipo bateria y patron consumo
            """,
            role="user"
        )

        response = await self(optimization_request)
        optimization_data = self._parse_optimization_results(response, project_data, solar_data)

        return optimization_data

    def _parse_optimization_results(
        self,
        response: Msg,
        project_data: Dict[str, Any],
        solar_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Parsea resultados de optimizacion y calcula dimensionado
        """
        # Calculos basicos de orientacion
        latitude = project_data["latitud"]
        optimal_tilt = self._calculate_optimal_tilt(latitude)
        azimuth = 180 if latitude >= 0 else 0  # Sur en hemisferio norte, Norte en sur

        # Evaluacion de tracker (simplificada)
        tracker_evaluation = self._evaluate_tracker_economics(
            solar_data["irradiacion_promedio_anual"],
            project_data.get("presupuesto")
        )

        # Seleccion de paneles basada en estandares 2024 y condiciones climaticas
        avg_temperature = solar_data.get("temperatura_promedio_anual", 25.0)
        space_limited = project_data.get("espacio_limitado", False)

        panel_options = self._get_panel_recommendations(
            project_data["pais"],
            project_data.get("presupuesto"),
            avg_temperature,
            space_limited
        )

        # Dimensionado preliminar
        sizing = self._calculate_preliminary_sizing(
            project_data["demanda_kwh_dia"],
            solar_data["horas_pico_sol_promedio"],
            panel_options[0]["potencia_wp"],  # Usar primer panel como referencia
            project_data  # Pasar datos del proyecto para calculos avanzados
        )

        return {
            "orientacion_optima": {
                "inclinacion_grados": optimal_tilt,
                "azimuth_grados": azimuth,
                "justificacion": f"Inclinacion {optimal_tilt} grados optimizada para latitud {latitude} grados"
            },
            "evaluacion_tracker": tracker_evaluation,
            "paneles_recomendados": panel_options,
            "dimensionado_preliminar": sizing
        }

    def _calculate_optimal_tilt(self, latitude: float) -> float:
        """
        Calcula inclinacion optima basada en latitud
        """
        # Regla general: latitud +/- 15 grados segun estacionalidad deseada
        # Para maximizar produccion anual: aproximadamente igual a latitud
        optimal_tilt = abs(latitude)

        # Ajustes segun hemisferio y latitud
        if abs(latitude) < 15:  # Zonas ecuatoriales
            optimal_tilt = 15
        elif abs(latitude) > 60:  # Zonas polares
            optimal_tilt = 60

        return round(optimal_tilt, 1)

    def _evaluate_tracker_economics(
        self,
        annual_irradiance: float,
        budget: float = None
    ) -> Dict[str, Any]:
        """
        Evalua viabilidad economica de sistemas de tracking
        """
        # Estimaciones de mejora de produccion
        single_axis_improvement = 0.20  # 20% mejora tipica
        dual_axis_improvement = 0.30   # 30% mejora tipica

        # Estimaciones de coste adicional (por kWp instalado)
        single_axis_cost = 800  # USD/kWp adicional
        dual_axis_cost = 1500   # USD/kWp adicional

        # Recomendacion basada en umbral del 15%
        if single_axis_improvement >= 0.15:
            return {
                "recomendado": True,
                "tipo": "1_eje",
                "mejora_produccion_porcentaje": single_axis_improvement * 100,
                "coste_adicional_estimado": single_axis_cost,
                "justificacion": f"Tracker 1 eje recomendado: {single_axis_improvement*100:.1f}% mejora supera umbral 15%"
            }
        else:
            return {
                "recomendado": False,
                "tipo": "fijo",
                "mejora_produccion_porcentaje": 0,
                "coste_adicional_estimado": 0,
                "justificacion": "Instalacion fija recomendada por mejor relacion coste-beneficio"
            }

    def _get_panel_recommendations(
        self,
        country: str,
        budget: float = None,
        avg_temperature: float = 25.0,
        space_limited: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Obtiene recomendaciones de paneles basadas en estandares cientificos 2024
        y condiciones climaticas especificas
        """
        recommendations = []
        budget_per_wp = budget / 3000 if budget else None  # Estimacion: 3kWp tipico

        # Seleccionar 3 tecnologias optimas
        technologies = self._select_optimal_technologies(
            avg_temperature, budget_per_wp, space_limited, country
        )

        for i, tech_name in enumerate(technologies):
            tech_data = PANEL_STANDARDS.get_technology(tech_name)
            if not tech_data:
                continue

            # Calcular perdidas termicas para esta tecnologia
            temp_losses = PANEL_STANDARDS.calculate_temperature_losses(
                tech_name, avg_temperature
            )

            # Determinar potencia y precio representativos
            avg_efficiency = (tech_data.efficiency_min + tech_data.efficiency_max) / 2
            avg_price = sum(tech_data.price_range_usd_wp) / 2

            # Ajustar potencia por area estandar (2m2)
            panel_area_m2 = 2.0
            peak_power_wp = int(panel_area_m2 * 1000 * avg_efficiency / 100)

            # Crear recomendacion
            recommendation = {
                "tecnologia": tech_name,
                "nombre_tecnologia": tech_data.name,
                "potencia_wp": peak_power_wp,
                "eficiencia": round(avg_efficiency, 1),
                "precio_usd_wp": round(avg_price, 2),
                "coeficiente_termico": tech_data.temp_coefficient,
                "perdidas_termicas_estimadas": round(temp_losses * 100, 1),  # %
                "garantia_anos": 25,
                "degradacion_anual": tech_data.degradation_annual,
                "disponibilidad": self._estimate_availability(tech_name, country),
                "ventajas": tech_data.advantages[:2],  # Top 2 ventajas
                "estado_mercado": tech_data.market_status,
                "justificacion": self._generate_tech_justification(
                    tech_name, avg_temperature, temp_losses, i
                )
            }

            # Ajustes especificos por tecnologia
            if tech_name == "bifacial":
                recommendation["ganancia_bifacial_estimada"] = 15  # % adicional
                recommendation["eficiencia_efectiva"] = round(avg_efficiency * 1.15, 1)

            recommendations.append(recommendation)

        return recommendations

    def _select_optimal_technologies(
        self,
        avg_temp: float,
        budget_per_wp: float,
        space_limited: bool,
        country: str
    ) -> List[str]:
        """
        Selecciona las 3 mejores tecnologias segun condiciones especificas
        """
        technologies = []

        # Tecnologia principal basada en temperatura
        primary_tech = PANEL_STANDARDS.get_optimal_technology(
            avg_temp, budget_per_wp, space_limited
        )
        technologies.append(primary_tech)

        # Opcion economica (si no es la principal)
        if budget_per_wp and budget_per_wp < 0.50:
            if "policristalino" not in technologies:
                technologies.append("policristalino")
            elif "pelicula_delgada" not in technologies:
                technologies.append("pelicula_delgada")

        # Opcion premium (si no es la principal)
        if primary_tech != "bifacial":
            technologies.append("bifacial")
        elif primary_tech != "monocristalino":
            technologies.append("monocristalino")

        # Completar con tecnologia complementaria
        all_techs = ["monocristalino", "pelicula_delgada", "bifacial", "policristalino"]
        for tech in all_techs:
            if tech not in technologies:
                technologies.append(tech)
                break

        return technologies[:3]  # Maximo 3 recomendaciones

    def _estimate_availability(self, technology: str, country: str) -> str:
        """Estima disponibilidad por region"""
        country_availability = {
            "Colombia": {
                "monocristalino": "local",
                "policristalino": "local",
                "pelicula_delgada": "importado",
                "bifacial": "importado"
            },
            "Chile": {
                "monocristalino": "local",
                "policristalino": "local",
                "pelicula_delgada": "importado",
                "bifacial": "local"
            }
        }

        return country_availability.get(country, {}).get(technology, "importado")

    def _generate_tech_justification(
        self,
        technology: str,
        avg_temp: float,
        temp_losses: float,
        priority: int
    ) -> str:
        """Genera justificacion tecnica especifica"""

        tech_data = PANEL_STANDARDS.get_technology(technology)
        if not tech_data:
            return "Tecnologia estandar"

        priority_labels = ["OPTIMO", "ALTERNATIVA", "COMPLEMENTARIA"]
        label = priority_labels[min(priority, 2)]

        if technology == "pelicula_delgada" and avg_temp > 28:
            return f"{label}: Ideal para clima caliente ({avg_temp:.1f} gradosC). Menores perdidas termicas ({temp_losses*100:.1f}% vs 8-10% tipico)"

        elif technology == "monocristalino":
            return f"{label}: Maxima eficiencia comercial ({tech_data.efficiency_max}%), tecnologia madura y confiable"

        elif technology == "bifacial":
            return f"{label}: Eficiencia efectiva hasta {tech_data.efficiency_max * 1.15:.1f}% con ganancia bifacial +15%"

        elif technology == "policristalino":
            return f"{label}: Opcion economica (${tech_data.price_range_usd_wp[0]:.2f}/Wp), adecuada para presupuestos limitados"

        else:
            return f"{label}: {tech_data.advantages[0] if tech_data.advantages else 'Tecnologia confiable'}"

    def _calculate_preliminary_sizing(
        self,
        daily_demand_kwh: float,
        peak_sun_hours: float,
        panel_power_wp: float,
        project_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Calcula dimensionado preliminar del sistema considerando configuracion avanzada
        """
        # Obtener parametros adicionales
        voltaje_sistema = project_data.get('voltaje_sistema', '24V') if project_data else '24V'
        tipo_bateria = project_data.get('tipo_bateria', 'AGM') if project_data else 'AGM'
        patron_nocturno = project_data.get('patron_consumo_nocturno', 30) if project_data else 30

        # Perdidas del sistema ajustadas por voltaje
        voltage_losses = {
            '12V': 0.18,  # Mayor perdida en 12V por corrientes altas
            '24V': 0.15,  # Perdida estandar
            '48V': 0.12   # Menor perdida en 48V
        }
        system_losses = voltage_losses.get(voltaje_sistema, 0.15)

        # Factor de eficiencia de bateria segun tipo
        battery_efficiency = {
            'AGM': 0.85,    # 85% eficiencia
            'Gel': 0.87,    # 87% eficiencia
            'Litio': 0.95   # 95% eficiencia
        }
        bat_efficiency = battery_efficiency.get(tipo_bateria, 0.85)

        # Ajuste por patron de consumo nocturno
        # Mayor consumo nocturno requiere mas capacidad por ciclos de bateria
        night_factor = 1.0 + (patron_nocturno / 100 * 0.3)  # 30% incremento max

        # Calcular demanda efectiva considerando todos los factores
        effective_demand = daily_demand_kwh / (1 - system_losses) / bat_efficiency * night_factor

        # Calcular potencia requerida
        required_power_kw = effective_demand / peak_sun_hours
        required_power_wp = required_power_kw * 1000

        # Numero de paneles
        panels_needed = math.ceil(required_power_wp / panel_power_wp)
        actual_power_kwp = (panels_needed * panel_power_wp) / 1000

        # Area estimada (asumiendo 2 m2 por panel tipico)
        area_per_panel = 2.0
        total_area_m2 = panels_needed * area_per_panel

        return {
            "paneles_necesarios": panels_needed,
            "potencia_total_kwp": round(actual_power_kwp, 2),
            "area_total_m2": round(total_area_m2, 1),
            "factor_utilizacion": round(daily_demand_kwh / (actual_power_kwp * peak_sun_hours), 3),
            "configuracion_sistema": {
                "voltaje": voltaje_sistema,
                "tipo_bateria": tipo_bateria,
                "patron_consumo_nocturno": f"{patron_nocturno}%",
                "perdidas_sistema": f"{system_losses*100:.1f}%",
                "eficiencia_bateria": f"{bat_efficiency*100:.1f}%",
                "factor_ajuste_nocturno": round(night_factor, 2)
            }
        }