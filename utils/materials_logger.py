# -*- coding: utf-8 -*-
"""
Materials Logger - Sistema de logging especializado para cálculos de materiales
Permite rastrear todos los pasos de cálculo para debugging eficiente
"""

import logging
import json
import os
from datetime import datetime
from typing import Any, Dict, Optional

class MaterialsLogger:
    """
    Logger especializado para rastrear cálculos de materiales
    Registra inputs, outputs, cálculos intermedios y errores
    """

    def __init__(self, log_level=logging.DEBUG):
        # Crear directorio de logs si no existe
        os.makedirs('logs', exist_ok=True)

        # Configurar logger principal
        self.logger = logging.getLogger('materials_calculator')
        self.logger.setLevel(log_level)

        # Evitar duplicar handlers
        if not self.logger.handlers:
            # Handler para archivo detallado
            file_handler = logging.FileHandler('logs/materials_debug.log', encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)

            # Handler para consola (solo errores y warnings)
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.WARNING)

            # Formato detallado para archivo
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )

            # Formato simple para consola
            console_formatter = logging.Formatter(
                '%(levelname)s - %(funcName)s - %(message)s'
            )

            file_handler.setFormatter(file_formatter)
            console_handler.setFormatter(console_formatter)

            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)

    def log_function_start(self, function_name: str, input_data: Any):
        """Registra el inicio de una función con sus inputs"""
        try:
            input_str = json.dumps(input_data, indent=2, default=str)
        except:
            input_str = str(input_data)

        self.logger.info(f"🚀 [START] {function_name}")
        self.logger.debug(f"📥 [INPUT] {function_name}: {input_str}")

    def log_function_end(self, function_name: str, output_data: Any):
        """Registra el final de una función con sus outputs"""
        try:
            # Para outputs grandes, solo mostrar summary
            if isinstance(output_data, dict) and 'materials_by_category' in output_data:
                summary = {
                    'total_categories': len(output_data.get('materials_by_category', {})),
                    'total_cost': output_data.get('total_summary', {}).get('final_total', 0),
                    'total_items': output_data.get('total_summary', {}).get('total_items_count', 0)
                }
                output_str = json.dumps(summary, indent=2, default=str)
            else:
                output_str = json.dumps(output_data, indent=2, default=str)
        except:
            output_str = str(output_data)

        self.logger.info(f"✅ [END] {function_name}")
        self.logger.debug(f"📤 [OUTPUT] {function_name}: {output_str}")

    def log_calculation(self, step_name: str, formula: str, inputs: Dict, result: Any):
        """Registra un cálculo específico con su fórmula"""
        self.logger.debug(f"🧮 [CALC] {step_name}: {formula}")
        self.logger.debug(f"    Inputs: {inputs}")
        self.logger.debug(f"    Result: {result}")

    def log_validation(self, check_name: str, condition: str, result: bool, details: Optional[str] = None):
        """Registra validaciones importantes"""
        status = "✅ PASS" if result else "❌ FAIL"
        self.logger.info(f"🔍 [VALIDATION] {check_name}: {condition} → {status}")
        if details:
            self.logger.debug(f"    Details: {details}")

    def log_error(self, function_name: str, error_msg: str, input_data: Any = None, exception: Exception = None):
        """Registra errores con contexto completo"""
        self.logger.error(f"💥 [ERROR] {function_name}: {error_msg}")

        if input_data:
            try:
                input_str = json.dumps(input_data, indent=2, default=str)
                self.logger.error(f"📥 [ERROR_INPUT] {input_str}")
            except:
                self.logger.error(f"📥 [ERROR_INPUT] {str(input_data)}")

        if exception:
            self.logger.error(f"🔥 [EXCEPTION] {type(exception).__name__}: {str(exception)}")

    def log_warning(self, function_name: str, warning_msg: str, context: Any = None):
        """Registra advertencias importantes"""
        self.logger.warning(f"⚠️  [WARNING] {function_name}: {warning_msg}")
        if context:
            self.logger.debug(f"    Context: {context}")

    def log_debug_info(self, component: str, info: str, data: Any = None):
        """Registra información de debug general"""
        self.logger.debug(f"🔧 [DEBUG] {component}: {info}")
        if data:
            self.logger.debug(f"    Data: {data}")

# Crear instancia global del logger
materials_logger = MaterialsLogger()

def get_materials_logger() -> MaterialsLogger:
    """Obtener instancia del logger de materiales"""
    return materials_logger