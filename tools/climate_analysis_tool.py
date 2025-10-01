# -*- coding: utf-8 -*-
"""
Climate Analysis Tool - Analisis de condiciones climaticas para sistemas fotovoltaicos
Calcula factores de perdidas ambientales y riesgos climaticos especificos por region
"""

import math
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

# Importar ToolResponse de AgentScope
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


@dataclass
class ClimateData:
    """Estructura para datos climaticos"""
    temperature_avg: float
    humidity_avg: float
    dust_level: str
    precipitation_mm: float
    wind_speed_avg: float
    climate_type: str


class ClimateAnalysisTool:
    """
    Herramienta especializada para analisis de factores climaticos que afectan
    sistemas fotovoltaicos. Calcula perdidas por temperatura, polvo, humedad
    y otros factores ambientales especificos por region.
    """

    def __init__(self):
        # Base de datos climatica por pais/region
        self.climate_database = {
            "Colombia": {
                "temperature_avg": 24.0,
                "humidity_avg": 78.0,
                "dust_level": "medium",
                "precipitation_mm": 1800.0,
                "wind_speed_avg": 2.1,
                "climate_type": "tropical",
                "altitude_factor": 1.15,  # Factor de altitud promedio
                "seasonal_risks": ["temporada_lluvias", "alta_humedad", "nubosidad_variable"]
            },
            "Chile": {
                "temperature_avg": 16.0,
                "humidity_avg": 65.0,
                "dust_level": "high",  # Desierto de Atacama
                "precipitation_mm": 350.0,
                "wind_speed_avg": 3.2,
                "climate_type": "arid_temperate",
                "altitude_factor": 1.20,  # Altitud promedio alta
                "seasonal_risks": ["polvo_extremo", "sequias", "vientos_fuertes"]
            },
            "Mexico": {
                "temperature_avg": 21.0,
                "humidity_avg": 60.0,
                "dust_level": "high",
                "precipitation_mm": 760.0,
                "wind_speed_avg": 2.8,
                "climate_type": "semi_arid",
                "altitude_factor": 1.10,
                "seasonal_risks": ["tormentas_polvo", "huracanes_costeros", "alta_radiacion_uv"]
            },
            "Brasil": {
                "temperature_avg": 25.0,
                "humidity_avg": 80.0,
                "dust_level": "low",
                "precipitation_mm": 1400.0,
                "wind_speed_avg": 2.5,
                "climate_type": "tropical_humid",
                "altitude_factor": 1.05,
                "seasonal_risks": ["humedad_extrema", "lluvias_intensas", "corrosion_acelerada"]
            },
            "default": {
                "temperature_avg": 20.0,
                "humidity_avg": 60.0,
                "dust_level": "medium",
                "precipitation_mm": 800.0,
                "wind_speed_avg": 2.5,
                "climate_type": "temperate",
                "altitude_factor": 1.0,
                "seasonal_risks": ["variacion_estacional"]
            }
        }

        # Coeficientes tecnicos para calculo de perdidas
        self.loss_coefficients = {
            "temperature": {
                "silicon_temp_coeff": -0.0045,  # -0.45%/ gradosC para silicio cristalino
                "reference_temp": 25.0,         # Temperatura de referencia STC
                "operating_temp_factor": 1.25   # Factor de temperatura de operacion
            },
            "dust_soiling": {
                "low": 0.02,      # 2% perdida por polvo en zonas limpias
                "medium": 0.04,   # 4% perdida por polvo en zonas moderadas
                "high": 0.08,     # 8% perdida por polvo en zonas aridas
                "extreme": 0.12   # 12% perdida por polvo en desiertos
            },
            "humidity_corrosion": {
                "low": 0.005,     # 0.5% perdida por corrosion en clima seco
                "medium": 0.015,  # 1.5% perdida por corrosion en clima moderado
                "high": 0.025     # 2.5% perdida por corrosion en clima humedo
            },
            "shading_clouds": {
                "clear": 0.05,     # 5% perdida por nubosidad en clima arido
                "moderate": 0.10,  # 10% perdida por nubosidad en clima templado
                "cloudy": 0.18     # 18% perdida por nubosidad en clima humedo
            }
        }

    def analyze_climate(
        self,
        latitude: float,
        longitude: float,
        country: str = "default",
        altitude: Optional[float] = None
    ) -> ToolResponse:
        """
        Analiza condiciones climaticas y calcula factores de perdida especificos

        Args:
            latitude: Latitud de la ubicacion
            longitude: Longitud de la ubicacion
            country: Pais para obtener datos climaticos especificos
            altitude: Altitud en metros (opcional)

        Returns:
            ToolResponse con datos climaticos y factores de perdida calculados
        """
        try:
            # Obtener datos climaticos base del pais
            climate_base = self.climate_database.get(country, self.climate_database["default"])

            # Ajustar por latitud
            adjusted_climate = self._adjust_for_latitude(climate_base, latitude)

            # Ajustar por altitud si se proporciona
            if altitude:
                adjusted_climate = self._adjust_for_altitude(adjusted_climate, altitude)

            # Calcular factores de perdida
            loss_factors = self._calculate_loss_factors(adjusted_climate)

            # Identificar riesgos climaticos
            climate_risks = self._identify_climate_risks(adjusted_climate, country, latitude)

            # Generar recomendaciones
            recommendations = self._generate_climate_recommendations(adjusted_climate, loss_factors)

            result_data = {
                "temperatura_ambiente_promedio": round(adjusted_climate["temperature_avg"], 1),
                "humedad_relativa_promedio": round(adjusted_climate["humidity_avg"], 1),
                "nivel_polvo": adjusted_climate["dust_level"],
                "precipitacion_anual_mm": adjusted_climate["precipitation_mm"],
                "velocidad_viento_promedio": adjusted_climate["wind_speed_avg"],
                "tipo_clima": adjusted_climate["climate_type"],

                # Factores de perdida calculados
                "factores_perdidas": {
                    "temperatura": loss_factors["temperature_loss"],
                    "polvo_suciedad": loss_factors["dust_loss"],
                    "humedad_corrosion": loss_factors["humidity_loss"],
                    "sombreado_nubes": loss_factors["cloud_shading_loss"],
                    "total_estimado": loss_factors["total_loss"]
                },

                # Analisis de riesgos
                "riesgos_climaticos": climate_risks,
                "severidad_riesgos": self._assess_risk_severity(climate_risks),

                # Recomendaciones tecnicas
                "recomendaciones_clima": recommendations,

                # Metadatos
                "metodo_calculo": "Analisis climatico basado en coordenadas geograficas",
                "nivel_confianza": "Alto" if country != "default" else "Medio",
                "fuente_datos": f"Base climatica regional - {country}"
            }

            return ToolResponse(
                content=[TextBlock(type="text", text=json.dumps(result_data))],
                metadata=result_data
            )

        except Exception as e:
            # Fallback robusto en caso de error
            fallback_data = self._get_emergency_climate_data(latitude, longitude, str(e))
            return ToolResponse(
                content=[TextBlock(type="text", text=json.dumps(fallback_data))],
                metadata=fallback_data
            )

    def _adjust_for_latitude(self, climate_base: Dict[str, Any], latitude: float) -> Dict[str, Any]:
        """
        Ajusta datos climaticos segun la latitud
        """
        adjusted = climate_base.copy()

        # Ajuste de temperatura por latitud (mas frio en latitudes altas)
        lat_abs = abs(latitude)
        temp_adjustment = -lat_abs * 0.6 / 90.0 * 15  # Maximo -15 gradosC en los polos
        adjusted["temperature_avg"] = max(0, climate_base["temperature_avg"] + temp_adjustment)

        # Ajuste de humedad (mas seco en latitudes extremas generalmente)
        if lat_abs > 60:
            adjusted["humidity_avg"] = climate_base["humidity_avg"] * 0.8
        elif lat_abs > 30:
            adjusted["humidity_avg"] = climate_base["humidity_avg"] * 0.9

        return adjusted

    def _adjust_for_altitude(self, climate_data: Dict[str, Any], altitude: float) -> Dict[str, Any]:
        """
        Ajusta datos climaticos por altitud
        """
        adjusted = climate_data.copy()

        # Ajuste de temperatura: -6.5 gradosC por cada 1000m de altitud
        temp_adjustment = -altitude * 0.0065
        adjusted["temperature_avg"] = max(-20, climate_data["temperature_avg"] + temp_adjustment)

        # Ajuste de humedad (menor a mayor altitud)
        humidity_factor = max(0.6, 1.0 - altitude * 0.00015)
        adjusted["humidity_avg"] = climate_data["humidity_avg"] * humidity_factor

        # Ajuste de velocidad del viento (mayor a mayor altitud)
        wind_factor = 1.0 + altitude * 0.0001
        adjusted["wind_speed_avg"] = climate_data["wind_speed_avg"] * wind_factor

        return adjusted

    def _calculate_loss_factors(self, climate_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Calcula factores de perdida especificos basados en datos climaticos
        """
        # 1. Perdidas por temperatura
        temp_avg = climate_data["temperature_avg"]
        operating_temp = temp_avg + 25  # Temperatura de operacion de paneles (~25 gradosC sobre ambiente)
        temp_coeff = self.loss_coefficients["temperature"]["silicon_temp_coeff"]
        ref_temp = self.loss_coefficients["temperature"]["reference_temp"]

        temperature_loss = abs((operating_temp - ref_temp) * temp_coeff)

        # 2. Perdidas por polvo/suciedad
        dust_level = climate_data["dust_level"]
        dust_loss = self.loss_coefficients["dust_soiling"].get(dust_level, 0.04)

        # 3. Perdidas por humedad/corrosion
        humidity = climate_data["humidity_avg"]
        if humidity > 75:
            humidity_loss = self.loss_coefficients["humidity_corrosion"]["high"]
        elif humidity > 60:
            humidity_loss = self.loss_coefficients["humidity_corrosion"]["medium"]
        else:
            humidity_loss = self.loss_coefficients["humidity_corrosion"]["low"]

        # 4. Perdidas por sombreado de nubes
        climate_type = climate_data["climate_type"]
        if "arid" in climate_type or "desert" in climate_type:
            cloud_shading_loss = self.loss_coefficients["shading_clouds"]["clear"]
        elif "humid" in climate_type or "tropical" in climate_type:
            cloud_shading_loss = self.loss_coefficients["shading_clouds"]["cloudy"]
        else:
            cloud_shading_loss = self.loss_coefficients["shading_clouds"]["moderate"]

        # Total (no es suma directa, hay interacciones)
        total_loss = 1 - ((1 - temperature_loss) * (1 - dust_loss) *
                         (1 - humidity_loss) * (1 - cloud_shading_loss))

        return {
            "temperature_loss": round(temperature_loss, 4),
            "dust_loss": round(dust_loss, 4),
            "humidity_loss": round(humidity_loss, 4),
            "cloud_shading_loss": round(cloud_shading_loss, 4),
            "total_loss": round(total_loss, 4)
        }

    def _identify_climate_risks(
        self,
        climate_data: Dict[str, Any],
        country: str,
        latitude: float
    ) -> List[str]:
        """
        Identifica riesgos climaticos especificos
        """
        risks = []

        # Riesgos base del pais
        country_data = self.climate_database.get(country, self.climate_database["default"])
        risks.extend(country_data["seasonal_risks"])

        # Riesgos por temperatura
        temp = climate_data["temperature_avg"]
        if temp > 35:
            risks.append("temperatura_extrema_alta")
        elif temp < 5:
            risks.append("riesgo_congelacion")

        # Riesgos por humedad
        humidity = climate_data["humidity_avg"]
        if humidity > 80:
            risks.append("corrosion_acelerada")
        elif humidity < 20:
            risks.append("acumulacion_polvo_estatico")

        # Riesgos por latitud
        if abs(latitude) > 50:
            risks.append("angulo_solar_bajo_invierno")
        elif abs(latitude) < 10:
            risks.append("radiacion_uv_intensa")

        return list(set(risks))  # Eliminar duplicados

    def _generate_climate_recommendations(
        self,
        climate_data: Dict[str, Any],
        loss_factors: Dict[str, float]
    ) -> List[str]:
        """
        Genera recomendaciones tecnicas basadas en analisis climatico
        """
        recommendations = []

        # Recomendaciones por temperatura
        if loss_factors["temperature_loss"] > 0.15:
            recommendations.append("Considerar paneles con mejor coeficiente termico")
            recommendations.append("Implementar ventilacion forzada en montaje")

        # Recomendaciones por polvo
        if loss_factors["dust_loss"] > 0.06:
            recommendations.append("Sistema de limpieza automatica requerido")
            recommendations.append("Inspecciones de limpieza semanales")
        elif loss_factors["dust_loss"] > 0.03:
            recommendations.append("Limpieza mensual de paneles recomendada")

        # Recomendaciones por humedad
        if loss_factors["humidity_loss"] > 0.02:
            recommendations.append("Usar componentes con proteccion IP65 o superior")
            recommendations.append("Inspeccion anual de conexiones por corrosion")

        # Recomendaciones por nubosidad
        if loss_factors["cloud_shading_loss"] > 0.15:
            recommendations.append("Considerar sobredimensionado del 20% por nubosidad")
            recommendations.append("Optimizadores de potencia por panel recomendados")

        # Recomendacion general
        if loss_factors["total_loss"] > 0.25:
            recommendations.append("Perdidas ambientales altas - revisar viabilidad tecnica")

        return recommendations

    def _assess_risk_severity(self, risks: List[str]) -> str:
        """
        Evalua la severidad general de los riesgos climaticos
        """
        high_severity_risks = [
            "temperatura_extrema_alta", "corrosion_acelerada",
            "polvo_extremo", "huracanes_costeros"
        ]

        medium_severity_risks = [
            "temporada_lluvias", "alta_humedad", "tormentas_polvo",
            "vientos_fuertes", "radiacion_uv_intensa"
        ]

        high_count = sum(1 for risk in risks if risk in high_severity_risks)
        medium_count = sum(1 for risk in risks if risk in medium_severity_risks)

        if high_count >= 2 or len(risks) > 6:
            return "Alta"
        elif high_count >= 1 or medium_count >= 3:
            return "Media"
        else:
            return "Baja"

    def _get_emergency_climate_data(self, latitude: float, longitude: float, error: str) -> Dict[str, Any]:
        """
        Datos climaticos de emergencia en caso de error
        """
        # Estimacion basica solo por latitud
        lat_abs = abs(latitude)

        if lat_abs < 23.5:  # Tropical
            temp_base = 26
            humidity_base = 75
            climate_type = "tropical"
        elif lat_abs < 35:  # Subtropical
            temp_base = 22
            humidity_base = 65
            climate_type = "subtropical"
        else:  # Templado
            temp_base = 18
            humidity_base = 60
            climate_type = "temperate"

        return {
            "temperatura_ambiente_promedio": temp_base,
            "humedad_relativa_promedio": humidity_base,
            "nivel_polvo": "medium",
            "precipitacion_anual_mm": 800.0,
            "velocidad_viento_promedio": 2.5,
            "tipo_clima": climate_type,

            "factores_perdidas": {
                "temperatura": 0.10,
                "polvo_suciedad": 0.04,
                "humedad_corrosion": 0.015,
                "sombreado_nubes": 0.10,
                "total_estimado": 0.23
            },

            "riesgos_climaticos": ["datos_limitados", "validacion_requerida"],
            "severidad_riesgos": "Media",
            "recomendaciones_clima": [
                "CRITICO: Error en analisis climatico - validar condiciones locales",
                "Obtener datos meteorologicos historicos de la zona",
                "Considerar estudio climatico especifico del sitio"
            ],

            "metodo_calculo": "Estimacion de emergencia por latitud",
            "nivel_confianza": "Muy Bajo",
            "fuente_datos": f"Fallback geografico - Error: {error}",
            "error_original": error
        }