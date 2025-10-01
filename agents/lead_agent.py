# -*- coding: utf-8 -*-
"""
Smart Energy Lead Agent - Orquestador principal del sistema multiagente
Coordina el flujo de trabajo entre todos los agentes especializados
"""

import asyncio
from typing import Dict, Any, List
from agentscope.agent import ReActAgent

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentscope.model import OpenAIChatModel
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit
from agentscope.message import Msg
from agentscope.pipeline import MsgHub, sequential_pipeline
from agentscope.formatter import OpenAIChatFormatter

from agents.solar_resource_agent import SolarResourceAgent
from agents.tilt_and_panel_choice_agent import TiltAndPanelChoiceAgent
from agents.materials_and_labor_agent import MaterialsAndLaborAgent
from agents.installation_plan_agent import InstallationPlanAgent


class SmartEnergyLeadAgent(ReActAgent):
    """
    Agente coordinador principal que orquesta todo el proceso de diseno
    y presupuestacion de sistemas fotovoltaicos.
    """

    def __init__(self, model_config: Dict[str, Any], **kwargs):
        super().__init__(
            name="Smart_Energy_LeadAgent",
            sys_prompt=self._get_system_prompt(),
            model=OpenAIChatModel(**model_config),
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
            **kwargs
        )

        # Inicializar agentes especializados
        self.solar_agent = SolarResourceAgent(model_config)
        self.panel_agent = TiltAndPanelChoiceAgent(model_config)
        self.materials_agent = MaterialsAndLaborAgent(model_config)
        self.installation_agent = InstallationPlanAgent(model_config)

        # Defaults tecnicos
        self.defaults = {
            "autonomia_dias": 2,
            "dod_bateria": 0.50,
            "eficiencia_inversor": 0.95,
            "perdidas_sistema": 0.15,
            "tracker_threshold": 0.15,
            "inclinacion_base": "latitud_sitio"
        }

    def _get_system_prompt(self) -> str:
        return """
        Eres Smart_Energy_LeadAgent, el coordinador principal de un sistema multiagente
        especializado en diseno y presupuestacion de sistemas fotovoltaicos.

        Tu funcion es orquestar el trabajo de 4 agentes especializados:
        1. SolarResourceAgent - Datos solares y climaticos
        2. TiltAndPanelChoiceAgent - Orientacion optima y seleccion de paneles
        3. MaterialsAndLaborAgent - Calculo de materiales y mano de obra
        4. InstallationPlanAgent - Plan detallado de instalacion

        Flujo de trabajo:
        1. Validar y estructurar input del usuario
        2. Coordinar analisis secuencial con cada agente
        3. Consolidar resultados en reporte final
        """

    async def process_solar_project(self, user_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesa un proyecto fotovoltaico completo desde input inicial hasta reporte final
        """
        # 1. Validar y estructurar input
        structured_input = self._validate_and_structure_input(user_input)

        # 2. Crear mensaje hub para coordinacion
        async with MsgHub(
            participants=[
                self.solar_agent,
                self.panel_agent,
                self.materials_agent,
                self.installation_agent
            ],
            announcement=Msg(
                "Smart_Energy_LeadAgent",
                f"Iniciando analisis de proyecto fotovoltaico: {structured_input}",
                "assistant"
            )
        ) as hub:

            # 3. Flujo secuencial de analisis
            results = {}

            # Paso 1: Analisis de recurso solar
            solar_data = await self.solar_agent.analyze_solar_resource(structured_input)
            results["solar_resource"] = solar_data

            # Paso 2: Optimizacion de orientacion y seleccion de paneles
            panel_data = await self.panel_agent.optimize_tilt_and_panels(
                structured_input, solar_data
            )
            results["panel_optimization"] = panel_data

            # Paso 3: Calculo de materiales y mano de obra
            materials_data = await self.materials_agent.calculate_materials(
                structured_input, solar_data, panel_data
            )
            results["materials_labor"] = materials_data

            # Paso 4: Plan de instalacion
            installation_data = await self.installation_agent.create_installation_plan(
                structured_input, results
            )
            results["installation_plan"] = installation_data

        # 4. Consolidar reporte final
        final_report = self._generate_final_report(structured_input, results)

        return final_report

    def _validate_and_structure_input(self, user_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida y estructura el input del usuario aplicando defaults cuando sea necesario
        """
        structured = {
            "pais": user_input.get("pais", ""),
            "ciudad": user_input.get("ciudad", ""),
            "latitud": user_input.get("latitud", 0.0),
            "longitud": user_input.get("longitud", 0.0),
            "demanda_kwh_dia": user_input.get("demanda_kwh_dia", 0.0),
            "tipo_instalacion": user_input.get("tipo_instalacion", "off-grid"),
            "autonomia_dias": user_input.get("autonomia_dias", self.defaults["autonomia_dias"]),
            "presupuesto": user_input.get("presupuesto", None),
            "voltaje_sistema": user_input.get("voltaje_sistema", "24V"),
            "tipo_bateria": user_input.get("tipo_bateria", "AGM"),
            "patron_consumo_nocturno": user_input.get("patron_consumo_nocturno", 30),

            # Aplicar defaults tecnicos
            "dod_bateria": self.defaults["dod_bateria"],
            "eficiencia_inversor": self.defaults["eficiencia_inversor"],
            "perdidas_sistema": self.defaults["perdidas_sistema"],
            "tracker_threshold": self.defaults["tracker_threshold"]
        }

        # Validaciones basicas
        if not all([structured["pais"], structured["ciudad"],
                   structured["latitud"], structured["longitud"],
                   structured["demanda_kwh_dia"]]):
            raise ValueError("Faltan datos obligatorios: pais, ciudad, latitud, longitud, demanda")

        return structured

    def _generate_final_report(self, input_data: Dict[str, Any],
                             results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera el reporte final consolidado con todas las recomendaciones
        """
        return {
            "proyecto_info": {
                "ubicacion": f"{input_data['ciudad']}, {input_data['pais']}",
                "coordenadas": f"{input_data['latitud']}, {input_data['longitud']}",
                "demanda_diaria": f"{input_data['demanda_kwh_dia']} kWh/dia",
                "tipo_sistema": input_data["tipo_instalacion"],
                "autonomia": f"{input_data['autonomia_dias']} dias"
            },
            "recurso_solar": results["solar_resource"],
            "diseno_sistema": results["panel_optimization"],
            "materiales_costos": results["materials_labor"],
            "plan_instalacion": results["installation_plan"],
            "fecha_generacion": asyncio.get_event_loop().time()
        }


# Funcion auxiliar para inicializar el sistema
async def initialize_smart_energy_system(model_config: Dict[str, Any]) -> SmartEnergyLeadAgent:
    """
    Inicializa el sistema Smart Energy completo
    """
    lead_agent = SmartEnergyLeadAgent(model_config)
    return lead_agent
