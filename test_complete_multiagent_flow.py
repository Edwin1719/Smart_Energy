# -*- coding: utf-8 -*-
"""
Test Integral del Sistema Multiagente Smart Energy
Prueba completa del flujo desde input inicial hasta reporte final, 
alineado con la ejecución de la aplicación principal.
"""

import asyncio
import json
import time
from typing import Dict, Any
from examples.caso_tunja_colombia import CASO_TUNJA
from examples.caso_santiago_chile import CASO_SANTIAGO

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.lead_agent import SmartEnergyLeadAgent

import os

class SmartEnergyFlowTester:
    """
    Tester integral que usa el Lead Agent para validar el flujo completo,
    exactamente como lo hacen las aplicaciones principales (streamlit, main).
    """

    def __init__(self):
        # Configuracion de modelo para agentes
        self.model_config = {
            "model_name": "gpt-4o-mini",
            "api_key": os.getenv("OPENAI_API_KEY"),
            "stream": False,
            "generate_kwargs": {
                "temperature": 0.1
            }
        }

    def print_header(self, title: str, char: str = "="):
        print(f"\n{char * 80}")
        print(f"{title.center(80)}")
        print(f"{char * 80}")

    async def test_complete_flow(self, project_case: Dict[str, Any], case_name: str):
        """
        Test del flujo completo llamando únicamente al Lead Agent.
        """
        self.print_header(f"TEST DE FLUJO COMPLETO - CASO {case_name}")
        start_time = time.time()

        try:
            # 1. Inicializar el Lead Agent (igual que en main.py y streamlit_app.py)
            print("\n[PASO 1] Inicializando SmartEnergyLeadAgent...")
            lead_agent = SmartEnergyLeadAgent(self.model_config)
            print("[OK] Agente principal inicializado.")

            # 2. Preparar los datos de entrada
            print("\n[PASO 2] Preparando datos de entrada...")
            # La estructura de project_case ya es la correcta, no necesita simulación
            project_input = {
                "pais": project_case['ubicacion']['pais'],
                "ciudad": project_case['ubicacion']['ciudad'],
                "latitud": project_case['ubicacion']['latitud'],
                "longitud": project_case['ubicacion']['longitud'],
                "demanda_kwh_dia": project_case['demanda_energetica']['demanda_kwh_dia'],
                "tipo_instalacion": project_case['caracteristicas_sistema']['tipo_instalacion'],
                "autonomia_dias": project_case['caracteristicas_sistema']['autonomia_dias'],
                "presupuesto": project_case['restricciones'].get('presupuesto_max_usd')
            }
            print(f"[OK] Datos para {case_name} preparados.")

            # 3. Ejecutar el proceso completo a través del Lead Agent
            print("\n[PASO 3] Ejecutando el flujo completo de agentes...")
            final_report = await lead_agent.process_solar_project(project_input)
            elapsed_time = time.time() - start_time
            print(f"[OK] Flujo completado en {elapsed_time:.2f} segundos.")

            # 4. Validar y mostrar el resultado
            print("\n[PASO 4] Validando y mostrando el resultado...")
            if final_report and isinstance(final_report, dict) and "resumen_final" in final_report:
                print("[EXITO] El reporte final parece completo y bien estructurado.")
                self.print_executive_summary(final_report)
                return final_report
            else:
                print("[FALLO] El reporte final está vacío o tiene un formato incorrecto.")
                print("Resultado recibido:", final_report)
                return None

        except Exception as e:
            print(f"[ERROR] El flujo completo del test falló con una excepción: {e}")
            import traceback
            traceback.print_exc()
            return None

    def print_executive_summary(self, report: Dict[str, Any]):
        """Imprime un resumen ejecutivo del reporte final."""
        print("\n" + "-" * 30 + " RESUMEN EJECUTIVO " + "-" * 30)
        try:
            resumen = report.get("resumen_final", {})
            costo = resumen.get('costo_total_usd', 0)
            tiempo = resumen.get('tiempo_instalacion_dias', 'N/A')
            print(f"Ubicación: {report.get('proyecto_info', {}).get('ubicacion', 'N/A')}")
            print(f"Costo Total del Proyecto: ${costo:,.2f} USD")
            print(f"Tiempo Estimado de Instalación: {tiempo} días")
            print("-" * 80)
        except Exception as e:
            print(f"No se pudo imprimir el resumen. Error: {e}")

async def main():
    """Función principal del test integral"""
    tester = SmartEnergyFlowTester()

    tester.print_header("SISTEMA MULTIAGENTE SMART ENERGY - TEST ALINEADO CON APP PRINCIPAL")

    # Test con caso Tunja Colombia
    tunja_result = await tester.test_complete_flow(CASO_TUNJA, "TUNJA COLOMBIA")

    # Test con caso Santiago Chile
    santiago_result = await tester.test_complete_flow(CASO_SANTIAGO, "SANTIAGO CHILE")

    tester.print_header("RESUMEN FINAL DEL TEST INTEGRAL")
    if tunja_result and santiago_result:
        print("[EXITO TOTAL] Ambos casos de prueba se ejecutaron y devolvieron un resultado.")
    else:
        print("[FALLO PARCIAL] Al menos uno de los casos de prueba no devolvió un resultado válido.")

if __name__ == "__main__":
    print("INICIANDO TEST INTEGRAL DEL SISTEMA MULTIAGENTE")
    asyncio.run(main())
