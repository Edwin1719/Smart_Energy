# -*- coding: utf-8 -*-
"""
Solar Resource Tool - Herramienta para consulta de datos de irradiacion solar
Integra con APIs como PVGIS, NREL para datos precisos de recurso solar
"""

import requests
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass

# Importar ToolResponse de AgentScope
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


@dataclass
class SolarResourceData:
    """Estructura de datos para recurso solar"""
    latitude: float
    longitude: float
    monthly_irradiance: list
    annual_average: float
    peak_sun_hours: float
    data_source: str


class SolarResourceTool:
    """
    Herramienta para consulta de datos de irradiacion solar usando APIs publicas
    """

    def __init__(self):
        self.pvgis_base_url = "https://re.jrc.ec.europa.eu/api/v5_3/MRcalc"
        self.nasa_power_url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
        self.fallback_data = self._load_fallback_data()

    def get_solar_data(
        self,
        latitude: float,
        longitude: float,
        country: str = "",
        year: Optional[int] = None
    ) -> ToolResponse:
        """
        Obtiene datos de irradiacion solar para ubicacion especifica

        Args:
            latitude: Latitud en grados decimales
            longitude: Longitud en grados decimales
            country: Pais para validaciones adicionales
            year: Ano especifico (opcional, usa promedio historico si no se especifica)

        Returns:
            Diccionario con datos de irradiacion solar
        """
        try:
            # Intentar obtener datos de PVGIS primero
            pvgis_data = self._query_pvgis(latitude, longitude, year)
            if pvgis_data:
                return ToolResponse(
                    content=[TextBlock(type="text", text=json.dumps(pvgis_data))],
                    metadata=pvgis_data
                )

            # Si PVGIS falla, intentar NASA POWER
            nasa_data = self._query_nasa_power(latitude, longitude, year)
            if nasa_data:
                return ToolResponse(
                    content=[TextBlock(type="text", text=json.dumps(nasa_data))],
                    metadata=nasa_data
                )

            # Si ambas APIs fallan, usar datos de respaldo
            fallback_data = self._get_fallback_data(latitude, longitude, country)
            return ToolResponse(
                content=[TextBlock(type="text", text=json.dumps(fallback_data))],
                metadata=fallback_data
            )

        except Exception as e:
            print(f"Error obteniendo datos solares: {e}")
            fallback_data = self._get_fallback_data(latitude, longitude, country)
            return ToolResponse(
                content=[TextBlock(type="text", text=json.dumps(fallback_data))],
                metadata=fallback_data
            )

    def _query_pvgis(
        self,
        latitude: float,
        longitude: float,
        year: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Consulta la API de PVGIS para datos de irradiacion
        """
        try:
            params = {
                'lat': latitude,
                'lon': longitude,
                'horirrad': 1,  # Radiation on horizontal plane
                'outputformat': 'json'
            }

            response = requests.get(self.pvgis_base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            # MRcalc retorna datos tabulares directamente
            if 'outputs' in data:
                # Procesar datos de irradiacion mensual
                monthly_data = data['outputs'].get('monthly_radiation', [])
                if not monthly_data:
                    # Si no hay datos mensuales, usar datos anuales
                    monthly_data = data['outputs'].get('monthly', [])

                # Extraer valores de irradiacion horizontal (convertir de mensual a diario)
                monthly_values = []
                daily_values = []
                days_in_month = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]  # Promedio con anos bisiestos

                for i, month_data in enumerate(monthly_data):
                    # Buscar el valor de irradiacion horizontal H(h) en kWh/m2/mes
                    irrad_monthly = month_data.get('H(h)', month_data.get('H(h)_m', 0))
                    monthly_values.append(irrad_monthly)

                    # Convertir a diario dividiendo por dias del mes
                    if i < len(days_in_month) and irrad_monthly > 0:
                        daily_irrad = irrad_monthly / days_in_month[i]
                        daily_values.append(daily_irrad)

                if daily_values:
                    annual_avg = sum(daily_values) / len(daily_values)
                else:
                    annual_avg = 5.0  # Valor por defecto

                return {
                    'irradiacion_mensual': monthly_values,
                    'irradiacion_promedio_anual': annual_avg,
                    'horas_pico_sol_promedio': annual_avg,
                    'variacion_estacional': {
                        'min': min(daily_values) if daily_values else 3.0,
                        'max': max(daily_values) if daily_values else 7.0
                    },
                    'factores_perdidas': {
                        'temperatura': 0.08,
                        'polvo_suciedad': 0.05,
                        'sombreado_nubes': 0.07,
                        'total_estimado': 0.20
                    },
                    'fuente_datos': 'PVGIS-SARAH3',
                    'coordenadas_consultadas': f"{latitude}, {longitude}",
                    'periodo_datos': '2005-2023',
                    'nivel_confianza': 'Alto (85-95%)',
                    'recomendaciones': self._generate_recommendations(
                        annual_avg, monthly_values, latitude
                    )
                }
            else:
                # Respuesta no tiene el formato esperado
                return None

        except Exception as e:
            print(f"Error consultando PVGIS: {e}")
            return None

    def _query_nasa_power(
        self,
        latitude: float,
        longitude: float,
        year: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Consulta la API de NASA POWER para datos de irradiacion solar
        """
        try:
            # Determinar rango de anos (actualizado para 2025)
            end_year = year or 2024
            start_year = year or 2021

            params = {
                'parameters': 'ALLSKY_SFC_SW_DWN,T2M_MAX,T2M_MIN',  # Radiacion + temperatura max/min
                'community': 'RE',  # Renewable Energy community
                'longitude': longitude,
                'latitude': latitude,
                'start': f"{start_year}0101",
                'end': f"{end_year}1231",
                'format': 'JSON'
            }

            response = requests.get(self.nasa_power_url, params=params, timeout=15)
            response.raise_for_status()

            data = response.json()

            if 'properties' in data and 'parameter' in data['properties']:
                # Extraer datos de irradiacion
                irradiance_data = data['properties']['parameter']['ALLSKY_SFC_SW_DWN']
                temp_max_data = data['properties']['parameter']['T2M_MAX']
                temp_min_data = data['properties']['parameter']['T2M_MIN']

                # Procesar datos mensuales
                monthly_irradiance = []
                monthly_temp_avg = []

                for month in range(1, 13):
                    month_irradiance = []
                    month_temps = []

                    # Procesar datos por ano y mes
                    for year in range(start_year, end_year + 1):
                        date_key = f"{year}{month:02d}"

                        if date_key in irradiance_data:
                            irrad_val = irradiance_data[date_key]
                            # Convertir de kWh/m2/dia
                            month_irradiance.append(round(irrad_val / 1000 * 24, 2))

                        if date_key in temp_max_data and date_key in temp_min_data:
                            # Temperatura promedio = (max + min) / 2
                            avg_temp = (temp_max_data[date_key] + temp_min_data[date_key]) / 2
                            month_temps.append(avg_temp)

                    # Promedio mensual
                    if month_irradiance:
                        monthly_irradiance.append(round(sum(month_irradiance) / len(month_irradiance), 2))
                    else:
                        monthly_irradiance.append(4.5)  # Valor por defecto

                    if month_temps:
                        monthly_temp_avg.append(round(sum(month_temps) / len(month_temps), 1))
                    else:
                        monthly_temp_avg.append(25.0)  # Valor por defecto

                annual_avg = sum(monthly_irradiance) / 12
                annual_temp_avg = sum(monthly_temp_avg) / 12

                return {
                    'irradiacion_mensual': monthly_irradiance,
                    'irradiacion_promedio_anual': round(annual_avg, 2),
                    'horas_pico_sol_promedio': round(annual_avg, 2),
                    'variacion_estacional': {
                        'min': min(monthly_irradiance),
                        'max': max(monthly_irradiance)
                    },
                    'temperatura_promedio_anual': round(annual_temp_avg, 1),
                    'temperatura_mensual': monthly_temp_avg,
                    'factores_perdidas': {
                        'temperatura': 0.08,
                        'polvo_suciedad': 0.06,
                        'sombreado_nubes': 0.09,
                        'total_estimado': 0.23
                    },
                    'fuente_datos': 'NASA POWER',
                    'coordenadas_consultadas': f"{latitude}, {longitude}",
                    'periodo_datos': f"{start_year}-{end_year}",
                    'nivel_confianza': 'Alto (80-90%)',
                    'recomendaciones': self._generate_recommendations(
                        annual_avg, monthly_irradiance, latitude
                    )
                }

        except Exception as e:
            print(f"Error consultando NASA POWER: {e}")
            return None

    def _get_fallback_data(
        self,
        latitude: float,
        longitude: float,
        country: str
    ) -> Dict[str, Any]:
        """
        Proporciona datos de respaldo basados en ubicacion aproximada
        """
        # Determinar region climatica aproximada
        if abs(latitude) < 10:  # Zona ecuatorial
            base_irradiance = 5.5
        elif abs(latitude) < 25:  # Zona tropical
            base_irradiance = 5.0
        elif abs(latitude) < 35:  # Zona subtropical
            base_irradiance = 4.5
        elif abs(latitude) < 45:  # Zona templada
            base_irradiance = 4.0
        else:  # Zona polar
            base_irradiance = 3.0

        # Ajustes por pais especifico si disponible
        country_adjustments = {
            'Colombia': 0.3,  # Buen recurso solar
            'Chile': 0.5,     # Excelente recurso solar (especialmente norte)
            'Espana': 0.2,
            'Mexico': 0.4
        }

        adjustment = country_adjustments.get(country, 0.0)
        adjusted_irradiance = base_irradiance + adjustment

        # Generar variacion estacional tipica
        seasonal_variation = 0.3  # 30% variacion tipica
        min_irradiance = adjusted_irradiance * (1 - seasonal_variation / 2)
        max_irradiance = adjusted_irradiance * (1 + seasonal_variation / 2)

        # Generar datos mensuales sinteticos
        monthly_pattern = [0.85, 0.90, 1.00, 1.10, 1.15, 1.10,
                          1.05, 1.08, 1.02, 0.95, 0.88, 0.82]
        monthly_irradiance = [adjusted_irradiance * factor for factor in monthly_pattern]

        return {
            'irradiacion_mensual': [round(val, 2) for val in monthly_irradiance],
            'irradiacion_promedio_anual': round(adjusted_irradiance, 2),
            'horas_pico_sol_promedio': round(adjusted_irradiance, 2),
            'variacion_estacional': {
                'min': round(min_irradiance, 2),
                'max': round(max_irradiance, 2)
            },
            'factores_perdidas': {
                'temperatura': 0.10,
                'polvo_suciedad': 0.08,
                'sombreado_nubes': 0.12,
                'total_estimado': 0.30
            },
            'fuente_datos': 'Estimacion por zona climatica (APIs no disponibles)',
            'coordenadas_consultadas': f"{latitude}, {longitude}",
            'recomendaciones': self._generate_recommendations(
                adjusted_irradiance, monthly_irradiance, latitude
            ),
            'nota': 'Datos estimados - ALTA RECOMENDACION: validar con mediciones locales',
            'nivel_confianza': 'Bajo (60-70%)',
            'fuentes_intentadas': ['PVGIS-SARAH2', 'NASA POWER']
        }

    def _generate_recommendations(
        self,
        annual_irradiance: float,
        monthly_data: list,
        latitude: float
    ) -> list:
        """
        Genera recomendaciones basadas en los datos de irradiacion
        """
        recommendations = []

        # Evaluacion del recurso solar
        if annual_irradiance >= 5.0:
            recommendations.append("Excelente recurso solar - altamente recomendado para FV")
        elif annual_irradiance >= 4.0:
            recommendations.append("Buen recurso solar - proyecto viable")
        elif annual_irradiance >= 3.0:
            recommendations.append("Recurso solar moderado - evaluar viabilidad economica")
        else:
            recommendations.append("Recurso solar limitado - considerar otras alternativas")

        # Variacion estacional
        seasonal_ratio = max(monthly_data) / min(monthly_data)
        if seasonal_ratio > 1.5:
            recommendations.append("Alta variacion estacional - considerar sobredimensionado o baterias")
        elif seasonal_ratio > 1.3:
            recommendations.append("Variacion estacional moderada - ajustar diseno para mes critico")
        else:
            recommendations.append("Baja variacion estacional - diseno estandar apropiado")

        # Recomendaciones de orientacion
        if abs(latitude) < 15:
            recommendations.append("Zona ecuatorial - inclinacion 15 grados recomendada")
        else:
            recommendations.append(f"Inclinacion optima aproximada: {abs(latitude):.0f} grados")

        return recommendations

    def _load_fallback_data(self) -> Dict[str, Any]:
        """
        Carga datos de respaldo para ubicaciones comunes
        """
        return {
            # Datos simplificados para ciudades de ejemplo
            'colombia': {
                'bogota': {'lat': 4.6, 'lon': -74.1, 'irradiance': 4.2},
                'medellin': {'lat': 6.2, 'lon': -75.6, 'irradiance': 4.5},
                'cartagena': {'lat': 10.4, 'lon': -75.5, 'irradiance': 5.1},
                'tunja': {'lat': 5.537, 'lon': -73.367, 'irradiance': 4.3}
            },
            'chile': {
                'santiago': {'lat': -33.45, 'lon': -70.65, 'irradiance': 4.8},
                'antofagasta': {'lat': -23.65, 'lon': -70.4, 'irradiance': 7.2},
                'valparaiso': {'lat': -33.05, 'lon': -71.6, 'irradiance': 4.5}
            }
        }


def create_solar_resource_tool() -> SolarResourceTool:
    """Factory function para crear la herramienta"""
    return SolarResourceTool()