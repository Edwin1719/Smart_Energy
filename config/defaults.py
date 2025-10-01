# -*- coding: utf-8 -*-
"""
Configuration Defaults Module
Carga y gestiona configuraciones por defecto del sistema Smart Energy
"""

import json
import os
from typing import Dict, Any
from pathlib import Path


def load_defaults() -> Dict[str, Any]:
    """
    Carga configuraciones por defecto desde el archivo defaults.json

    Returns:
        Dict con todas las configuraciones por defecto
    """

    # Obtener ruta del archivo defaults.json
    config_dir = Path(__file__).parent
    defaults_file = config_dir / "defaults.json"

    try:
        with open(defaults_file, 'r', encoding='utf-8') as f:
            defaults = json.load(f)
        return defaults
    except FileNotFoundError:
        print(f"ERROR Archivo de configuracion no encontrado: {defaults_file}")
        return get_fallback_defaults()
    except json.JSONDecodeError as e:
        print(f"ERROR Error al leer configuracion: {e}")
        return get_fallback_defaults()


def get_fallback_defaults() -> Dict[str, Any]:
    """
    Configuraciones basicas de respaldo en caso de error
    """
    return {
        "technical_defaults": {
            "autonomia_dias": 2,
            "dod_bateria": 0.50,
            "eficiencia_inversor": 0.95,
            "perdidas_sistema": 0.15,
            "tracker_threshold": 0.15,
            "inclinacion_base": "latitud_sitio",
            "degradacion_anual_paneles": 0.007,
            "vida_util_sistema": 25,
            "factor_seguridad": 1.25
        },
        "model_configuration": {
            "openai": {
                "model_name": "gpt-4",
                "generate_kwargs": {
                    "temperature": 0.1,
                    "max_tokens": 2000
                }
            }
        },
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        }
    }


def get_technical_defaults() -> Dict[str, Any]:
    """Obtiene solo los defaults tecnicos"""
    defaults = load_defaults()
    return defaults.get("technical_defaults", {})




def get_model_config() -> Dict[str, Any]:
    """Obtiene configuracion del modelo LLM"""
    defaults = load_defaults()
    return defaults.get("model_configuration", {})


def get_country_defaults(country: str) -> Dict[str, Any]:
    """
    Obtiene configuraciones especificas por pais

    Args:
        country: Nombre del pais

    Returns:
        Dict con configuraciones del pais o defaults generales
    """
    defaults = load_defaults()

    # Buscar configuraciones especificas del pais
    country_config = {}


    # Regulatory compliance por pais
    regulatory = defaults.get("regulatory_compliance", {})
    if country in regulatory:
        country_config["regulatory"] = regulatory[country]

    # Costos de mano de obra por pais
    labor_costs = defaults.get("cost_factors", {}).get("mano_obra_usd_hora", {})
    if country in labor_costs:
        country_config["mano_obra"] = labor_costs[country]

    return country_config


# Variables globales para acceso rapido
DEFAULTS = load_defaults()
TECHNICAL_DEFAULTS = DEFAULTS.get("technical_defaults", {})
MODEL_CONFIG = DEFAULTS.get("model_configuration", {})