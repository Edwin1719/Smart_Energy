# -*- coding: utf-8 -*-
"""
Panel Catalog Tool - Herramienta para busqueda de paneles solares
Integra con PANEL_STANDARDS para encontrar paneles optimos segun criterios especificos
"""

import json
from typing import Dict, Any, List, Optional
from dataclasses import asdict
from .panel_standards_2024 import PANEL_STANDARDS

# Importar ToolResponse de AgentScope
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


class PanelCatalogTool:
    """
    Herramienta para busqueda y recomendacion de paneles solares
    basada en criterios tecnicos y economicos especificos
    """

    def __init__(self):
        self.panel_standards = PANEL_STANDARDS

    def search_panels(
        self,
        search_criteria: Dict[str, Any]
    ) -> ToolResponse:
        """
        Busca paneles solares segun criterios especificos

        Args:
            search_criteria: {
                "max_budget_usd_wp": float,
                "min_efficiency": float,
                "space_limited": bool,
                "climate_conditions": str,
                "power_requirement_wp": int,
                "preferred_technology": str (opcional)
            }

        Returns:
            ToolResponse con paneles recomendados y analisis
        """
        try:
            # Extraer criterios
            max_budget = search_criteria.get("max_budget_usd_wp")
            if max_budget is None:
                max_budget = 1.0  # Valor por defecto si no se especifica presupuesto
            min_efficiency = search_criteria.get("min_efficiency", 15.0)
            space_limited = search_criteria.get("space_limited", False)
            climate = search_criteria.get("climate_conditions", "temperate")
            power_req = search_criteria.get("power_requirement_wp", 400)
            preferred_tech = search_criteria.get("preferred_technology", None)

            # Obtener todas las tecnologias disponibles
            all_techs = self.panel_standards.get_all_technologies()
            suitable_panels = []

            for tech_name in all_techs:
                tech_data = self.panel_standards.get_technology(tech_name)
                if not tech_data:
                    continue

                # Evaluar si cumple criterios
                if self._meets_criteria(tech_data, max_budget, min_efficiency,
                                      space_limited, climate, preferred_tech):

                    # Crear recomendacion de panel
                    panel_recommendation = self._create_panel_recommendation(
                        tech_name, tech_data, power_req, climate
                    )
                    suitable_panels.append(panel_recommendation)

            # Ordenar por score de idoneidad
            suitable_panels.sort(key=lambda x: x["suitability_score"], reverse=True)

            # Preparar resultado
            result = {
                "search_criteria": search_criteria,
                "total_panels_found": len(suitable_panels),
                "recommended_panels": suitable_panels[:5],  # Top 5
                "search_analysis": self._analyze_search_results(suitable_panels),
                "alternative_suggestions": self._get_alternative_suggestions(
                    search_criteria, suitable_panels
                )
            }

            return ToolResponse(
                content=[TextBlock(type="text", text=json.dumps(result))],
                metadata=result
            )

        except Exception as e:
            error_result = {
                "error": str(e),
                "search_criteria": search_criteria,
                "total_panels_found": 0,
                "recommended_panels": [],
                "search_analysis": {"message": f"Error en busqueda: {str(e)}"},
                "alternative_suggestions": ["Verificar criterios de busqueda", "Intentar con parametros mas amplios"]
            }
            return ToolResponse(
                content=[TextBlock(type="text", text=f"Error: {str(e)}")],
                metadata=error_result
            )

    def _meets_criteria(
        self,
        tech_data,
        max_budget: float,
        min_efficiency: float,
        space_limited: bool,
        climate: str,
        preferred_tech: Optional[str]
    ) -> bool:
        """Evalua si una tecnologia cumple los criterios de busqueda"""

        # Verificar presupuesto
        avg_price = sum(tech_data.price_range_usd_wp) / 2
        if avg_price > max_budget:
            return False

        # Verificar eficiencia minima
        if tech_data.efficiency_max < min_efficiency:
            return False

        # Si hay preferencia tecnologica especifica
        if preferred_tech and preferred_tech not in tech_data.name.lower():
            return False

        # Verificar condiciones climaticas
        climate_match = self._evaluate_climate_suitability(tech_data, climate)
        if not climate_match:
            return False

        # Verificar restricciones de espacio
        if space_limited and tech_data.efficiency_max < 20.0:
            return False  # Necesita alta eficiencia para espacio limitado

        return True

    def _evaluate_climate_suitability(self, tech_data, climate: str) -> bool:
        """Evalua idoneidad para condiciones climaticas especificas"""

        climate_preferences = {
            "hot": ["high_temperature_tolerance"],
            "temperate": ["temperate_climate", "versatile"],
            "cold": ["low_temperature_performance"],
            "humid": ["humidity_resistant"],
            "arid": ["dust_resistant", "high_temperature_tolerance"]
        }

        required_conditions = climate_preferences.get(climate, ["temperate_climate"])

        # Verificar si la tecnologia es adecuada para el clima
        tech_conditions = tech_data.optimal_conditions
        return any(req in tech_conditions for req in required_conditions)

    def _create_panel_recommendation(
        self,
        tech_name: str,
        tech_data,
        power_req: int,
        climate: str
    ) -> Dict[str, Any]:
        """Crea recomendacion detallada de panel"""

        # Calcular especificaciones del panel
        avg_efficiency = (tech_data.efficiency_min + tech_data.efficiency_max) / 2
        avg_price = sum(tech_data.price_range_usd_wp) / 2

        # Area estandar de panel (2m2)
        panel_area = 2.0
        panel_power = int(panel_area * 1000 * avg_efficiency / 100)

        # Calcular numero de paneles necesarios
        panels_needed = max(1, int(power_req / panel_power))
        total_power = panels_needed * panel_power
        total_cost = total_power * avg_price / 1000  # Costo total en USD

        # Calcular score de idoneidad
        suitability_score = self._calculate_suitability_score(
            tech_data, climate, avg_efficiency, avg_price
        )

        return {
            "technology": tech_name,
            "technology_name": tech_data.name,
            "panel_specifications": {
                "power_wp": panel_power,
                "efficiency_percent": round(avg_efficiency, 1),
                "area_m2": panel_area,
                "temp_coefficient": tech_data.temp_coefficient
            },
            "pricing": {
                "price_usd_per_wp": round(avg_price, 2),
                "price_range_usd_wp": tech_data.price_range_usd_wp,
                "total_system_cost_usd": round(total_cost, 2)
            },
            "system_sizing": {
                "panels_needed": panels_needed,
                "total_power_kwp": round(total_power / 1000, 2),
                "total_area_m2": round(panels_needed * panel_area, 1)
            },
            "performance": {
                "degradation_annual_percent": tech_data.degradation_annual,
                "warranty_years": 25,
                "expected_lifespan_years": 30
            },
            "suitability_analysis": {
                "climate_match": self._evaluate_climate_suitability(tech_data, climate),
                "advantages": tech_data.advantages[:3],
                "disadvantages": tech_data.disadvantages[:2],
                "optimal_conditions": tech_data.optimal_conditions
            },
            "suitability_score": suitability_score,
            "market_status": tech_data.market_status
        }

    def _calculate_suitability_score(
        self,
        tech_data,
        climate: str,
        efficiency: float,
        price: float
    ) -> float:
        """Calcula score de idoneidad (0-100)"""

        score = 50  # Score base

        # Bonificacion por eficiencia
        if efficiency >= 25:
            score += 20
        elif efficiency >= 22:
            score += 15
        elif efficiency >= 20:
            score += 10

        # Bonificacion por precio competitivo
        if price <= 0.50:
            score += 15
        elif price <= 0.65:
            score += 10
        elif price <= 0.80:
            score += 5

        # Bonificacion por condiciones climaticas
        if self._evaluate_climate_suitability(tech_data, climate):
            score += 10

        # Bonificacion por coeficiente termico favorable
        if tech_data.temp_coefficient >= -0.35:
            score += 5

        # Penalizacion por degradacion alta
        if tech_data.degradation_annual > 0.6:
            score -= 5

        return min(100, max(0, score))

    def _analyze_search_results(self, panels: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analiza resultados de busqueda"""

        if not panels:
            return {"message": "No se encontraron paneles que cumplan los criterios"}

        # Estadisticas
        efficiencies = [p["panel_specifications"]["efficiency_percent"] for p in panels]
        prices = [p["pricing"]["price_usd_per_wp"] for p in panels]

        return {
            "efficiency_range": {
                "min": min(efficiencies),
                "max": max(efficiencies),
                "average": round(sum(efficiencies) / len(efficiencies), 1)
            },
            "price_range": {
                "min": min(prices),
                "max": max(prices),
                "average": round(sum(prices) / len(prices), 2)
            },
            "top_technology": panels[0]["technology"] if panels else None,
            "diversity": len(set(p["technology"] for p in panels))
        }

    def _get_alternative_suggestions(
        self,
        criteria: Dict[str, Any],
        found_panels: List[Dict[str, Any]]
    ) -> List[str]:
        """Genera sugerencias alternativas si hay pocos resultados"""

        suggestions = []

        if len(found_panels) < 2:
            suggestions.append("Considerar incrementar presupuesto en 20% para mas opciones")

            if criteria.get("min_efficiency", 0) > 20:
                suggestions.append("Reducir requisito de eficiencia minima para ampliar opciones")

            if criteria.get("space_limited", False):
                suggestions.append("Evaluar optimizacion de espacio vs costo-beneficio")

        return suggestions

    def get_technology_comparison(self, tech_list: List[str]) -> Dict[str, Any]:
        """Compara multiples tecnologias lado a lado"""

        comparison = {
            "technologies": [],
            "comparison_metrics": {}
        }

        for tech_name in tech_list:
            tech_data = self.panel_standards.get_technology(tech_name)
            if tech_data:
                tech_summary = self.panel_standards.get_technology_summary(tech_name)
                comparison["technologies"].append(tech_summary)

        return comparison

    def search_panels_with_individual_params(
        self,
        power_requirement_wp: int = 2500,
        climate_conditions: str = "temperate",
        space_limited: bool = False,
        max_budget_usd_wp: float = 1.0,
        min_efficiency: float = 15.0,
        preferred_technology: str = None
    ) -> ToolResponse:
        """
        Wrapper function para compatibilidad con llamadas del agente LLM
        que envía parámetros individuales en lugar de un diccionario
        """
        search_criteria = {
            "power_requirement_wp": power_requirement_wp,
            "climate_conditions": climate_conditions,
            "space_limited": space_limited,
            "max_budget_usd_wp": max_budget_usd_wp,
            "min_efficiency": min_efficiency,
            "preferred_technology": preferred_technology
        }

        return self.search_panels(search_criteria)