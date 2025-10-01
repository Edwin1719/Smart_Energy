# -*- coding: utf-8 -*-
"""
Tracker Evaluation Tool - Herramienta para evaluacion tecnico-economica de sistemas de tracking
Analiza viabilidad de trackers solares basado en criterios de mejora >15% y condiciones locales
"""

import math
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


@dataclass
class TrackerAnalysis:
    """Resultado del analisis de tracker"""
    tracker_type: str
    energy_gain_percent: float
    cost_increase_percent: float
    payback_years: float
    viable: bool
    justification: str


class TrackerEvaluationTool:
    """
    Herramienta para evaluar viabilidad tecnico-economica de sistemas de tracking solar
    """

    def __init__(self):
        # Configuraciones tipicas de trackers
        self.tracker_configs = {
            "single_axis": {
                "energy_gain_base": 20.0,  # % ganancia base
                "cost_increase": 80.0,     # % aumento de costo
                "maintenance_factor": 1.5,  # Factor de mantenimiento
                "complexity": "medium"
            },
            "dual_axis": {
                "energy_gain_base": 30.0,  # % ganancia base
                "cost_increase": 150.0,    # % aumento de costo
                "maintenance_factor": 2.0,  # Factor de mantenimiento
                "complexity": "high"
            }
        }

        # Factores ambientales que afectan trackers
        self.environmental_factors = {
            "wind_resistance": {
                "low": 1.0,      # Sin impacto
                "medium": 0.95,  # 5% reduccion
                "high": 0.85     # 15% reduccion
            },
            "dust_accumulation": {
                "low": 1.0,
                "medium": 0.92,  # 8% reduccion
                "high": 0.85     # 15% reduccion
            },
            "maintenance_access": {
                "good": 1.0,
                "limited": 0.9,  # 10% penalizacion
                "poor": 0.8      # 20% penalizacion
            }
        }

    def evaluate_tracker_viability(
        self,
        project_data: Dict[str, Any],
        solar_conditions: Dict[str, Any],
        economic_parameters: Optional[Dict[str, Any]] = None
    ) -> ToolResponse:
        """
        Evalua viabilidad de sistemas de tracking

        Args:
            project_data: Datos del proyecto (ubicacion, presupuesto, etc.)
            solar_conditions: Condiciones solares del sitio
            economic_parameters: Parametros economicos (tarifa, inflacion, etc.)

        Returns:
            Analisis completo de viabilidad de trackers
        """

        latitude = project_data.get("latitud", 0)
        budget = project_data.get("presupuesto", None)
        climate_conditions = project_data.get("condiciones_climaticas", {})

        # Evaluar cada tipo de tracker
        single_axis_analysis = self._analyze_single_axis_tracker(
            latitude, solar_conditions, climate_conditions, budget
        )

        dual_axis_analysis = self._analyze_dual_axis_tracker(
            latitude, solar_conditions, climate_conditions, budget
        )

        # Determinar recomendacion final
        recommendation = self._determine_recommendation(
            single_axis_analysis, dual_axis_analysis
        )

        # Analisis economico detallado
        economic_analysis = self._perform_economic_analysis(
            single_axis_analysis, dual_axis_analysis,
            economic_parameters, project_data
        )

        result = {
            "evaluation_summary": {
                "recommended_option": recommendation["type"],
                "justification": recommendation["justification"],
                "meets_15_percent_threshold": recommendation["meets_threshold"]
            },
            "single_axis_tracker": single_axis_analysis,
            "dual_axis_tracker": dual_axis_analysis,
            "economic_analysis": economic_analysis,
            "site_specific_factors": self._analyze_site_factors(
                latitude, climate_conditions
            ),
            "maintenance_considerations": self._get_maintenance_recommendations(
                recommendation["type"]
            )
        }
        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(result))],
            metadata=result
        )

    def _analyze_single_axis_tracker(
        self,
        latitude: float,
        solar_conditions: Dict[str, Any],
        climate: Dict[str, Any],
        budget: Optional[float]
    ) -> Dict[str, Any]:
        """Analiza tracker de eje simple"""

        config = self.tracker_configs["single_axis"]

        # Calcular ganancia energetica ajustada por latitud
        base_gain = config["energy_gain_base"]
        latitude_adjustment = self._calculate_latitude_adjustment(latitude, "single_axis")

        # Ajustes por condiciones ambientales
        environmental_adjustment = self._calculate_environmental_adjustment(climate)

        # Ganancia final
        energy_gain = base_gain * latitude_adjustment * environmental_adjustment

        # Analisis de costos
        cost_analysis = self._analyze_costs(config, budget, energy_gain)

        # Evaluacion de viabilidad
        viable = (
            energy_gain >= 15.0 and  # Umbral minimo
            cost_analysis["acceptable_cost"] and
            self._check_technical_feasibility(climate, "single_axis")
        )

        return {
            "type": "single_axis",
            "energy_gain_percent": round(energy_gain, 1),
            "cost_increase_percent": config["cost_increase"],
            "viable": viable,
            "technical_details": {
                "base_gain": base_gain,
                "latitude_adjustment": latitude_adjustment,
                "environmental_adjustment": environmental_adjustment,
                "final_gain": energy_gain
            },
            "cost_analysis": cost_analysis,
            "justification": self._generate_justification(
                "single_axis", energy_gain, viable, cost_analysis
            )
        }

    def _analyze_dual_axis_tracker(
        self,
        latitude: float,
        solar_conditions: Dict[str, Any],
        climate: Dict[str, Any],
        budget: Optional[float]
    ) -> Dict[str, Any]:
        """Analiza tracker de doble eje"""

        config = self.tracker_configs["dual_axis"]

        # Calcular ganancia energetica
        base_gain = config["energy_gain_base"]
        latitude_adjustment = self._calculate_latitude_adjustment(latitude, "dual_axis")
        environmental_adjustment = self._calculate_environmental_adjustment(climate)

        energy_gain = base_gain * latitude_adjustment * environmental_adjustment

        # Analisis de costos
        cost_analysis = self._analyze_costs(config, budget, energy_gain)

        # Evaluacion de viabilidad (criterios mas estrictos)
        viable = (
            energy_gain >= 20.0 and  # Umbral mas alto para dual axis
            cost_analysis["acceptable_cost"] and
            self._check_technical_feasibility(climate, "dual_axis") and
            budget and budget > 50000  # Presupuesto minimo para dual axis
        )

        return {
            "type": "dual_axis",
            "energy_gain_percent": round(energy_gain, 1),
            "cost_increase_percent": config["cost_increase"],
            "viable": viable,
            "technical_details": {
                "base_gain": base_gain,
                "latitude_adjustment": latitude_adjustment,
                "environmental_adjustment": environmental_adjustment,
                "final_gain": energy_gain
            },
            "cost_analysis": cost_analysis,
            "justification": self._generate_justification(
                "dual_axis", energy_gain, viable, cost_analysis
            )
        }

    def _calculate_latitude_adjustment(self, latitude: float, tracker_type: str) -> float:
        """Calcula ajuste por latitud"""

        abs_lat = abs(latitude)

        if tracker_type == "single_axis":
            if abs_lat <= 20:
                return 1.2   # +20% en latitudes bajas
            elif abs_lat <= 35:
                return 1.1   # +10% en latitudes medias
            elif abs_lat <= 50:
                return 1.0   # Sin ajuste
            else:
                return 0.9   # -10% en latitudes altas

        else:  # dual_axis
            if abs_lat <= 20:
                return 1.15  # +15% en latitudes bajas
            elif abs_lat <= 35:
                return 1.05  # +5% en latitudes medias
            else:
                return 0.95  # -5% en latitudes altas

    def _calculate_environmental_adjustment(self, climate: Dict[str, Any]) -> float:
        """Calcula ajuste por condiciones ambientales"""

        adjustment = 1.0

        # Factor viento
        wind_level = climate.get("wind_level", "medium")
        adjustment *= self.environmental_factors["wind_resistance"].get(wind_level, 0.95)

        # Factor polvo/dust
        dust_level = climate.get("dust_level", "medium")
        adjustment *= self.environmental_factors["dust_accumulation"].get(dust_level, 0.92)

        # Factor acceso para mantenimiento
        access_level = climate.get("maintenance_access", "good")
        adjustment *= self.environmental_factors["maintenance_access"].get(access_level, 1.0)

        return adjustment

    def _analyze_costs(
        self,
        config: Dict[str, Any],
        budget: Optional[float],
        energy_gain: float
    ) -> Dict[str, Any]:
        """Analiza aspectos economicos del tracker"""

        cost_increase = config["cost_increase"]
        maintenance_factor = config["maintenance_factor"]

        # Calcular ROI aproximado
        payback_years = cost_increase / (energy_gain * 10)  # Estimacion simple

        # Evaluar si el costo es aceptable
        acceptable_cost = True
        if budget:
            # Si el aumento de costo supera el 30% del presupuesto total
            if (cost_increase / 100) > 0.3:
                acceptable_cost = False

        return {
            "cost_increase_percent": cost_increase,
            "maintenance_factor": maintenance_factor,
            "estimated_payback_years": round(payback_years, 1),
            "acceptable_cost": acceptable_cost,
            "annual_maintenance_cost_increase": round((maintenance_factor - 1) * 100, 1)
        }

    def _check_technical_feasibility(self, climate: Dict[str, Any], tracker_type: str) -> bool:
        """Verifica viabilidad tecnica"""

        # Restricciones por condiciones climaticas extremas
        if climate.get("extreme_weather", False):
            return False

        # Trackers duales mas sensibles al viento
        if tracker_type == "dual_axis" and climate.get("wind_level") == "high":
            return False

        # Verificar acceso para mantenimiento
        if climate.get("maintenance_access") == "poor":
            return False

        return True

    def _determine_recommendation(
        self,
        single_axis: Dict[str, Any],
        dual_axis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Determina recomendacion final"""

        # Si ambos son viables, recomendar el mas eficiente
        if dual_axis["viable"] and dual_axis["energy_gain_percent"] >= 25:
            return {
                "type": "dual_axis",
                "justification": f"Tracker dual-eje recomendado: {dual_axis['energy_gain_percent']}% ganancia justifica inversion",
                "meets_threshold": True
            }

        elif single_axis["viable"] and single_axis["energy_gain_percent"] >= 15:
            return {
                "type": "single_axis",
                "justification": f"Tracker eje-simple recomendado: {single_axis['energy_gain_percent']}% ganancia supera umbral 15%",
                "meets_threshold": True
            }

        else:
            return {
                "type": "fixed",
                "justification": "Sistema fijo recomendado: trackers no superan umbral 15% o no son costo-efectivos",
                "meets_threshold": False
            }

    def _perform_economic_analysis(
        self,
        single_axis: Dict[str, Any],
        dual_axis: Dict[str, Any],
        economic_params: Optional[Dict[str, Any]],
        project_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Realiza analisis economico detallado"""

        # Parametros por defecto
        electricity_rate = 0.12  # USD/kWh
        if economic_params:
            electricity_rate = economic_params.get("electricity_rate", electricity_rate)

        system_size_kwp = project_data.get("system_size_kwp", 5.0)
        annual_generation = system_size_kwp * 1500  # kWh estimados por ano

        analyses = {}

        for tracker_data in [single_axis, dual_axis]:
            if tracker_data["viable"]:
                # Calcular ahorros anuales
                additional_generation = annual_generation * (tracker_data["energy_gain_percent"] / 100)
                annual_savings = additional_generation * electricity_rate

                # Calcular inversion adicional estimada
                base_system_cost = system_size_kwp * 1000  # USD por kWp
                additional_investment = base_system_cost * (tracker_data["cost_increase_percent"] / 100)

                # ROI simple
                payback_years = additional_investment / annual_savings if annual_savings > 0 else float('inf')

                analyses[tracker_data["type"]] = {
                    "additional_investment_usd": round(additional_investment),
                    "annual_additional_generation_kwh": round(additional_generation),
                    "annual_savings_usd": round(annual_savings),
                    "simple_payback_years": round(payback_years, 1),
                    "net_present_value_10y": round(annual_savings * 8.0 - additional_investment)  # NPV simplificado
                }

        return analyses

    def _analyze_site_factors(self, latitude: float, climate: Dict[str, Any]) -> Dict[str, Any]:
        """Analiza factores especificos del sitio"""

        return {
            "latitude_zone": self._classify_latitude_zone(latitude),
            "solar_tracking_benefit": self._assess_solar_benefit(latitude),
            "weather_challenges": self._identify_weather_challenges(climate),
            "maintenance_requirements": self._assess_maintenance_needs(climate)
        }

    def _classify_latitude_zone(self, latitude: float) -> str:
        """Clasifica zona por latitud"""
        abs_lat = abs(latitude)
        if abs_lat <= 15:
            return "ecuatorial"
        elif abs_lat <= 30:
            return "tropical"
        elif abs_lat <= 45:
            return "templada"
        else:
            return "polar"

    def _assess_solar_benefit(self, latitude: float) -> str:
        """Evalua beneficio potencial de tracking"""
        abs_lat = abs(latitude)
        if abs_lat <= 25:
            return "alto - sol con gran variacion diaria"
        elif abs_lat <= 40:
            return "moderado - variacion estacional significativa"
        else:
            return "limitado - angulo solar menos variable"

    def _identify_weather_challenges(self, climate: Dict[str, Any]) -> List[str]:
        """Identifica desafios climaticos"""
        challenges = []

        if climate.get("wind_level") == "high":
            challenges.append("Vientos fuertes - requiere refuerzo estructural")

        if climate.get("dust_level") == "high":
            challenges.append("Polvo elevado - aumenta necesidad de limpieza")

        if climate.get("extreme_weather"):
            challenges.append("Clima extremo - puede requerir modo de proteccion")

        return challenges

    def _assess_maintenance_needs(self, climate: Dict[str, Any]) -> Dict[str, Any]:
        """Evalua necesidades de mantenimiento"""

        base_maintenance = "trimestral"

        if climate.get("dust_level") == "high":
            base_maintenance = "mensual"
        elif climate.get("wind_level") == "high":
            base_maintenance = "bimensual"

        return {
            "frequency": base_maintenance,
            "specialization_required": True,
            "estimated_annual_cost_factor": 1.5  # 50% mas que sistema fijo
        }

    def _get_maintenance_recommendations(self, tracker_type: str) -> List[str]:
        """Obtiene recomendaciones de mantenimiento"""

        if tracker_type == "fixed":
            return [
                "Mantenimiento estandar de sistema fijo",
                "Limpieza de paneles segun condiciones ambientales"
            ]

        elif tracker_type == "single_axis":
            return [
                "Inspeccion trimestral de mecanismos de tracking",
                "Lubricacion de componentes moviles",
                "Verificacion de sensores solares",
                "Calibracion anual del sistema de control"
            ]

        else:  # dual_axis
            return [
                "Inspeccion mensual de ambos ejes de movimiento",
                "Mantenimiento especializado de sistemas complejos",
                "Verificacion de multiples sensores y actuadores",
                "Calibracion semestral de sistema de control",
                "Revision de protocolos de proteccion climatica"
            ]

    def _generate_justification(
        self,
        tracker_type: str,
        energy_gain: float,
        viable: bool,
        cost_analysis: Dict[str, Any]
    ) -> str:
        """Genera justificacion tecnica"""

        if not viable:
            if energy_gain < 15:
                return f"No viable: ganancia {energy_gain:.1f}% no supera umbral minimo 15%"
            else:
                return f"No viable: factores economicos o tecnicos no favorables pese a {energy_gain:.1f}% ganancia"

        payback = cost_analysis["estimated_payback_years"]
        return f"Viable: {energy_gain:.1f}% ganancia supera umbral, payback estimado {payback} anos"