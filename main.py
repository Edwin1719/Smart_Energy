# -*- coding: utf-8 -*-
"""
Smart Energy Main Application
Punto de entrada principal para el sistema multiagente Smart_Energy
"""

import asyncio
import json
import logging
import sys
from typing import Dict, Any
from pathlib import Path
import os
from dotenv import load_dotenv

# Configurar encoding para evitar errores con caracteres especiales
os.environ['PYTHONIOENCODING'] = 'utf-8'

# Cargar variables de entorno desde .env
load_dotenv()

# Importaciones de AgentScope
import agentscope

# Importaciones del proyecto
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from agents.lead_agent import SmartEnergyLeadAgent
    from config.defaults import load_defaults
except ImportError as e:
    print(f"Error de importacion: {e}")
    print("Intentando ejecutar desde el directorio padre...")
    sys.exit(1)


def setup_logging():
    """Configura el sistema de logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('smart_energy.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def print_executive_summary(report: Dict[str, Any]):
    """Imprime un resumen ejecutivo bien formateado del reporte final."""
    try:
        print("\n--- RESUMEN EJECUTIVO DEL PROYECTO ---\n")
        
        # Datos del Proyecto
        info = report.get('proyecto_info', {})
        print(f"PROYECTO: {info.get('ubicacion', 'N/A')}")
        print(f"DEMANDA: {info.get('demanda_diaria', 'N/A')}")
        print(f"TIPO SISTEMA: {info.get('tipo_sistema', 'N/A')}\n")

        # Resultados Técnicos
        solar = report.get('recurso_solar', {})
        design = report.get('diseno_sistema', {})
        if solar and design:
            print("RESULTADOS TECNICOS:")
            print(f"  - Irradiacion: {solar.get('irradiacion_promedio_anual', 0):.1f} kWh/m2/dia")
            
            dim_preliminar = design.get('dimensionado_preliminar', {})
            paneles_rec = design.get('paneles_recomendados', [{}])[0]
            
            print(f"  - Sistema: {dim_preliminar.get('potencia_total_kwp', 0):.1f} kWp ({dim_preliminar.get('paneles_necesarios', 0)} paneles)")
            print(f"  - Panel: {paneles_rec.get('nombre_tecnologia', paneles_rec.get('modelo', 'N/A'))}\n")

        # Resultados Económicos
        costs = report.get('materiales_costos', {})
        if costs:
            total_summary = costs.get('resumen_coste_total', {})
            print("RESULTADOS ECONOMICOS:")
            print(f"  - Inversion total: ${total_summary.get('total_proyecto', 0):,.0f} USD")
            print(f"  - Costo por kWp: ${total_summary.get('coste_por_kwp', 0):,.0f} USD\n")

        # Plan de Instalación
        install = report.get('plan_instalacion', {})
        if install:
            plan = install.get('plan_instalacion', {})
            print("PLAN DE INSTALACION:")
            print(f"  - Duracion: {plan.get('duracion_total_dias', 'N/A')} dias")
            
            fases = plan.get('fases_detalladas', plan.get('fases', []))
            print(f"  - Fases: {len(fases)} fases detalladas\n")

        print("RECOMENDACION: PROYECTO LISTO PARA ANALISIS DETALLADO.")

    except Exception as e:
        print(f"\n[ADVERTENCIA] No se pudo generar el resumen ejecutivo completo. Error: {e}")
        print("Mostrando el resultado JSON crudo en su lugar:")
        print(json.dumps(report, indent=2, ensure_ascii=False))


async def main():
    """
    Funcion principal del sistema Smart_Energy
    """
    logger = setup_logging()
    logger.info("Iniciando sistema Smart_Energy")

    # Inicializar AgentScope con configuracion minima para evitar problemas de encoding
    agentscope.init(
        project="Smart_Energy_Project",
        name="SmartEnergyMultiAgent",
        logging_level="ERROR"  # Solo errores criticos
    )

    # Configuracion del modelo OpenAI (gpt-4o-mini para optimizar costos)
    model_config = {
        "model_name": "gpt-4o-mini",
        "api_key": os.getenv("OPENAI_API_KEY"),
        "stream": False,  # Deshabilitar streaming para evitar problemas de parsing
        "generate_kwargs": {
            "temperature": 0.05,  # Mas deterministico
            "max_tokens": 1500    # Limitar tokens para evitar contenido excesivo
        }
    }

    # Verificar que la API key este disponible
    if not model_config["api_key"]:
        logger.error("OPENAI_API_KEY no esta configurada. Por favor configura tu API key en el archivo .env")
        return

    try:
        # Inicializar el agente principal
        lead_agent = SmartEnergyLeadAgent(model_config)
        logger.info("Agente principal Smart_Energy inicializado")

        # Ejemplo de caso de uso (Tunja, Colombia)
        project_input = {
            "pais": "Colombia",
            "ciudad": "Tunja",
            "latitud": 5.537,
            "longitud": -73.367,
            "demanda_kwh_dia": 12.0,
            "tipo_instalacion": "off-grid",
            "autonomia_dias": 2,
            "presupuesto": None
        }

        logger.info(f"Procesando proyecto: {project_input}")

        # Procesar el proyecto
        resultado = await lead_agent.process_solar_project(project_input)

        # Mostrar resultados
        print("\n" + "="*80)
        print("RESULTADOS DEL ANALISIS SMART_ENERGY")
        print("="*80)

        print_executive_summary(resultado)

        # Guardar resultado completo en archivo
        try:
            with open("resultado_smart_energy.json", "w", encoding="utf-8") as f:
                json.dump(resultado, f, indent=2, ensure_ascii=False)
            print("\nResultado completo guardado en: resultado_smart_energy.json")
        except Exception as e:
            print(f"Error guardando archivo: {e}")

        logger.info("Analisis completado exitosamente")

    except Exception as e:
        logger.error(f"Error durante el analisis: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())