# -*- coding: utf-8 -*-
"""
Materials Pricing Agent - Especializado en busqueda de precios reales
Integra MCP para buscar precios actualizados de los materiales calculados
"""

import asyncio
import json
import re
from typing import Dict, Any, List, Optional
from agentscope.agent import ReActAgent

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg
from agentscope.formatter import OpenAIChatFormatter

# Importar herramientas de busqueda de precios
from tools.material_search_mapper import MaterialSearchMapper
from tools.price_search_mcp import PriceSearchMCP
from tools.smart_pricing_cache import SmartPricingCache


class MaterialsPricingAgent(ReActAgent):
    """
    Agente especializado en actualizar materiales calculados con precios reales
    utilizando MCP (Model Context Protocol) para busquedas inteligentes
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        super().__init__(
            name="MaterialsPricingAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            **kwargs
        )

        # Inicializar herramientas de busqueda de precios
        self.search_mapper = MaterialSearchMapper()
        self.price_searcher = PriceSearchMCP()
        self.price_cache = SmartPricingCache()

        # Configuracion de busqueda
        self.search_config = {
            "max_sources_per_material": 5,
            "price_confidence_threshold": 0.7,
            "cache_duration_hours": 24,
            "fallback_to_base_prices": True
        }

    def _get_system_prompt(self) -> str:
        return """
        Eres MaterialsPricingAgent, especialista en busqueda de precios reales
        para materiales de instalaciones fotovoltaicas.

        Responsabilidades:
        1. Tomar lista de materiales calculados tecnicamente
        2. Buscar precios actuales en mercados reales usando MCP
        3. Validar precios encontrados vs rangos esperados
        4. Actualizar materiales con precios reales verificados
        5. Mantener trazabilidad de fuentes de precios

        Estrategias de busqueda:
        - Utilizar Tavily MCP para busquedas inteligentes
        - Scraping especifico con Playwright MCP si necesario
        - APIs de marketplace cuando disponibles
        - Cache inteligente para optimizar costos

        Criterios de validacion:
        - Precios dentro de rangos esperados por categoria
        - Fuentes confiables (marketplaces reconocidos)
        - Coherencia entre multiples fuentes
        - Actualizacion reciente (ultimos 30 dias)

        Formato de salida JSON:
        {
            "materials_with_real_prices": {
                "category_name": [
                    {
                        "material_item": MaterialItem,
                        "real_price_usd": float,
                        "price_sources": [
                            {
                                "source": str,
                                "price": float,
                                "confidence": float,
                                "date_found": str
                            }
                        ],
                        "price_method": "mcp_search|api_direct|cache|fallback"
                    }
                ]
            },
            "pricing_summary": {
                "total_materials_processed": int,
                "successful_price_updates": int,
                "fallback_prices_used": int,
                "average_confidence": float,
                "total_cost_difference": float
            }
        }
        """

    async def update_materials_with_real_prices(
        self,
        calculated_materials: Dict[str, Any],
        project_location: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Actualiza lista de materiales calculados con precios reales del mercado

        Args:
            calculated_materials: Salida de CompleteMaterialsCalculator
            project_location: {"pais": str, "ciudad": str}

        Returns:
            Materiales actualizados con precios reales y fuentes
        """

        pricing_request = Msg(
            "user",
            f"""
            Actualiza los siguientes materiales calculados con precios reales:

            UBICACION DEL PROYECTO:
            - Pais: {project_location['pais']}
            - Ciudad: {project_location['ciudad']}

            MATERIALES A PROCESAR:
            {json.dumps(calculated_materials.get('materials_by_category', {}), indent=2, ensure_ascii=False)}

            TAREAS:
            1. Para cada material, buscar precios reales en mercados locales
            2. Priorizar fuentes del pais/region del proyecto
            3. Validar precios encontrados vs rangos esperados
            4. Mantener especificaciones tecnicas originales
            5. Documentar fuentes y confianza de cada precio

            CRITERIOS DE BUSQUEDA:
            - Usar variaciones de nombre en idioma local
            - Incluir especificaciones tecnicas exactas
            - Buscar en marketplaces relevantes por region
            - Validar coherencia entre multiples fuentes
            """,
            "user"
        )

        response = await self(pricing_request)

        # Procesar busqueda de precios real
        updated_materials = await self._process_price_search(
            calculated_materials, project_location
        )

        return updated_materials

    async def _process_price_search(
        self,
        calculated_materials: Dict[str, Any],
        project_location: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Procesa busqueda de precios para todos los materiales
        """

        updated_materials = {
            "materials_by_category": {},
            "pricing_summary": {
                "total_materials_processed": 0,
                "successful_price_updates": 0,
                "fallback_prices_used": 0,
                "total_cost_difference": 0.0,
                "processing_details": []
            },
            "price_sources": {},
            "update_timestamp": asyncio.get_event_loop().time()
        }

        materials_by_category = calculated_materials.get("materials_by_category", {})

        for category_name, materials_list in materials_by_category.items():
            print(f"\nProcesando categoria: {category_name}")

            updated_category = []

            for material_item in materials_list:
                updated_materials["pricing_summary"]["total_materials_processed"] += 1

                # Buscar precio real para este material especifico
                price_result = await self._search_single_material_price(
                    material_item, project_location
                )

                if price_result["success"]:
                    updated_materials["pricing_summary"]["successful_price_updates"] += 1
                    print(f"  OK {material_item.get('name', 'Material')}: {price_result['real_price']:.2f} USD")
                else:
                    updated_materials["pricing_summary"]["fallback_prices_used"] += 1
                    print(f"  AVISO {material_item.get('name', 'Material')}: usando precio base")

                # Actualizar material con precio real
                updated_material = self._update_material_with_price(
                    material_item, price_result
                )
                updated_category.append(updated_material)

                # Registrar detalles del procesamiento
                updated_materials["pricing_summary"]["processing_details"].append({
                    "material": material_item.get('name', 'Unknown'),
                    "category": category_name,
                    "method": price_result['method'],
                    "original_price": material_item.get('unit_price_usd', 0),
                    "real_price": price_result['real_price'],
                    "confidence": price_result['confidence']
                })

            updated_materials["materials_by_category"][category_name] = updated_category

        # Calcular resumen final
        self._calculate_pricing_summary(updated_materials)

        return updated_materials

    async def _search_single_material_price(
        self,
        material_item: Dict[str, Any],
        project_location: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Busca precio real para un material especifico
        """

        material_name = material_item.get('name', '')
        original_price = material_item.get('unit_price_usd', 0)

        # 1. Verificar cache primero
        cached_price = await self.price_cache.get_cached_price(
            material_name, project_location['pais']
        )

        if cached_price:
            return {
                "success": True,
                "real_price": cached_price['price'],
                "confidence": cached_price['confidence'],
                "method": "cache",
                "sources": [cached_price['source']]
            }

        # 2. Mapear material a parametros de busqueda
        search_params = self.search_mapper.map_material_to_search_params(material_item)

        # 3. Buscar precios usando MCP
        try:
            price_results = await self.price_searcher.search_material_prices(
                search_params, project_location
            )

            if price_results and len(price_results) > 0:
                # Seleccionar mejor precio basado en confianza
                best_price = self._select_best_price(price_results, original_price)

                # Guardar en cache
                await self.price_cache.cache_price(
                    material_name, project_location['pais'], best_price
                )

                return {
                    "success": True,
                    "real_price": best_price['price'],
                    "confidence": best_price['confidence'],
                    "method": "mcp_search",
                    "sources": price_results[:3]  # Top 3 fuentes
                }

        except Exception as e:
            print(f"  ERROR buscando precio para {material_name}: {e}")

        # 4. Fallback a precio original si falla busqueda
        return {
            "success": False,
            "real_price": original_price,
            "confidence": 0.5,  # Confianza media para precios base
            "method": "fallback",
            "sources": [{"source": "base_price", "note": "precio_por_defecto"}]
        }

    def _select_best_price(
        self,
        price_results: List[Dict[str, Any]],
        original_price: float
    ) -> Dict[str, Any]:
        """
        Selecciona el mejor precio de los resultados encontrados
        """

        if not price_results:
            return {"price": original_price, "confidence": 0.5}

        # Filtrar precios por confianza y rango razonable
        valid_prices = []

        for result in price_results:
            price = result.get('price', 0)
            confidence = result.get('confidence', 0)

            # Validar rango (no mas de 3x el precio original, no menos de 0.3x)
            if (confidence >= self.search_config['price_confidence_threshold'] and
                original_price * 0.3 <= price <= original_price * 3.0):
                valid_prices.append(result)

        if not valid_prices:
            # Si no hay precios validos, usar el de mayor confianza
            return max(price_results, key=lambda x: x.get('confidence', 0))

        # Seleccionar precio con mayor confianza
        return max(valid_prices, key=lambda x: x.get('confidence', 0))

    def _update_material_with_price(
        self,
        material_item: Dict[str, Any],
        price_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Actualiza material con precio real encontrado
        """

        updated_material = material_item.copy()

        # Actualizar precios
        new_unit_price = price_result['real_price']
        quantity = material_item.get('quantity', 1)

        updated_material.update({
            'unit_price_usd': new_unit_price,
            'total_price_usd': new_unit_price * quantity,
            'price_method': price_result['method'],
            'price_confidence': price_result['confidence'],
            'price_sources': price_result['sources'],
            'original_price_usd': material_item.get('unit_price_usd', 0),
            'price_updated': True
        })

        return updated_material

    def _calculate_pricing_summary(self, updated_materials: Dict[str, Any]):
        """
        Calcula resumen final de actualizacion de precios
        """

        summary = updated_materials["pricing_summary"]
        details = summary["processing_details"]

        if details:
            # Calcular confianza promedio
            confidences = [d['confidence'] for d in details]
            summary["average_confidence"] = sum(confidences) / len(confidences)

            # Calcular diferencia total de costos
            cost_differences = []
            for detail in details:
                original_cost = detail['original_price']
                new_cost = detail['real_price']
                if original_cost > 0:
                    cost_differences.append(new_cost - original_cost)

            summary["total_cost_difference"] = sum(cost_differences)
            summary["cost_difference_percentage"] = (
                summary["total_cost_difference"] /
                sum(d['original_price'] for d in details if d['original_price'] > 0)
            ) * 100 if details else 0

        # Calcular tasa de exito
        total = summary["total_materials_processed"]
        success = summary["successful_price_updates"]
        summary["success_rate"] = (success / total * 100) if total > 0 else 0