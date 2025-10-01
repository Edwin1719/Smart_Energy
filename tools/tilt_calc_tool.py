# -*- coding: utf-8 -*-
"""
Tilt Calculation Tool - Herramienta para calcular inclinacion optima de paneles solares
Incluye algoritmos de optimizacion basados en latitud, estacionalidad y objetivos especificos
"""

import math
import json
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass

# Importar ToolResponse de AgentScope
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


@dataclass
class TiltResult:
    """Resultado del calculo de inclinacion optima"""
    optimal_tilt_degrees: float
    optimal_azimuth_degrees: float
    annual_optimization: bool
    seasonal_variations: Dict[str, float]
    energy_gain_percentage: float
    justification: str


class TiltCalculationTool:
    """
    Herramienta para calcular la inclinacion optima de paneles solares
    basada en latitud, objetivos estacionales y condiciones especificas
    """

    def __init__(self):
        # Constantes de optimizacion
        self.seasonal_adjustments = {
            "winter": 15,    # Grados adicionales para invierno
            "summer": -15,   # Grados menos para verano
            "annual": 0      # Sin ajuste para optimizacion anual
        }

        # Factores de correccion por latitud extrema
        self.latitude_corrections = {
            "equatorial": (0, 15),      # 0-15 grados latitud
            "tropical": (15, 23.5),     # 15-23.5 grados latitud
            "subtropical": (23.5, 35),  # 23.5-35 grados latitud
            "temperate": (35, 50),      # 35-50 grados latitud
            "subpolar": (50, 66.5),     # 50-66.5 grados latitud
            "polar": (66.5, 90)         # 66.5-90 grados latitud
        }

    def calculate_optimal_tilt(
        self,
        latitude: float,
        optimization_target: str = "annual",
        consider_tracker: bool = True,
        local_constraints: Optional[Dict[str, Any]] = None
    ) -> ToolResponse:
        """
        Calcula inclinacion optima para paneles solares

        Args:
            latitude: Latitud del sitio en grados
            optimization_target: "annual", "winter", "summer"
            consider_tracker: Si evaluar sistemas de tracking
            local_constraints: Restricciones locales (viento, nieve, etc.)

        Returns:
            Diccionario con resultados de optimizacion completos
        """

        # Calcular inclinacion base segun latitud
        base_tilt = self._calculate_base_tilt(latitude)

        # Aplicar ajustes estacionales
        optimal_tilt = self._apply_seasonal_adjustment(base_tilt, optimization_target)

        # Calcular azimuth optimo
        optimal_azimuth = self._calculate_optimal_azimuth(latitude)

        # Aplicar correcciones por condiciones locales
        if local_constraints:
            optimal_tilt = self._apply_local_corrections(
                optimal_tilt, local_constraints
            )

        # Calcular variaciones estacionales
        seasonal_tilts = self._calculate_seasonal_variations(base_tilt)

        # Estimar ganancia energetica
        energy_gain = self._estimate_energy_gain(
            latitude, optimal_tilt, optimization_target
        )

        # Evaluacion de tracker si solicitado
        tracker_evaluation = None
        if consider_tracker:
            tracker_evaluation = self._evaluate_tracker_potential(
                latitude, optimal_tilt, local_constraints
            )

        # Generar justificacion tecnica
        justification = self._generate_justification(
            latitude, optimal_tilt, optimization_target, energy_gain
        )

        result = {
            "optimal_configuration": {
                "tilt_degrees": round(optimal_tilt, 1),
                "azimuth_degrees": round(optimal_azimuth, 1),
                "optimization_target": optimization_target
            },
            "performance_analysis": {
                "expected_energy_gain_percent": round(energy_gain, 2),
                "seasonal_variations": seasonal_tilts,
                "latitude_zone": self._classify_latitude_zone(latitude)
            },
            "technical_details": {
                "base_tilt_calculation": round(base_tilt, 1),
                "seasonal_adjustment": round(optimal_tilt - base_tilt, 1),
                "hemisphere": "north" if latitude >= 0 else "south",
                "justification": justification
            }
        }

        if tracker_evaluation:
            result["tracker_evaluation"] = tracker_evaluation

        return ToolResponse(
            content=[TextBlock(type="text", text=json.dumps(result))],
            metadata=result
        )

    def _calculate_base_tilt(self, latitude: float) -> float:
        """Calcula inclinacion base segun latitud"""

        abs_latitude = abs(latitude)

        # Reglas basicas por zona climatica
        if abs_latitude <= 15:  # Zona ecuatorial
            return 15  # Minimo para autolimpieza y evitar acumulacion
        elif abs_latitude <= 23.5:  # Zona tropical
            return abs_latitude + 5  # Ligero incremento
        elif abs_latitude <= 40:  # Zona templada
            return abs_latitude  # Aproximadamente igual a latitud
        elif abs_latitude <= 60:  # Zona subpolar
            return abs_latitude - 5  # Ligera reduccion
        else:  # Zona polar
            return 60  # Maximo practico

    def _apply_seasonal_adjustment(
        self,
        base_tilt: float,
        optimization_target: str
    ) -> float:
        """Aplica ajustes estacionales a la inclinacion base"""

        adjustment = self.seasonal_adjustments.get(optimization_target, 0)
        adjusted_tilt = base_tilt + adjustment

        # Limitar a rangos practicos
        return max(0, min(90, adjusted_tilt))

    def _calculate_optimal_azimuth(self, latitude: float) -> float:
        """Calcula azimuth optimo segun hemisferio"""

        if latitude >= 0:
            return 180  # Sur en hemisferio norte
        else:
            return 0    # Norte en hemisferio sur

    def _apply_local_corrections(
        self,
        tilt: float,
        constraints: Dict[str, Any]
    ) -> float:
        """Aplica correcciones por condiciones locales"""

        corrected_tilt = tilt

        # Correccion por viento extremo
        if constraints.get("high_wind", False):
            corrected_tilt = min(corrected_tilt, 30)  # Reducir para estabilidad

        # Correccion por carga de nieve
        if constraints.get("snow_load", False):
            corrected_tilt = max(corrected_tilt, 45)  # Aumentar para deslizamiento

        # Correccion por espacio limitado
        if constraints.get("space_limited", False):
            corrected_tilt = min(corrected_tilt, 25)  # Reducir para aprovechar espacio

        return corrected_tilt

    def _calculate_seasonal_variations(self, base_tilt: float) -> Dict[str, float]:
        """Calcula inclinaciones optimas por estacion"""

        return {
            "spring": round(base_tilt, 1),
            "summer": round(base_tilt - 15, 1),
            "autumn": round(base_tilt, 1),
            "winter": round(base_tilt + 15, 1)
        }

    def _estimate_energy_gain(
        self,
        latitude: float,
        optimal_tilt: float,
        optimization: str
    ) -> float:
        """Estima ganancia energetica vs instalacion horizontal"""

        abs_latitude = abs(latitude)

        # Factores base de ganancia por latitud
        if abs_latitude <= 15:
            base_gain = 5   # Poca ganancia en ecuador
        elif abs_latitude <= 30:
            base_gain = 12  # Ganancia moderada
        elif abs_latitude <= 45:
            base_gain = 18  # Ganancia significativa
        else:
            base_gain = 25  # Maxima ganancia en latitudes altas

        # Ajuste por optimizacion estacional
        seasonal_multiplier = {
            "annual": 1.0,
            "winter": 1.2,    # Mayor ganancia en invierno
            "summer": 0.8     # Menor ganancia en verano
        }

        multiplier = seasonal_multiplier.get(optimization, 1.0)
        estimated_gain = base_gain * multiplier

        return min(estimated_gain, 30)  # Maximo 30% de ganancia practica

    def _evaluate_tracker_potential(
        self,
        latitude: float,
        fixed_tilt: float,
        constraints: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Evalua potencial de sistemas de tracking"""

        abs_latitude = abs(latitude)

        # Ganancia estimada por tipo de tracker
        single_axis_gain = self._calculate_tracker_gain(abs_latitude, "single")
        dual_axis_gain = self._calculate_tracker_gain(abs_latitude, "dual")

        # Evaluar viabilidad segun restricciones
        viability = self._assess_tracker_viability(constraints)

        # Recomendacion
        recommendation = "none"
        if single_axis_gain > 15 and viability["single_axis"]:
            recommendation = "single_axis"
        elif dual_axis_gain > 25 and viability["dual_axis"]:
            recommendation = "dual_axis"

        return {
            "single_axis": {
                "energy_gain_percent": round(single_axis_gain, 1),
                "viable": viability["single_axis"],
                "estimated_cost_increase": 0.8  # +80% costo
            },
            "dual_axis": {
                "energy_gain_percent": round(dual_axis_gain, 1),
                "viable": viability["dual_axis"],
                "estimated_cost_increase": 1.5  # +150% costo
            },
            "recommendation": recommendation,
            "justification": self._generate_tracker_justification(
                recommendation, single_axis_gain, dual_axis_gain
            )
        }

    def _calculate_tracker_gain(self, abs_latitude: float, tracker_type: str) -> float:
        """Calcula ganancia estimada por tipo de tracker"""

        if tracker_type == "single":
            if abs_latitude <= 20:
                return 25  # Alta ganancia en latitudes bajas
            elif abs_latitude <= 40:
                return 20  # Ganancia moderada
            else:
                return 15  # Menor ganancia en latitudes altas

        elif tracker_type == "dual":
            if abs_latitude <= 20:
                return 35  # Maxima ganancia en latitudes bajas
            elif abs_latitude <= 40:
                return 30  # Ganancia alta
            else:
                return 25  # Ganancia moderada

        return 0

    def _assess_tracker_viability(
        self,
        constraints: Optional[Dict[str, Any]]
    ) -> Dict[str, bool]:
        """Evalua viabilidad tecnica de trackers"""

        if not constraints:
            return {"single_axis": True, "dual_axis": True}

        # Factores que afectan viabilidad
        high_wind = constraints.get("high_wind", False)
        extreme_weather = constraints.get("extreme_weather", False)
        maintenance_access = constraints.get("maintenance_access", True)

        single_viable = not (high_wind or extreme_weather) and maintenance_access
        dual_viable = single_viable and not constraints.get("budget_limited", False)

        return {"single_axis": single_viable, "dual_axis": dual_viable}

    def _classify_latitude_zone(self, latitude: float) -> str:
        """Clasifica zona climatica segun latitud"""

        abs_lat = abs(latitude)

        for zone, (min_lat, max_lat) in self.latitude_corrections.items():
            if min_lat <= abs_lat < max_lat:
                return zone

        return "polar"

    def _generate_justification(
        self,
        latitude: float,
        optimal_tilt: float,
        optimization: str,
        energy_gain: float
    ) -> str:
        """Genera justificacion tecnica de la configuracion"""

        zone = self._classify_latitude_zone(latitude)
        hemisphere = "norte" if latitude >= 0 else "sur"

        base_text = f"Configuracion optima para latitud {abs(latitude):.1f} grados ({zone}, hemisferio {hemisphere})"

        if optimization == "annual":
            opt_text = "maximizando produccion anual promedio"
        elif optimization == "winter":
            opt_text = "optimizando para meses de invierno"
        else:
            opt_text = "optimizando para meses de verano"

        gain_text = f"Ganancia estimada: {energy_gain:.1f}% vs instalacion horizontal"

        return f"{base_text}, {opt_text}. {gain_text}"

    def _generate_tracker_justification(
        self,
        recommendation: str,
        single_gain: float,
        dual_gain: float
    ) -> str:
        """Genera justificacion para recomendacion de tracker"""

        if recommendation == "single_axis":
            return f"Tracker 1-eje recomendado: {single_gain:.1f}% ganancia justifica inversion adicional"
        elif recommendation == "dual_axis":
            return f"Tracker 2-ejes recomendado: {dual_gain:.1f}% ganancia maxima disponible"
        else:
            return f"Instalacion fija recomendada: ganancia tracker insuficiente (<15%) para justificar costo adicional"

    # Funciones de conveniencia para compatibilidad
    def calculate_optimal_tilt_simple(
        self,
        latitude: float,
        season: str = "annual"
    ) -> float:
        """Funcion simple que retorna solo la inclinacion optima"""
        result = self.calculate_optimal_tilt(latitude, season)
        return result["optimal_configuration"]["tilt_degrees"]

    def calculate_optimal_azimuth_simple(self, latitude: float) -> float:
        """Funcion simple que retorna solo el azimuth optimo"""
        return self._calculate_optimal_azimuth(latitude)