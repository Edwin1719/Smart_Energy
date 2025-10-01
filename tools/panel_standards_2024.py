# -*- coding: utf-8 -*-
"""
Panel Technology Standards 2024
Basado en investigacion cientifica actualizada:
- Clean Energy Reviews 2024
- MDPI Sustainability Journal
- ScienceDirect Research
- IEC 61215:2021 Standards
"""

from typing import Dict, Any, List
from dataclasses import dataclass

@dataclass
class PanelTechnology:
    """Estructura de datos para tecnologia de paneles"""
    name: str
    efficiency_min: float
    efficiency_max: float
    temp_coefficient: float
    degradation_annual: float
    price_range_usd_wp: tuple
    optimal_conditions: List[str]
    advantages: List[str]
    disadvantages: List[str]
    market_status: str

class PanelStandards2024:
    """
    Estandares de paneles solares basados en investigacion cientifica 2024
    """

    def __init__(self):
        self.technologies = self._load_2024_standards()

    def _load_2024_standards(self) -> Dict[str, PanelTechnology]:
        """
        Carga estandares 2024 basados en fuentes cientificas verificadas
        """
        return {
            "monocristalino": PanelTechnology(
                name="Monocristalino (c-Si mono)",
                efficiency_min=22.0,
                efficiency_max=27.0,  # Record comercial: 24.1% (Maxeon Gen 7)
                temp_coefficient=-0.35,  # Promedio: -0.30 a -0.38%/ gradosC (N-type IBC: -0.30)
                degradation_annual=0.5,  # 0.5% anual despues del primer ano
                price_range_usd_wp=(0.45, 0.70),
                optimal_conditions=["high_efficiency_required", "space_limited", "temperate_climate"],
                advantages=[
                    "Maxima eficiencia comercial (hasta 27%)",
                    "Mejor coeficiente termico que policristalino",
                    "Tecnologia madura y confiable",
                    "Amplia disponibilidad global"
                ],
                disadvantages=[
                    "Mayor costo inicial por Wp",
                    "Proceso de manufactura mas energetico",
                    "Performance relativa baja en alta temperatura"
                ],
                market_status="Dominante en mercado premium"
            ),

            "policristalino": PanelTechnology(
                name="Policristalino (c-Si poly)",
                efficiency_min=16.0,
                efficiency_max=20.0,  # Maximo historico: 18% (ya no se fabrica)
                temp_coefficient=-0.40,  # -0.35 a -0.5%/ gradosC
                degradation_annual=0.6,
                price_range_usd_wp=(0.30, 0.45),
                optimal_conditions=["budget_limited", "large_space_available"],
                advantages=[
                    "Menor costo por Wp",
                    "Proceso de manufactura mas simple",
                    "Menor impacto ambiental en produccion"
                ],
                disadvantages=[
                    "Menor eficiencia (16-20% maximo)",
                    "Peor coeficiente termico",
                    "Ya no manufacturan marcas lideres",
                    "Tecnologia en declive"
                ],
                market_status="Descontinuado por fabricantes lideres"
            ),

            "pelicula_delgada": PanelTechnology(
                name="Pelicula Delgada (CdTe/CIGS)",
                efficiency_min=16.0,
                efficiency_max=18.0,  # CdTe comercial, record lab: 23.4%
                temp_coefficient=-0.25,  # MEJOR: -0.2 a -0.3%/ gradosC
                degradation_annual=0.4,  # Menor degradacion
                price_range_usd_wp=(0.35, 0.50),
                optimal_conditions=["hot_climate", "high_temperature", "large_installations"],
                advantages=[
                    "MEJOR coeficiente termico (-0.25%/ gradosC)",
                    "Excelente performance en alta temperatura",
                    "Menor degradacion anual",
                    "Tecnologia en desarrollo activo"
                ],
                disadvantages=[
                    "Menor eficiencia que c-Si",
                    "Mayor area requerida",
                    "Limitada disponibilidad comercial",
                    "Materiales toxicos (CdTe)"
                ],
                market_status="Nicho especializado para climas calientes"
            ),

            "bifacial": PanelTechnology(
                name="Bifacial (c-Si mono bifacial)",
                efficiency_min=20.0,
                efficiency_max=24.0,  # + ganancia bifacial
                temp_coefficient=-0.35,  # Similar a monocristalino
                degradation_annual=0.5,
                price_range_usd_wp=(0.50, 0.75),
                optimal_conditions=["reflective_surfaces", "elevated_mounting", "open_areas"],
                advantages=[
                    "Ganancia bifacial: +10-20% adicional",
                    "Mejor aprovechamiento de radiacion difusa",
                    "Excelente para instalaciones elevadas",
                    "Tecnologia en crecimiento"
                ],
                disadvantages=[
                    "Mayor costo inicial",
                    "Requiere condiciones especificas (reflectancia)",
                    "Instalacion mas compleja",
                    "Ganancia variable segun condiciones"
                ],
                market_status="Crecimiento acelerado, 30% del mercado 2024"
            ),

            "perovskite_tandem": PanelTechnology(
                name="Perovskite-Silicon Tandem",
                efficiency_min=24.0,
                efficiency_max=28.0,  # Oxford PV: 26.8% comercial
                temp_coefficient=-0.30,  # Estimado
                degradation_annual=1.0,  # Aun en desarrollo
                price_range_usd_wp=(0.80, 1.20),
                optimal_conditions=["research", "high_efficiency_premium"],
                advantages=[
                    "Record de eficiencia (hasta 28%)",
                    "Potencial de bajo costo futuro",
                    "Tecnologia revolucionaria"
                ],
                disadvantages=[
                    "Tecnologia emergente",
                    "Estabilidad a largo plazo no probada",
                    "Disponibilidad comercial limitada",
                    "Alto costo actual"
                ],
                market_status="Investigacion/Early Commercial (2024-2025)"
            )
        }

    def get_technology(self, tech_name: str) -> PanelTechnology:
        """Obtiene datos de una tecnologia especifica"""
        return self.technologies.get(tech_name)

    def get_optimal_technology(
        self,
        avg_temperature: float,
        budget_per_wp: float = None,
        space_constraint: bool = False,
        climate_type: str = "temperate"
    ) -> str:
        """
        Selecciona la tecnologia optima basada en condiciones especificas

        Args:
            avg_temperature: Temperatura promedio anual ( gradosC)
            budget_per_wp: Presupuesto por Wp (USD)
            space_constraint: Si el espacio es limitado
            climate_type: Tipo de clima ("hot", "temperate", "cold")

        Returns:
            Nombre de la tecnologia recomendada
        """

        # Analisis por temperatura (criterio principal)
        if avg_temperature > 30:
            # Climas muy calientes: priorizar coeficiente termico
            return "pelicula_delgada"  # -0.25%/ gradosC

        elif avg_temperature > 25:
            # Climas calientes: balance eficiencia/temperatura
            if budget_per_wp and budget_per_wp > 0.60:
                return "bifacial"  # Premium + ganancia bifacial
            else:
                return "monocristalino"  # Balance optimo

        else:
            # Climas templados: maximizar eficiencia
            if space_constraint:
                return "monocristalino"  # Maxima eficiencia/m2
            elif budget_per_wp and budget_per_wp < 0.40:
                return "policristalino"  # Economico (si disponible)
            else:
                return "monocristalino"  # Estandar recomendado

    def calculate_temperature_losses(
        self,
        technology: str,
        avg_temperature: float,
        reference_temp: float = 25.0
    ) -> float:
        """
        Calcula perdidas por temperatura para una tecnologia especifica

        Args:
            technology: Nombre de la tecnologia
            avg_temperature: Temperatura promedio de operacion
            reference_temp: Temperatura de referencia STC (25 gradosC)

        Returns:
            Factor de perdidas por temperatura (0-1)
        """
        tech_data = self.get_technology(technology)
        if not tech_data:
            return 0.10  # Perdida por defecto 10%

        temp_diff = avg_temperature - reference_temp
        if temp_diff <= 0:
            return 0.0  # Sin perdidas si esta por debajo de referencia

        # Perdidas = coeficiente_termico * diferencia_temperatura
        losses = abs(tech_data.temp_coefficient) / 100 * temp_diff
        return min(losses, 0.25)  # Maximo 25% de perdidas

    def get_all_technologies(self) -> List[str]:
        """Retorna lista de todas las tecnologias disponibles"""
        return list(self.technologies.keys())

    def get_technology_summary(self, tech_name: str) -> Dict[str, Any]:
        """Retorna resumen de una tecnologia en formato diccionario"""
        tech = self.get_technology(tech_name)
        if not tech:
            return {}

        return {
            "nombre": tech.name,
            "eficiencia_rango": [tech.efficiency_min, tech.efficiency_max],
            "coeficiente_termico": tech.temp_coefficient,
            "degradacion_anual": tech.degradation_annual,
            "precio_rango_usd_wp": tech.price_range_usd_wp,
            "condiciones_optimas": tech.optimal_conditions,
            "ventajas": tech.advantages,
            "desventajas": tech.disadvantages,
            "estado_mercado": tech.market_status
        }


# Instancia global para usar en otros modulos
PANEL_STANDARDS = PanelStandards2024()