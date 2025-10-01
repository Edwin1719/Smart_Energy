# -*- coding: utf-8 -*-
"""
Tavily Search Tool - Busqueda inteligente de precios usando Tavily API
Herramienta real para busquedas web de materiales solares
"""

import os
import json
import requests
import re
from typing import Dict, Any, List, Optional
from datetime import datetime

class TavilySearchTool:
    """
    Herramienta para busquedas inteligentes usando Tavily API
    Especializada en encontrar precios de materiales solares
    """

    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")
        self.base_url = "https://api.tavily.com/search"

        if not self.api_key:
            print("TAVILY_API_KEY no encontrada. Usando modo simulado.")
            self.simulation_mode = True
        else:
            self.simulation_mode = False

        # Patrones de precios para extraccion
        self.price_patterns = {
            "usd": [
                r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',  # $1,234.56
                r'USD\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',  # USD 1234.56
                r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*USD',  # 1234.56 USD
                r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*/\s*[Ww]p?',  # 0.45/Wp
            ],
            "cop": [
                r'\$(\d{1,3}(?:[,\.]\d{3})*)\s*COP',  # $1,234,567 COP
                r'(\d{1,3}(?:[,\.]\d{3})*)\s*pesos',  # 1234567 pesos
            ]
        }

        # Sitios especificos por region
        self.regional_sites = {
            "Colombia": [
                "mercadolibre.com.co",
                "energiasolar.com.co",
                "solarko.co",
                "autosolar.co"
            ],
            "Chile": [
                "mercadolibre.cl",
                "energiasolar.cl",
                "autosolar.cl"
            ]
        }

    def search_solar_material_prices(
        self,
        query: str,
        country: str = "Colombia",
        max_results: int = 5
    ) -> Dict[str, Any]:
        """
        Busca precios de materiales solares usando Tavily

        Args:
            query: Consulta de busqueda
            country: Pais para busqueda localizada
            max_results: Numero maximo de resultados

        Returns:
            Diccionario con resultados de busqueda y precios extraidos
        """

        if self.simulation_mode:
            return self._simulate_search(query, country)

        try:
            # Construir parametros de busqueda
            search_params = {
                "api_key": self.api_key,
                "query": query,
                "search_depth": "advanced",
                "include_domains": self.regional_sites.get(country, []),
                "max_results": max_results,
                "include_answer": True,
                "include_raw_content": True
            }

            # Realizar busqueda con Tavily
            response = requests.post(self.base_url, json=search_params, timeout=30)
            response.raise_for_status()

            search_results = response.json()

            # Procesar resultados y extraer precios
            processed_results = self._process_tavily_results(search_results, country)

            return {
                "success": True,
                "query": query,
                "country": country,
                "results_found": len(processed_results),
                "price_data": processed_results,
                "search_timestamp": datetime.now().isoformat(),
                "method": "tavily_api"
            }

        except Exception as e:
            print(f"Error en busqueda Tavily: {e}")
            return self._simulate_search(query, country)

    def _process_tavily_results(
        self,
        search_results: Dict[str, Any],
        country: str
    ) -> List[Dict[str, Any]]:
        """
        Procesa resultados de Tavily y extrae informacion de precios
        """

        processed = []

        # Procesar resultados de busqueda
        for result in search_results.get("results", []):
            url = result.get("url", "")
            title = result.get("title", "")
            content = result.get("content", "")
            raw_content = result.get("raw_content", "")

            # Extraer precios del contenido
            extracted_prices = self._extract_prices_from_content(
                content + " " + raw_content, country
            )

            if extracted_prices:
                processed.append({
                    "source_url": url,
                    "source_title": title,
                    "prices_found": extracted_prices,
                    "best_price": min(extracted_prices, key=lambda x: x["price_usd"]),
                    "confidence": self._calculate_confidence(url, title, extracted_prices),
                    "content_snippet": content[:200] + "..." if content else ""
                })

        return processed

    def _extract_prices_from_content(
        self,
        content: str,
        country: str
    ) -> List[Dict[str, Any]]:
        """
        Extrae precios del contenido de forma robusta, buscando números en un contexto
        monetario y validando su rango.
        """
        prices = []
        # Regex para encontrar números, incluyendo separadores de miles y decimales.
        # Captura el número en un grupo para facilitar la limpieza.
        number_pattern = r'([1-9]\\d{0,2}(?:[.,]\\d{3})*(?:[.,]\\d{2})?|[1-9]\\d*)'
        
        # Palabras clave de contexto
        currency_context_keywords = ['usd', 'cop', 'pesos', '$', 'precio', 'costo', 'valor']
        
        exchange_rate_cop_usd = 4000.0

        # Iterar sobre todas las coincidencias de números en el texto
        for match in re.finditer(number_pattern, content):
            number_str = match.group(1)
            
            # Definir una ventana de contexto alrededor del número
            context_start = max(0, match.start() - 25)
            context_end = min(len(content), match.end() + 25)
            context = content[context_start:context_end].lower()
            
            # Si no hay contexto monetario, saltar al siguiente número
            if not any(keyword in context for keyword in currency_context_keywords):
                continue

            try:
                # Determinar la moneda y limpiar el string
                price_local = 0
                currency = "USD" # Default
                
                # Heurística para determinar la moneda y limpiar el string
                if 'cop' in context or 'pesos' in context or ('.' in number_str and number_str.count('.') > 1):
                    # Probablemente es COP: "1.200.000"
                    currency = "COP"
                    price_local = float(number_str.replace('.', '').replace(',', '.'))
                elif 'usd' in context or '$' in context:
                    # Probablemente es USD: "1,200.50"
                    currency = "USD"
                    price_local = float(number_str.replace(',', ''))
                else:
                    # No se pudo determinar la moneda con certeza, se omite
                    continue

                # Convertir a USD para la validación
                price_usd = price_local / exchange_rate_cop_usd if currency == "COP" else price_local

                # Validación de rango para descartar IDs, cantidades, etc.
                if 10.0 <= price_usd <= 20000.0:
                    prices.append({
                        "price_local": price_local,
                        "price_usd": round(price_usd, 2),
                        "currency": currency,
                        "pattern_used": "contextual_numeric_search",
                        "raw_match": number_str
                    })

            except (ValueError, TypeError):
                continue # Ignorar si la conversión a float falla

        # Devolver una lista de precios únicos para evitar redundancia
        unique_prices = list({frozenset(p.items()): p for p in prices}.values())
        return unique_prices

    def _calculate_confidence(
        self,
        url: str,
        title: str,
        prices: List[Dict[str, Any]]
    ) -> float:
        """
        Calcula confianza del resultado basado en fuente y datos
        """

        confidence = 0.5  # Base

        # Bonus por sitio confiable
        trusted_domains = [
            "mercadolibre",
            "energiasolar",
            "autosolar",
            "solarko"
        ]

        for domain in trusted_domains:
            if domain in url.lower():
                confidence += 0.2
                break

        # Bonus por multiples precios consistentes
        if len(prices) > 1:
            price_values = [p["price_usd"] for p in prices]
            if max(price_values) / min(price_values) < 1.5:  # Precios consistentes
                confidence += 0.15

        # Bonus por palabras clave relevantes en titulo
        solar_keywords = ["solar", "fotovoltaico", "panel", "inversor", "bateria"]
        for keyword in solar_keywords:
            if keyword in title.lower():
                confidence += 0.05

        return min(confidence, 1.0)

    def _simulate_search(self, query: str, country: str) -> Dict[str, Any]:
        """
        Simula busqueda cuando Tavily API no esta disponible
        """

        print(f"Simulando busqueda Tavily para: {query}")

        # Datos simulados realistas
        simulated_results = [
            {
                "source_url": f"https://mercadolibre.com.{country.lower()[:2]}",
                "source_title": f"Panel Solar 540W Monocristalino - {country}",
                "prices_found": [
                    {
                        "price_local": 450000 if country == "Colombia" else 450,
                        "price_usd": 112.5,
                        "currency": "COP" if country == "Colombia" else "USD",
                        "pattern_used": "simulated",
                        "raw_match": "450"
                    }
                ],
                "best_price": {
                    "price_usd": 112.5,
                    "currency": "COP" if country == "Colombia" else "USD"
                },
                "confidence": 0.75,
                "content_snippet": f"Panel solar de alta eficiencia disponible en {country}"
            }
        ]

        return {
            "success": True,
            "query": query,
            "country": country,
            "results_found": len(simulated_results),
            "price_data": simulated_results,
            "search_timestamp": datetime.now().isoformat(),
            "method": "simulation"
        }