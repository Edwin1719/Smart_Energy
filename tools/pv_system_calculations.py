# -*- coding: utf-8 -*-
"""
Photovoltaic System Calculations 2024
Formulas tecnicas precisas basadas en estandares internacionales:
- NEC 2023 (National Electrical Code)
- IEEE Standards
- IEC 61215 (Solar Panel Standards)
- Investigacion verificada 2024
"""

import math
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from enum import Enum

class BatteryType(Enum):
    LEAD_ACID = "lead_acid"
    AGM = "agm"
    LIFEPO4 = "lifepo4"
    LITHIUM_ION = "lithium_ion"

class SystemVoltage(Enum):
    V12 = 12
    V24 = 24
    V48 = 48

@dataclass
class SystemParameters:
    """Parametros del sistema fotovoltaico"""
    daily_energy_wh: float
    autonomy_days: int
    battery_type: BatteryType
    system_voltage: SystemVoltage
    installation_type: str  # "off-grid" | "on-grid" | "hybrid"

class PVSystemCalculator:
    """
    Calculadora precisa para sistemas fotovoltaicos
    Basada en formulas tecnicas actualizadas 2024
    """

    def __init__(self):
        # Factores tecnicos actualizados 2024
        self.dod_factors = {
            BatteryType.LEAD_ACID: 0.50,    # 50% seguro para vida util
            BatteryType.AGM: 0.60,           # 60% AGM mejor que plomo-acido
            BatteryType.LIFEPO4: 0.80,       # 80% optimo vida vs capacidad
            BatteryType.LITHIUM_ION: 0.90    # 90% conservador (vs 100% maximo)
        }

        self.system_efficiency = 0.85  # 85% eficiencia global tipica 2024
        self.inverter_efficiency = 0.95  # 95% inversores modernos
        self.charge_efficiency = 0.90   # 90% eficiencia carga baterias

        # Factores climaticos de temperatura
        self.temperature_factors = {
            "tropical": {"min": 1.05, "correction": 1.10},   # +5-10% mas calor
            "temperate": {"min": 1.15, "correction": 1.20},  # Condiciones estandar
            "cold": {"min": 1.20, "correction": 1.25},       # Climas frios
            "arctic": {"min": 1.25, "correction": 1.30}      # Condiciones extremas
        }

    def calculate_battery_bank(
        self,
        daily_energy_wh: float,
        autonomy_days: int,
        battery_type: BatteryType,
        system_voltage: SystemVoltage,
        climate_type: str = "temperate"
    ) -> Dict[str, Any]:
        """
        Calcula banco de baterias usando formula tecnica oficial

        Formula: Battery_Ah = (Daily_Wh x Days x Inefficiency) / (DoD x Voltage)
        Fuente: IEEE Standards, NEC 2023, Solar Industry Best Practices 2024
        """

        # Factores del tipo de bateria
        dod = self.dod_factors[battery_type]

        # Factor de ineficiencia del sistema (inversor + cableado + temperatura)
        inefficiency_factor = 1 / self.system_efficiency  # 1/0.85 = 1.176

        # Ajuste climatico
        climate_factor = self.temperature_factors.get(climate_type,
                                                    self.temperature_factors["temperate"])

        if climate_type in ["tropical", "hot"]:
            # Climas calientes: baterias funcionan mejor, menos ajuste
            temperature_adjustment = 0.95  # -5% ajuste
        elif climate_type in ["cold", "arctic"]:
            # Climas frios: capacidad reducida significativamente
            temperature_adjustment = 1.25  # +25% mas capacidad necesaria
        else:
            temperature_adjustment = 1.0   # Condiciones estandar

        # CALCULO PRINCIPAL
        required_wh = daily_energy_wh * autonomy_days * inefficiency_factor * temperature_adjustment
        battery_capacity_ah = required_wh / (dod * system_voltage.value)

        # Numero de baterias (tipicamente baterias de 100Ah o 200Ah)
        # Buscar configuracion optima serie/paralelo
        battery_configs = self._find_optimal_battery_configuration(
            battery_capacity_ah, system_voltage.value, battery_type
        )

        # Calculo de vida util esperada
        life_expectancy = self._calculate_battery_life_expectancy(
            battery_type, dod, climate_type
        )

        return {
            "capacity_required_ah": round(battery_capacity_ah, 1),
            "capacity_required_kwh": round(required_wh / 1000, 2),
            "system_voltage": system_voltage.value,
            "battery_type": battery_type.value,
            "depth_of_discharge": dod,
            "temperature_adjustment": round(temperature_adjustment, 2),
            "inefficiency_factor": round(inefficiency_factor, 2),
            "battery_configuration": battery_configs["recommended"],
            "alternative_configs": battery_configs["alternatives"],
            "life_expectancy_years": life_expectancy,
            "replacement_cost_factor": round(1.0 / life_expectancy, 3)
        }

    def calculate_charge_controller(
        self,
        panel_data: Dict[str, Any],
        system_voltage: SystemVoltage,
        climate_type: str = "temperate"
    ) -> Dict[str, Any]:
        """
        Dimensiona controlador de carga MPPT segun NEC 2023

        Formulas:
        - Controller_Current = Panel_Isc x 1.25 (NEC 690.8(A)(1))
        - Controller_Voltage = Panel_Voc x Temperature_Factor
        """

        num_panels = panel_data["dimensionado_preliminar"]["paneles_necesarios"]

        # Obtener parametros electricos del panel seleccionado
        # (Esto vendria del TiltAndPanelChoiceAgent mejorado)
        panel_specs = self._get_panel_electrical_specs(panel_data)

        # Corriente total del array
        array_isc = panel_specs["isc_a"] * num_panels

        # CALCULO NEC 2023: Factor seguridad 1.25 obligatorio
        controller_current_rating = array_isc * 1.25

        # Voltaje con correccion de temperatura
        temp_factor = self.temperature_factors[climate_type]["correction"]
        max_input_voltage = panel_specs["voc_v"] * temp_factor

        # Seleccionar controlador comercial estandar
        controller_selection = self._select_commercial_controller(
            controller_current_rating, max_input_voltage, system_voltage.value
        )

        return {
            "array_short_circuit_current": round(array_isc, 2),
            "required_current_rating": round(controller_current_rating, 1),
            "max_input_voltage": round(max_input_voltage, 1),
            "system_voltage": system_voltage.value,
            "temperature_factor": temp_factor,
            "controller_type": "MPPT",
            "recommended_controller": controller_selection,
            "safety_factor": 1.25,
            "nec_compliance": "NEC 2023 Section 690.8(A)(1)"
        }

    def calculate_inverter(
        self,
        daily_energy_wh: float,
        panel_data: Dict[str, Any],
        load_profile: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Dimensiona inversor segun carga y ratio DC/AC optimo 2024

        Formulas:
        - Continuous_Power = Peak_Load
        - DC/AC_Ratio = 1.25 (optimo eficiencia 2024)
        - Surge_Capacity = 2-3x continua (arranque motores)
        """

        system_kwp = panel_data["dimensionado_preliminar"]["potencia_total_kwp"]

        # Estimar carga pico si no se proporciona perfil detallado
        if not load_profile:
            # Regla practica: carga pico = 40-60% de energia diaria en horas pico
            estimated_peak_load = (daily_energy_wh * 0.5) / 4  # 4 horas pico tipicas
        else:
            estimated_peak_load = load_profile.get("peak_load_w", daily_energy_wh * 0.5 / 4)

        # RATIO DC/AC OPTIMO 2024: 1.25
        # Inversor puede ser menor que paneles para optimizar eficiencia
        optimal_inverter_power = system_kwp * 1000 / 1.25  # W

        # Verificar que cubra la carga pico
        recommended_continuous = max(estimated_peak_load, optimal_inverter_power)

        # Capacidad de surge para arranque de motores
        surge_capacity = recommended_continuous * 2.5  # 2.5x tipico

        # Seleccion comercial
        inverter_selection = self._select_commercial_inverter(
            recommended_continuous, surge_capacity, system_kwp
        )

        return {
            "estimated_peak_load_w": round(estimated_peak_load, 0),
            "optimal_continuous_power_w": round(optimal_inverter_power, 0),
            "recommended_continuous_w": round(recommended_continuous, 0),
            "surge_capacity_w": round(surge_capacity, 0),
            "dc_ac_ratio": round(system_kwp * 1000 / recommended_continuous, 2),
            "inverter_efficiency": self.inverter_efficiency,
            "recommended_inverter": inverter_selection,
            "inverter_type": "Pure Sine Wave MPPT",
            "grid_tie_compatible": True
        }

    def calculate_wiring(
        self,
        system_data: Dict[str, Any],
        installation_distances: Dict[str, float] = None
    ) -> Dict[str, Any]:
        """
        Calcula secciones de cableado segun corriente y caida de tension

        Formulas IEEE:
        - Voltage_Drop = (2 x Current x Distance x Resistance) / 1000
        - Max_Drop_DC = 3%, Max_Drop_AC = 5%
        """

        if not installation_distances:
            # Distancias tipicas por defecto
            installation_distances = {
                "panel_to_controller": 15,  # metros
                "controller_to_battery": 3,  # metros
                "battery_to_inverter": 2,   # metros
                "inverter_to_load": 25      # metros
            }

        wiring_calculations = {}

        # Obtener corrientes del sistema
        controller_data = system_data.get("controller", {})
        inverter_data = system_data.get("inverter", {})

        # 1. CABLEADO DC (Paneles -> Controlador)
        dc_current = controller_data.get("array_short_circuit_current", 10)  # A
        dc_voltage = system_data.get("system_voltage", 24)  # V

        dc_cable = self._calculate_cable_section(
            current_a=dc_current,
            distance_m=installation_distances["panel_to_controller"],
            voltage_v=dc_voltage,
            max_drop_percent=3.0,  # 3% maximo DC
            cable_type="DC"
        )

        # 2. CABLEADO AC (Inversor -> Cargas)
        ac_power = inverter_data.get("recommended_continuous_w", 2000)  # W
        ac_current = ac_power / 230  # A (230V tipico)

        ac_cable = self._calculate_cable_section(
            current_a=ac_current,
            distance_m=installation_distances["inverter_to_load"],
            voltage_v=230,
            max_drop_percent=5.0,  # 5% maximo AC
            cable_type="AC"
        )

        # 3. CABLEADO BATERIAS (Alta corriente, distancia corta)
        battery_current = ac_power / dc_voltage * 1.2  # Factor correccion inversor

        battery_cable = self._calculate_cable_section(
            current_a=battery_current,
            distance_m=installation_distances["battery_to_inverter"],
            voltage_v=dc_voltage,
            max_drop_percent=1.0,  # 1% muy bajo para baterias
            cable_type="Battery"
        )

        return {
            "dc_wiring": dc_cable,
            "ac_wiring": ac_cable,
            "battery_wiring": battery_cable,
            "installation_distances": installation_distances,
            "total_cable_cost_estimate": self._estimate_cable_costs(
                dc_cable, ac_cable, battery_cable
            )
        }

    # ===== METODOS AUXILIARES =====

    def _get_panel_electrical_specs(self, panel_data: Dict[str, Any]) -> Dict[str, str]:
        """Obtiene especificaciones electricas del panel seleccionado"""
        # Valores tipicos por tecnologia (se integraria con TiltAndPanelChoiceAgent)
        default_specs = {
            "isc_a": 11.5,      # Corriente cortocircuito tipica
            "voc_v": 48.7,      # Voltaje circuito abierto tipico
            "imp_a": 10.8,      # Corriente maxima potencia
            "vmp_v": 40.2       # Voltaje maxima potencia
        }

        # TODO: Integrar con datos reales del TiltAndPanelChoiceAgent
        return default_specs

    def _find_optimal_battery_configuration(
        self,
        required_ah: float,
        system_voltage: int,
        battery_type: BatteryType
    ) -> Dict[str, Any]:
        """Encuentra configuracion serie/paralelo optima"""

        # Capacidades comerciales estandar
        standard_capacities = [100, 150, 200, 300, 400]  # Ah

        configurations = []

        for capacity in standard_capacities:
            # Numero de baterias en paralelo
            parallel = math.ceil(required_ah / capacity)

            # Numero de baterias en serie (para voltaje del sistema)
            if battery_type == BatteryType.LEAD_ACID:
                battery_voltage = 12  # V tipico por bateria
            else:
                battery_voltage = 12  # V (simplificado)

            series = system_voltage // battery_voltage
            total_batteries = series * parallel
            total_capacity = capacity * parallel

            configurations.append({
                "battery_capacity_ah": capacity,
                "series": series,
                "parallel": parallel,
                "total_batteries": total_batteries,
                "total_capacity_ah": total_capacity,
                "over_capacity_percent": round((total_capacity - required_ah) / required_ah * 100, 1),
                "cost_factor": total_batteries  # Aproximacion
            })

        # Seleccionar configuracion mas eficiente (menor sobrecapacidad, menor costo)
        optimal = min(configurations,
                     key=lambda x: x["cost_factor"] if x["over_capacity_percent"] >= 0 else float('inf'))

        return {
            "recommended": optimal,
            "alternatives": configurations[:3]  # Top 3 opciones
        }

    def _calculate_battery_life_expectancy(
        self,
        battery_type: BatteryType,
        dod: float,
        climate_type: str
    ) -> int:
        """Calcula vida util esperada de baterias"""

        base_life = {
            BatteryType.LEAD_ACID: 5,     # 3-7 anos tipico
            BatteryType.AGM: 7,           # 5-9 anos
            BatteryType.LIFEPO4: 15,      # 10-20 anos
            BatteryType.LITHIUM_ION: 12   # 8-15 anos
        }

        # Factor por profundidad de descarga
        dod_penalty = 1.0 - (dod - 0.5) * 0.5 if dod > 0.5 else 1.0

        # Factor climatico
        climate_penalty = {
            "tropical": 0.85,    # -15% vida en calor
            "temperate": 1.0,    # Condiciones estandar
            "cold": 1.1,         # +10% vida en frio
            "arctic": 1.15       # +15% en frio extremo
        }.get(climate_type, 1.0)

        return round(base_life[battery_type] * dod_penalty * climate_penalty)

    def _select_commercial_controller(
        self,
        current_rating: float,
        max_voltage: float,
        system_voltage: int
    ) -> Dict[str, Any]:
        """Selecciona controlador MPPT comercial estandar"""

        # Controladores MPPT tipicos del mercado
        commercial_controllers = [
            {"current": 30, "voltage": 100, "price": 150},
            {"current": 40, "voltage": 100, "price": 200},
            {"current": 60, "voltage": 100, "price": 300},
            {"current": 80, "voltage": 150, "price": 450},
            {"current": 100, "voltage": 150, "price": 600}
        ]

        # Seleccionar el mas pequeno que cubra los requerimientos
        for controller in commercial_controllers:
            if (controller["current"] >= current_rating and
                controller["voltage"] >= max_voltage):
                return {
                    "model": f"MPPT {controller['current']}A/{controller['voltage']}V",
                    "current_rating": controller["current"],
                    "voltage_rating": controller["voltage"],
                    "estimated_price_usd": controller["price"],
                    "over_sizing_current": round(controller["current"] / current_rating, 2),
                    "features": ["MPPT", "LCD Display", "RS485", "Temperature Compensation"]
                }

        # Si ninguno es suficiente, usar el mas grande
        largest = commercial_controllers[-1]
        return {
            "model": f"MPPT {largest['current']}A/{largest['voltage']}V",
            "current_rating": largest["current"],
            "voltage_rating": largest["voltage"],
            "estimated_price_usd": largest["price"],
            "note": "Sistema requiere controlador de alta capacidad",
            "features": ["MPPT", "LCD Display", "RS485", "Temperature Compensation"]
        }

    def _select_commercial_inverter(
        self,
        continuous_power: float,
        surge_power: float,
        system_kwp: float
    ) -> Dict[str, Any]:
        """Selecciona inversor comercial apropiado"""

        # Inversores tipicos del mercado
        commercial_inverters = [
            {"power": 1000, "surge": 2000, "price": 300, "type": "Modified Sine"},
            {"power": 1500, "surge": 3000, "price": 450, "type": "Pure Sine"},
            {"power": 2000, "surge": 4000, "price": 600, "type": "Pure Sine MPPT"},
            {"power": 3000, "surge": 6000, "price": 900, "type": "Hybrid MPPT"},
            {"power": 5000, "surge": 10000, "price": 1500, "type": "Hybrid MPPT"}
        ]

        # Seleccionar apropiado
        for inverter in commercial_inverters:
            if (inverter["power"] >= continuous_power and
                inverter["surge"] >= surge_power):
                return {
                    "model": f"{inverter['type']} {inverter['power']}W",
                    "continuous_power_w": inverter["power"],
                    "surge_power_w": inverter["surge"],
                    "estimated_price_usd": inverter["price"],
                    "efficiency": "95-97%",
                    "features": ["Pure Sine Wave", "MPPT", "Grid-Tie Capable", "Remote Monitoring"]
                }

        # Si ninguno es suficiente, usar el mas grande
        largest = commercial_inverters[-1]
        return {
            "model": f"{largest['type']} {largest['power']}W",
            "continuous_power_w": largest["power"],
            "surge_power_w": largest["surge"],
            "estimated_price_usd": largest["price"],
            "note": "Sistema requiere inversor de alta potencia",
            "features": ["Pure Sine Wave", "MPPT", "Grid-Tie Capable", "Remote Monitoring"]
        }

    def _calculate_cable_section(
        self,
        current_a: float,
        distance_m: float,
        voltage_v: float,
        max_drop_percent: float,
        cable_type: str
    ) -> Dict[str, Any]:
        """Calcula seccion de cable por caida de tension"""

        # Resistividad del cobre: 0.0178 mm2/m
        copper_resistivity = 0.0178

        # Maxima caida de tension permitida
        max_drop_v = voltage_v * max_drop_percent / 100

        # Seccion minima por caida de tension (ida y vuelta)
        # V_drop = (2 x I x L x ) / S  ->  S = (2 x I x L x ) / V_drop
        min_section_mm2 = (2 * current_a * distance_m * copper_resistivity) / max_drop_v

        # Secciones comerciales estandar AWG/mm2
        standard_sections = [
            {"awg": 18, "mm2": 0.75, "max_current": 6},
            {"awg": 16, "mm2": 1.5, "max_current": 10},
            {"awg": 14, "mm2": 2.5, "max_current": 16},
            {"awg": 12, "mm2": 4.0, "max_current": 25},
            {"awg": 10, "mm2": 6.0, "max_current": 32},
            {"awg": 8, "mm2": 10.0, "max_current": 50},
            {"awg": 6, "mm2": 16.0, "max_current": 63},
            {"awg": 4, "mm2": 25.0, "max_current": 80},
            {"awg": 2, "mm2": 35.0, "max_current": 100}
        ]

        # Seleccionar seccion comercial apropiada
        for section in standard_sections:
            if (section["mm2"] >= min_section_mm2 and
                section["max_current"] >= current_a):

                actual_drop = (2 * current_a * distance_m * copper_resistivity) / section["mm2"]
                actual_drop_percent = (actual_drop / voltage_v) * 100

                return {
                    "cable_type": cable_type,
                    "current_a": round(current_a, 1),
                    "distance_m": distance_m,
                    "voltage_v": voltage_v,
                    "min_section_mm2": round(min_section_mm2, 2),
                    "selected_awg": section["awg"],
                    "selected_mm2": section["mm2"],
                    "max_current_rating": section["max_current"],
                    "actual_voltage_drop_percent": round(actual_drop_percent, 2),
                    "voltage_drop_compliance": actual_drop_percent <= max_drop_percent
                }

        # Si ninguna seccion es suficiente
        largest = standard_sections[-1]
        return {
            "cable_type": cable_type,
            "selected_awg": largest["awg"],
            "selected_mm2": largest["mm2"],
            "note": "Requiere cable de muy alta seccion o multiples cables en paralelo",
            "voltage_drop_compliance": False
        }

    def _estimate_cable_costs(
        self,
        dc_cable: Dict[str, Any],
        ac_cable: Dict[str, Any],
        battery_cable: Dict[str, Any]
    ) -> Dict[str, float]:
        """Estima costos de cableado"""

        # Precios aproximados USD/metro por seccion
        cable_prices = {
            1.5: 2.0, 2.5: 2.5, 4.0: 3.5, 6.0: 5.0,
            10.0: 7.0, 16.0: 12.0, 25.0: 18.0, 35.0: 25.0
        }

        dc_cost = cable_prices.get(dc_cable.get("selected_mm2", 4.0), 5.0) * dc_cable.get("distance_m", 15)
        ac_cost = cable_prices.get(ac_cable.get("selected_mm2", 2.5), 3.0) * ac_cable.get("distance_m", 25)
        battery_cost = cable_prices.get(battery_cable.get("selected_mm2", 16.0), 12.0) * battery_cable.get("distance_m", 2)

        return {
            "dc_cable_cost": round(dc_cost, 2),
            "ac_cable_cost": round(ac_cost, 2),
            "battery_cable_cost": round(battery_cost, 2),
            "total_cable_cost": round(dc_cost + ac_cost + battery_cost, 2)
        }