# -*- coding: utf-8 -*-
"""
Complete Materials Calculator 2024
Lista exhaustiva y calculos especificos para todos los materiales
necesarios en instalaciones fotovoltaicas, segun normativas:
- RETIE (Colombia)
- NEC 2023 (International)
- IEC 61215 (Solar Standards)
- IEEE Standards (Electrical)
"""

import math
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from enum import Enum

class InstallationType(Enum):
    OFF_GRID = "off-grid"
    ON_GRID = "on-grid"
    HYBRID = "hybrid"

class MountingType(Enum):
    ROOF_FIXED = "roof_fixed"
    ROOF_BALLAST = "roof_ballast"
    GROUND_FIXED = "ground_fixed"
    GROUND_TRACKING = "ground_tracking"
    POLE_MOUNT = "pole_mount"

@dataclass
class MaterialItem:
    """Estructura para cada material"""
    name: str
    quantity: float
    unit: str
    unit_price_usd: float
    total_price_usd: float
    category: str
    mandatory: bool
    regulation_source: str
    calculation_method: str

class CompleteMaterialsCalculator:
    """
    Calculadora exhaustiva de materiales para sistemas fotovoltaicos
    Incluye TODOS los componentes necesarios segun normativas
    """

    def __init__(self):
        # Precios base por region (actualizables)
        self.regional_prices = {
            "Colombia": {"factor": 1.0, "iva": 0.19, "transport": 0.08},
            "Chile": {"factor": 1.15, "iva": 0.19, "transport": 0.06},
            "Mexico": {"factor": 0.95, "iva": 0.16, "transport": 0.10}
        }

        # Factores de instalacion
        self.installation_factors = {
            MountingType.ROOF_FIXED: {"complexity": 1.0, "extra_materials": 0.05},
            MountingType.GROUND_FIXED: {"complexity": 1.2, "extra_materials": 0.15},
            MountingType.GROUND_TRACKING: {"complexity": 1.8, "extra_materials": 0.25}
        }

    def calculate_complete_materials_list(
        self,
        system_data: Dict[str, Any],
        installation_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula lista COMPLETA de materiales para instalacion FV
        """

        materials_list = {}

        # Importar logger para debugging crítico
        try:
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from utils.materials_logger import get_materials_logger
            logger = get_materials_logger()
        except Exception:
            logger = None

        # Extraer parametros del sistema
        num_panels = system_data.get("num_panels", 0)
        system_kwp = system_data.get("system_kwp", 0)
        installation_type = InstallationType(system_data.get("installation_type", "off-grid"))
        mounting_type = MountingType(installation_config.get("mounting_type", "roof_fixed"))
        country = installation_config.get("country", "Colombia")

        # LOG CRÍTICO: Verificar parámetros extraídos
        if logger:
            logger.log_validation("calculate_complete_materials_list_params",
                f"num_panels={num_panels}, system_kwp={system_kwp}",
                num_panels > 0,
                f"system_data keys: {list(system_data.keys())}"
            )

            if num_panels <= 0:
                logger.log_error("calculate_complete_materials_list",
                    f"CRITICAL: num_panels={num_panels} es inválido",
                    {"system_data": system_data, "installation_config": installation_config}
                )

        # 1. COMPONENTES PRINCIPALES (ya implementados)
        materials_list["main_components"] = self._get_main_components(system_data)

        # 2. ESTRUCTURA Y MONTAJE COMPLETA
        materials_list["mounting_structure"] = self._calculate_mounting_structure(
            num_panels, mounting_type, country
        )

        # 3. SISTEMA DE PUESTA A TIERRA (CRITICO)
        materials_list["grounding_system"] = self._calculate_grounding_system(
            num_panels, system_kwp, country, installation_type
        )

        # 4. PROTECCIONES ELECTRICAS COMPLETAS
        materials_list["electrical_protection"] = self._calculate_electrical_protection(
            system_data, installation_type, country
        )

        # 5. CANALIZACION Y ORGANIZACION
        materials_list["conduit_organization"] = self._calculate_conduit_system(
            num_panels, system_kwp, mounting_type, installation_config
        )

        # 6. MEDICION Y MONITOREO
        materials_list["metering_monitoring"] = self._calculate_metering_monitoring(
            system_kwp, installation_type, country
        )

        # 7. CONECTORES Y TERMINALES
        materials_list["connectors_terminals"] = self._calculate_connectors_terminals(
            num_panels, system_data
        )

        # 8. MATERIALES DE INSTALACION
        materials_list["installation_materials"] = self._calculate_installation_materials(
            num_panels, mounting_type, installation_config
        )

        # 9. HERRAMIENTAS ESPECIALIZADAS
        materials_list["specialized_tools"] = self._calculate_specialized_tools(
            system_kwp, installation_type
        )

        # 10. COMPONENTES ESPECIFICOS POR TIPO
        if installation_type == InstallationType.OFF_GRID:
            materials_list["off_grid_specific"] = self._calculate_off_grid_specific(system_data)
        elif installation_type == InstallationType.ON_GRID:
            materials_list["on_grid_specific"] = self._calculate_on_grid_specific(system_data, country)

        # Calcular costos totales por categoria
        total_summary = self._calculate_total_summary(materials_list, country)

        return {
            "materials_by_category": materials_list,
            "total_summary": total_summary,
            "calculation_compliance": self._get_compliance_info(country, installation_type),
            "material_count_stats": self._get_material_stats(materials_list)
        }

    def _calculate_mounting_structure(
        self,
        num_panels: int,
        mounting_type: MountingType,
        country: str
    ) -> List[MaterialItem]:
        """Estructura de montaje completa"""

        # Logger para debugging
        try:
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from utils.materials_logger import get_materials_logger
            logger = get_materials_logger()
            logger.log_function_start("_calculate_mounting_structure", {
                "num_panels": num_panels,
                "mounting_type": mounting_type.value,
                "country": country
            })
        except Exception:
            logger = None

        materials = []
        price_factor = self.regional_prices[country]["factor"]

        if mounting_type == MountingType.ROOF_FIXED:
            # Rieles de aluminio
            rail_length_per_panel = 2.2  # metros
            total_rail_length = num_panels * rail_length_per_panel

            # LOG CRÍTICO del cálculo
            if logger:
                logger.log_calculation("rieles_aluminio",
                    f"{num_panels} paneles × {rail_length_per_panel}m/panel",
                    {
                        "num_panels": num_panels,
                        "rail_length_per_panel": rail_length_per_panel,
                        "expected_result": "15.4m para 7 paneles"
                    },
                    total_rail_length
                )

            materials.append(MaterialItem(
                name="Rieles de aluminio 40x40mm",
                quantity=total_rail_length,
                unit="metros",
                unit_price_usd=15 * price_factor,
                total_price_usd=total_rail_length * 15 * price_factor,
                category="mounting_structure",
                mandatory=True,
                regulation_source="IEC 61215",
                calculation_method="2.2m por panel"
            ))

            # Ganchos de tejado
            hooks_per_panel = 4
            total_hooks = num_panels * hooks_per_panel
            materials.append(MaterialItem(
                name="Ganchos de tejado con tornillo",
                quantity=total_hooks,
                unit="unidades",
                unit_price_usd=8 * price_factor,
                total_price_usd=total_hooks * 8 * price_factor,
                category="mounting_structure",
                mandatory=True,
                regulation_source="Norma de techos",
                calculation_method="4 puntos de fijacion por panel"
            ))

            # End caps (terminales de rieles)
            end_caps = num_panels * 2  # 2 por panel tipico
            materials.append(MaterialItem(
                name="Terminales de rieles (End Caps)",
                quantity=end_caps,
                unit="unidades",
                unit_price_usd=3 * price_factor,
                total_price_usd=end_caps * 3 * price_factor,
                category="mounting_structure",
                mandatory=True,
                regulation_source="Instalacion estandar",
                calculation_method="2 terminales por panel"
            ))

            # Abrazaderas intermedias
            mid_clamps = num_panels * 2  # Entre paneles
            materials.append(MaterialItem(
                name="Abrazaderas intermedias",
                quantity=mid_clamps,
                unit="unidades",
                unit_price_usd=4 * price_factor,
                total_price_usd=mid_clamps * 4 * price_factor,
                category="mounting_structure",
                mandatory=True,
                regulation_source="Fijacion mecanica",
                calculation_method="2 abrazaderas por panel"
            ))

            # Abrazaderas de extremo
            end_clamps = num_panels * 2  # Extremos del array
            materials.append(MaterialItem(
                name="Abrazaderas de extremo",
                quantity=end_clamps,
                unit="unidades",
                unit_price_usd=5 * price_factor,
                total_price_usd=end_clamps * 5 * price_factor,
                category="mounting_structure",
                mandatory=True,
                regulation_source="Sujecion segura",
                calculation_method="2 abrazaderas por panel"
            ))

        elif mounting_type == MountingType.GROUND_FIXED:
            # Estructura de suelo mas robusta
            materials.extend(self._calculate_ground_mounting(num_panels, price_factor))

        return materials

    def _calculate_grounding_system(
        self,
        num_panels: int,
        system_kwp: float,
        country: str,
        installation_type: InstallationType
    ) -> List[MaterialItem]:
        """Sistema de puesta a tierra segun RETIE/NEC"""

        materials = []
        price_factor = self.regional_prices[country]["factor"]

        # Electrodo de tierra principal
        materials.append(MaterialItem(
            name="Electrodo de tierra (varilla copperweld)",
            quantity=2,  # Minimo 2 electrodos
            unit="unidades",
            unit_price_usd=45 * price_factor,
            total_price_usd=2 * 45 * price_factor,
            category="grounding",
            mandatory=True,
            regulation_source="RETIE Art. 15" if country == "Colombia" else "NEC 250.52",
            calculation_method="Minimo 2 electrodos separados 1.8m"
        ))

        # Conductor de puesta a tierra
        # Cable desnudo de cobre - seccion segun corriente de cortocircuito
        grounding_cable_length = num_panels * 3 + 20  # 3m por panel + conexiones
        cable_section = 16 if system_kwp < 5 else 25  # mm2

        materials.append(MaterialItem(
            name=f"Cable de tierra desnudo {cable_section}mm2 Cu",
            quantity=grounding_cable_length,
            unit="metros",
            unit_price_usd=6 * price_factor if cable_section == 16 else 8 * price_factor,
            total_price_usd=grounding_cable_length * (6 if cable_section == 16 else 8) * price_factor,
            category="grounding",
            mandatory=True,
            regulation_source="RETIE Tabla 15.1" if country == "Colombia" else "NEC 250.122",
            calculation_method=f"3m por panel + conexiones, seccion {cable_section}mm2"
        ))

        # Conectores de tierra para paneles
        grounding_clips = num_panels * 4  # 4 clips por panel
        materials.append(MaterialItem(
            name="Clips de tierra para marcos de paneles",
            quantity=grounding_clips,
            unit="unidades",
            unit_price_usd=3 * price_factor,
            total_price_usd=grounding_clips * 3 * price_factor,
            category="grounding",
            mandatory=True,
            regulation_source="Conexion equipotencial",
            calculation_method="4 clips por panel"
        ))

        # Pletina de conexion equipotencial
        materials.append(MaterialItem(
            name="Barra equipotencial de cobre",
            quantity=1,
            unit="unidad",
            unit_price_usd=85 * price_factor,
            total_price_usd=85 * price_factor,
            category="grounding",
            mandatory=True,
            regulation_source="RETIE Art. 15.3",
            calculation_method="Una barra principal"
        ))

        # Conectores de compresion
        compression_connectors = 6  # Para conexiones principales
        materials.append(MaterialItem(
            name="Conectores de compresion Cu-Cu",
            quantity=compression_connectors,
            unit="unidades",
            unit_price_usd=12 * price_factor,
            total_price_usd=compression_connectors * 12 * price_factor,
            category="grounding",
            mandatory=True,
            regulation_source="Conexiones permanentes",
            calculation_method="6 conectores principales"
        ))

        return materials

    def _calculate_electrical_protection(
        self,
        system_data: Dict[str, Any],
        installation_type: InstallationType,
        country: str
    ) -> List[MaterialItem]:
        """Protecciones electricas completas segun normativa"""

        materials = []
        price_factor = self.regional_prices[country]["factor"]

        system_kwp = system_data.get("system_kwp", 0)
        num_panels = system_data.get("num_panels", 0)

        # Fusibles DC por string
        # Calculo: corriente string x 1.56 (factor NEC)
        string_current = 12  # A tipico por string
        fuse_rating = math.ceil(string_current * 1.56)
        num_strings = math.ceil(num_panels / 2)  # 2 paneles por string tipico

        materials.append(MaterialItem(
            name=f"Fusibles DC {fuse_rating}A gPV (para strings)",
            quantity=num_strings,
            unit="unidades",
            unit_price_usd=18 * price_factor,
            total_price_usd=num_strings * 18 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="NEC 690.9(A)",
            calculation_method=f"1 fusible por string, {fuse_rating}A = Istring x 1.56"
        ))

        # Portafusibles DC
        materials.append(MaterialItem(
            name="Portafusibles DC 1000V",
            quantity=num_strings,
            unit="unidades",
            unit_price_usd=25 * price_factor,
            total_price_usd=num_strings * 25 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="Proteccion individual",
            calculation_method="1 portafusibles por string"
        ))

        # Seccionador DC general
        dc_disconnect_current = num_strings * string_current * 1.25
        materials.append(MaterialItem(
            name=f"Seccionador DC {int(dc_disconnect_current)}A 1000V",
            quantity=1,
            unit="unidad",
            unit_price_usd=180 * price_factor,
            total_price_usd=180 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="NEC 690.13",
            calculation_method="Corriente total strings x 1.25"
        ))

        # Protector de sobretension DC
        materials.append(MaterialItem(
            name="Protector sobretension DC Clase II",
            quantity=1,
            unit="unidad",
            unit_price_usd=220 * price_factor,
            total_price_usd=220 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="NEC 690.35",
            calculation_method="Proteccion array completo"
        ))

        # Protecciones AC
        ac_current = system_kwp * 1000 / 230 * 1.25  # Corriente AC con factor
        ac_breaker_rating = math.ceil(ac_current / 10) * 10  # Redondear a multiplo de 10

        materials.append(MaterialItem(
            name=f"Interruptor automatico AC {ac_breaker_rating}A",
            quantity=1,
            unit="unidad",
            unit_price_usd=85 * price_factor,
            total_price_usd=85 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="Proteccion AC principal",
            calculation_method=f"P_AC / V_AC x 1.25 = {ac_breaker_rating}A"
        ))

        # Protector de sobretension AC
        materials.append(MaterialItem(
            name="Protector sobretension AC Clase II",
            quantity=1,
            unit="unidad",
            unit_price_usd=150 * price_factor,
            total_price_usd=150 * price_factor,
            category="electrical_protection",
            mandatory=True,
            regulation_source="Proteccion red electrica",
            calculation_method="Proteccion lado AC"
        ))

        return materials

    def _calculate_conduit_system(
        self,
        num_panels: int,
        system_kwp: float,
        mounting_type: MountingType,
        installation_config: Dict[str, Any]
    ) -> List[MaterialItem]:
        """Sistema de canalizacion y organizacion"""

        materials = []
        country = installation_config.get("country", "Colombia")
        price_factor = self.regional_prices[country]["factor"]

        # Distancias tipicas
        panel_to_inverter_distance = installation_config.get("distances", {}).get("panel_to_inverter", 25)

        # Tuberia conduit para DC
        conduit_dc_length = panel_to_inverter_distance + num_panels * 2  # 2m por panel + distancia
        conduit_diameter = "25mm" if system_kwp < 5 else "32mm"
        conduit_price = 8 if system_kwp < 5 else 12

        materials.append(MaterialItem(
            name=f"Tuberia conduit PVC {conduit_diameter}",
            quantity=conduit_dc_length,
            unit="metros",
            unit_price_usd=conduit_price * price_factor,
            total_price_usd=conduit_dc_length * conduit_price * price_factor,
            category="conduit_organization",
            mandatory=True,
            regulation_source="Proteccion mecanica cables",
            calculation_method="Distancia + 2m por panel"
        ))

        # Cajas de conexion
        junction_boxes = math.ceil(num_panels / 4)  # 1 caja cada 4 paneles
        materials.append(MaterialItem(
            name="Cajas de conexion IP65",
            quantity=junction_boxes,
            unit="unidades",
            unit_price_usd=35 * price_factor,
            total_price_usd=junction_boxes * 35 * price_factor,
            category="conduit_organization",
            mandatory=True,
            regulation_source="Conexiones protegidas",
            calculation_method="1 caja cada 4 paneles"
        ))

        # Prensacables (Cable glands)
        cable_glands = junction_boxes * 4  # 4 entradas por caja
        materials.append(MaterialItem(
            name="Prensacables (Cable Glands) M20",
            quantity=cable_glands,
            unit="unidades",
            unit_price_usd=4 * price_factor,
            total_price_usd=cable_glands * 4 * price_factor,
            category="conduit_organization",
            mandatory=True,
            regulation_source="Entrada estanca cables",
            calculation_method="4 glands por caja"
        ))

        # Abrazaderas para conduit
        conduit_clamps = math.ceil(conduit_dc_length / 1.5)  # Cada 1.5m
        materials.append(MaterialItem(
            name="Abrazaderas para conduit",
            quantity=conduit_clamps,
            unit="unidades",
            unit_price_usd=2 * price_factor,
            total_price_usd=conduit_clamps * 2 * price_factor,
            category="conduit_organization",
            mandatory=True,
            regulation_source="Sujecion tuberia",
            calculation_method="1 abrazadera cada 1.5m"
        ))

        # Organizadores de cables
        cable_organizers = num_panels
        materials.append(MaterialItem(
            name="Organizadores de cables por panel",
            quantity=cable_organizers,
            unit="unidades",
            unit_price_usd=6 * price_factor,
            total_price_usd=cable_organizers * 6 * price_factor,
            category="conduit_organization",
            mandatory=False,
            regulation_source="Instalacion ordenada",
            calculation_method="1 organizador por panel"
        ))

        return materials

    def _calculate_metering_monitoring(
        self,
        system_kwp: float,
        installation_type: InstallationType,
        country: str
    ) -> List[MaterialItem]:
        """Sistema de medicion y monitoreo"""

        materials = []
        price_factor = self.regional_prices[country]["factor"]

        if installation_type == InstallationType.ON_GRID:
            # Medidor bidireccional (obligatorio on-grid)
            materials.append(MaterialItem(
                name="Medidor bidireccional (net metering)",
                quantity=1,
                unit="unidad",
                unit_price_usd=450 * price_factor,
                total_price_usd=450 * price_factor,
                category="metering_monitoring",
                mandatory=True,
                regulation_source="CREG 030/2018" if country == "Colombia" else "Regulacion local",
                calculation_method="Obligatorio sistemas on-grid"
            ))

        # Monitor de sistema (todos los tipos)
        materials.append(MaterialItem(
            name="Monitor de sistema con display",
            quantity=1,
            unit="unidad",
            unit_price_usd=300 * price_factor,
            total_price_usd=300 * price_factor,
            category="metering_monitoring",
            mandatory=False,
            regulation_source="Recomendacion tecnica",
            calculation_method="Monitoreo de performance"
        ))

        # Sistema de monitoreo remoto
        materials.append(MaterialItem(
            name="Gateway monitoreo remoto WiFi",
            quantity=1,
            unit="unidad",
            unit_price_usd=200 * price_factor,
            total_price_usd=200 * price_factor,
            category="metering_monitoring",
            mandatory=False,
            regulation_source="Valor agregado",
            calculation_method="Monitoreo desde app movil"
        ))

        # Sensor de temperatura para paneles
        materials.append(MaterialItem(
            name="Sensor de temperatura paneles",
            quantity=1,
            unit="unidad",
            unit_price_usd=85 * price_factor,
            total_price_usd=85 * price_factor,
            category="metering_monitoring",
            mandatory=False,
            regulation_source="Optimizacion rendimiento",
            calculation_method="Monitoreo termico"
        ))

        return materials

    def _calculate_connectors_terminals(
        self,
        num_panels: int,
        system_data: Dict[str, Any]
    ) -> List[MaterialItem]:
        """Conectores y terminales completos"""

        materials = []

        # Conectores MC4 (estandar paneles)
        # Cada panel: 2 conectores (+ y -)
        mc4_connectors = num_panels * 2
        materials.append(MaterialItem(
            name="Conectores MC4 macho/hembra",
            quantity=mc4_connectors,
            unit="unidades",
            unit_price_usd=3.5,
            total_price_usd=mc4_connectors * 3.5,
            category="connectors_terminals",
            mandatory=True,
            regulation_source="Estandar MC4 IEC",
            calculation_method="2 conectores por panel"
        ))

        # Conectores Y para strings
        y_connectors = math.ceil(num_panels / 2)  # Conectores Y para paralelos
        materials.append(MaterialItem(
            name="Conectores Y MC4 para strings",
            quantity=y_connectors,
            unit="unidades",
            unit_price_usd=8,
            total_price_usd=y_connectors * 8,
            category="connectors_terminals",
            mandatory=True,
            regulation_source="Conexion strings",
            calculation_method="1 conector Y cada 2 paneles"
        ))

        # Terminales de compresion para cables de potencia
        compression_terminals = 8  # Terminales principales
        materials.append(MaterialItem(
            name="Terminales compresion Cu 16mm2",
            quantity=compression_terminals,
            unit="unidades",
            unit_price_usd=4,
            total_price_usd=compression_terminals * 4,
            category="connectors_terminals",
            mandatory=True,
            regulation_source="Conexiones permanentes",
            calculation_method="8 terminales principales"
        ))

        # Conectores para baterias (si off-grid)
        if system_data.get("installation_type") == "off-grid":
            battery_terminals = 4  # Conectores para banco baterias
            materials.append(MaterialItem(
                name="Terminales para baterias tipo Anderson",
                quantity=battery_terminals,
                unit="unidades",
                unit_price_usd=12,
                total_price_usd=battery_terminals * 12,
                category="connectors_terminals",
                mandatory=True,
                regulation_source="Conexion segura baterias",
                calculation_method="4 terminales banco baterias"
            ))

        return materials

    def _calculate_installation_materials(
        self,
        num_panels: int,
        mounting_type: MountingType,
        installation_config: Dict[str, Any]
    ) -> List[MaterialItem]:
        """Materiales auxiliares de instalacion"""

        materials = []
        country = installation_config.get("country", "Colombia")
        price_factor = self.regional_prices[country]["factor"]

        # Sellantes y impermeabilizacion
        sealant_tubes = math.ceil(num_panels / 5)  # 1 tubo cada 5 paneles
        materials.append(MaterialItem(
            name="Sellante de silicona estructural",
            quantity=sealant_tubes,
            unit="tubos",
            unit_price_usd=15 * price_factor,
            total_price_usd=sealant_tubes * 15 * price_factor,
            category="installation_materials",
            mandatory=True,
            regulation_source="Impermeabilizacion",
            calculation_method="1 tubo cada 5 paneles"
        ))

        # Cinta aislante profesional
        electrical_tape_rolls = 3  # Rolls necesarios
        materials.append(MaterialItem(
            name="Cinta aislante profesional 3M",
            quantity=electrical_tape_rolls,
            unit="rollos",
            unit_price_usd=8 * price_factor,
            total_price_usd=electrical_tape_rolls * 8 * price_factor,
            category="installation_materials",
            mandatory=True,
            regulation_source="Aislamiento conexiones",
            calculation_method="3 rollos por instalacion"
        ))

        # Etiquetas de identificacion
        labels_sheets = 2  # Hojas de etiquetas
        materials.append(MaterialItem(
            name="Etiquetas de identificacion UV resistente",
            quantity=labels_sheets,
            unit="hojas",
            unit_price_usd=25 * price_factor,
            total_price_usd=labels_sheets * 25 * price_factor,
            category="installation_materials",
            mandatory=True,
            regulation_source="RETIE identificacion" if country == "Colombia" else "NEC 690.53",
            calculation_method="Identificacion completa sistema"
        ))

        # Marcadores de cables
        cable_markers = num_panels * 4  # 4 marcadores por panel
        materials.append(MaterialItem(
            name="Marcadores para cables numerados",
            quantity=cable_markers,
            unit="unidades",
            unit_price_usd=0.5 * price_factor,
            total_price_usd=cable_markers * 0.5 * price_factor,
            category="installation_materials",
            mandatory=True,
            regulation_source="Identificacion cableado",
            calculation_method="4 marcadores por panel"
        ))

        # Kit de limpieza inicial
        materials.append(MaterialItem(
            name="Kit limpieza inicial paneles",
            quantity=1,
            unit="kit",
            unit_price_usd=45 * price_factor,
            total_price_usd=45 * price_factor,
            category="installation_materials",
            mandatory=False,
            regulation_source="Mantenimiento inicial",
            calculation_method="1 kit por instalacion"
        ))

        return materials

    def _calculate_specialized_tools(
        self,
        system_kwp: float,
        installation_type: InstallationType
    ) -> List[MaterialItem]:
        """Herramientas especializadas necesarias"""

        materials = []

        # Multimetro especializado
        materials.append(MaterialItem(
            name="Multimetro DC/AC 1000V CAT III",
            quantity=1,
            unit="unidad",
            unit_price_usd=150,
            total_price_usd=150,
            category="specialized_tools",
            mandatory=True,
            regulation_source="Mediciones de seguridad",
            calculation_method="Herramienta basica instalacion"
        ))

        # Crimpeadora MC4
        materials.append(MaterialItem(
            name="Crimpeadora para conectores MC4",
            quantity=1,
            unit="unidad",
            unit_price_usd=85,
            total_price_usd=85,
            category="specialized_tools",
            mandatory=True,
            regulation_source="Conexiones MC4 profesionales",
            calculation_method="Herramienta especifica MC4"
        ))

        # Tester de aislamiento
        materials.append(MaterialItem(
            name="Tester aislamiento 1000V",
            quantity=1,
            unit="unidad",
            unit_price_usd=200,
            total_price_usd=200,
            category="specialized_tools",
            mandatory=True,
            regulation_source="Pruebas comisionado",
            calculation_method="Verificacion aislamiento"
        ))

        # Pinza amperimetrica
        materials.append(MaterialItem(
            name="Pinza amperimetrica DC/AC",
            quantity=1,
            unit="unidad",
            unit_price_usd=120,
            total_price_usd=120,
            category="specialized_tools",
            mandatory=True,
            regulation_source="Medicion corrientes",
            calculation_method="Verificacion funcionamiento"
        ))

        return materials

    def _calculate_off_grid_specific(self, system_data: Dict[str, Any]) -> List[MaterialItem]:
        """Componentes especificos para off-grid"""

        materials = []

        # Monitor de baterias con shunt
        materials.append(MaterialItem(
            name="Monitor baterias con shunt 500A",
            quantity=1,
            unit="unidad",
            unit_price_usd=180,
            total_price_usd=180,
            category="off_grid_specific",
            mandatory=True,
            regulation_source="Monitoreo estado baterias",
            calculation_method="Control SOC baterias"
        ))

        # Ventilacion para baterias (si plomo-acido)
        materials.append(MaterialItem(
            name="Sistema ventilacion baterias",
            quantity=1,
            unit="unidad",
            unit_price_usd=120,
            total_price_usd=120,
            category="off_grid_specific",
            mandatory=True,
            regulation_source="Seguridad gases baterias",
            calculation_method="Extraccion gases hidrogeno"
        ))

        # Ecualizador de celdas (si litio)
        materials.append(MaterialItem(
            name="Ecualizador activo celdas litio",
            quantity=1,
            unit="unidad",
            unit_price_usd=250,
            total_price_usd=250,
            category="off_grid_specific",
            mandatory=False,
            regulation_source="Balanceado celdas",
            calculation_method="Vida util baterias litio"
        ))

        return materials

    def _calculate_on_grid_specific(
        self,
        system_data: Dict[str, Any],
        country: str
    ) -> List[MaterialItem]:
        """Componentes especificos para on-grid"""

        materials = []
        price_factor = self.regional_prices[country]["factor"]

        # Rele de proteccion anti-islanding
        materials.append(MaterialItem(
            name="Rele proteccion anti-islanding",
            quantity=1,
            unit="unidad",
            unit_price_usd=320 * price_factor,
            total_price_usd=320 * price_factor,
            category="on_grid_specific",
            mandatory=True,
            regulation_source="CREG 030" if country == "Colombia" else "IEEE 1547",
            calculation_method="Proteccion obligatoria red"
        ))

        # Contactor de red
        materials.append(MaterialItem(
            name="Contactor de conexion red",
            quantity=1,
            unit="unidad",
            unit_price_usd=180 * price_factor,
            total_price_usd=180 * price_factor,
            category="on_grid_specific",
            mandatory=True,
            regulation_source="Desconexion automatica",
            calculation_method="Control conexion red"
        ))

        # Transformador aislamiento (si requerido)
        system_kwp = system_data.get("system_kwp", 0)
        if system_kwp > 10:  # Sistemas grandes pueden requerirlo
            materials.append(MaterialItem(
                name=f"Transformador aislamiento {system_kwp}kVA",
                quantity=1,
                unit="unidad",
                unit_price_usd=800 * system_kwp * price_factor,
                total_price_usd=800 * system_kwp * price_factor,
                category="on_grid_specific",
                mandatory=False,
                regulation_source="Aislamiento galvanico",
                calculation_method="Para sistemas >10kW"
            ))

        return materials

    # === METODOS AUXILIARES ===

    def _get_main_components(self, system_data: Dict[str, Any]) -> List[MaterialItem]:
        """Calcula componentes principales usando PVSystemCalculator"""
        from .pv_system_calculations import PVSystemCalculator, BatteryType, SystemVoltage

        # Importar logger
        try:
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from utils.materials_logger import get_materials_logger
            logger = get_materials_logger()
            logger.log_function_start("_get_main_components", system_data)
        except Exception:
            logger = None

        materials = []
        pv_calc = PVSystemCalculator()

        num_panels = system_data.get("num_panels", 0)
        system_kwp = system_data.get("system_kwp", 0)
        daily_demand_kwh = system_data.get("daily_demand_kwh", 0)
        autonomy_days = system_data.get("autonomy_days", 2)
        installation_type = system_data.get("installation_type", "off-grid")
        climate_type = system_data.get("climate_type", "temperate")
        panel_data = system_data.get("panel_data", {})

        if logger:
            logger.log_debug_info("_get_main_components_inputs", "Parámetros extraídos", {
                "num_panels": num_panels,
                "system_kwp": system_kwp,
                "daily_demand_kwh": daily_demand_kwh,
                "panel_data_keys": list(panel_data.keys()),
                "has_paneles_recomendados": "paneles_recomendados" in panel_data
            })

        # 1. PANELES FOTOVOLTAICOS
        if num_panels > 0:
            panels_rec = panel_data.get("paneles_recomendados", [{}])[0]
            panel_power_wp = panels_rec.get("potencia_wp", 540)
            panel_price_usd_wp = panels_rec.get("precio_usd_wp", 0.45)
            panel_unit_price = panel_power_wp * panel_price_usd_wp
            total_panels_cost = num_panels * panel_unit_price

            if logger:
                logger.log_calculation("panels_calculation",
                    f"{num_panels} paneles × {panel_unit_price} USD/panel",
                    {
                        "num_panels": num_panels,
                        "panel_power_wp": panel_power_wp,
                        "panel_price_usd_wp": panel_price_usd_wp,
                        "panel_unit_price": panel_unit_price
                    },
                    total_panels_cost
                )

            materials.append(MaterialItem(
                name=f"Panel solar {panels_rec.get('tecnologia', 'monocristalino')} {panel_power_wp}W",
                quantity=num_panels,
                unit="unidades",
                unit_price_usd=panel_unit_price,
                total_price_usd=total_panels_cost,
                category="main_components",
                mandatory=True,
                regulation_source="IEC 61215",
                calculation_method=f"Calculo por demanda: {system_kwp}kWp / {panel_power_wp}W"
            ))

        # 2. BATERIAS (solo para off-grid)
        if installation_type == "off-grid" and daily_demand_kwh > 0:
            battery_calc = pv_calc.calculate_battery_bank(
                daily_energy_wh=daily_demand_kwh * 1000,
                autonomy_days=autonomy_days,
                battery_type=BatteryType.LIFEPO4,
                system_voltage=SystemVoltage.V48,
                climate_type=climate_type
            )

            battery_kwh = battery_calc["capacity_required_kwh"]
            battery_price_per_kwh = 400  # USD/kWh para LiFePO4
            total_battery_price = battery_kwh * battery_price_per_kwh

            materials.append(MaterialItem(
                name=f"Bateria LiFePO4 48V ({battery_kwh:.1f}kWh total)",
                quantity=battery_calc["battery_configuration"]["total_batteries"],
                unit="unidades",
                unit_price_usd=total_battery_price / battery_calc["battery_configuration"]["total_batteries"],
                total_price_usd=total_battery_price,
                category="main_components",
                mandatory=True,
                regulation_source="IEEE 1547",
                calculation_method=f"Formula NEC: {daily_demand_kwh}kWh x {autonomy_days}d / DoD({battery_calc['depth_of_discharge']:.0%})"
            ))

        # 3. INVERSOR
        if daily_demand_kwh > 0:
            inverter_calc = pv_calc.calculate_inverter(
                daily_energy_wh=daily_demand_kwh * 1000,
                panel_data=panel_data
            )

            inv_power = inverter_calc["recommended_continuous_w"]
            inv_price = inverter_calc["recommended_inverter"]["estimated_price_usd"]

            materials.append(MaterialItem(
                name=f"Inversor {'hibrido MPPT' if installation_type == 'off-grid' else 'grid-tie'} {inv_power}W",
                quantity=1,
                unit="unidad",
                unit_price_usd=inv_price,
                total_price_usd=inv_price,
                category="main_components",
                mandatory=True,
                regulation_source="IEEE 1547",
                calculation_method=f"Ratio DC/AC: {inverter_calc['dc_ac_ratio']:.2f} optimo"
            ))

        # 4. CONTROLADOR DE CARGA (solo para off-grid)
        if installation_type == "off-grid" and panel_data:
            controller_calc = pv_calc.calculate_charge_controller(
                panel_data=panel_data,
                system_voltage=SystemVoltage.V48,
                climate_type=climate_type
            )

            ctrl_current = controller_calc["required_current_rating"]
            ctrl_price = controller_calc["recommended_controller"]["estimated_price_usd"]

            materials.append(MaterialItem(
                name=f"Controlador MPPT 48V {ctrl_current:.0f}A",
                quantity=1,
                unit="unidad",
                unit_price_usd=ctrl_price,
                total_price_usd=ctrl_price,
                category="main_components",
                mandatory=True,
                regulation_source="NEC 2023 Art. 690",
                calculation_method=f"NEC factor 1.25: {ctrl_current/1.25:.1f}A x 1.25"
            ))

        # Log final de main components
        if logger:
            total_main_cost = sum(item.total_price_usd for item in materials)
            logger.log_function_end("_get_main_components", {
                "total_components": len(materials),
                "total_cost_usd": total_main_cost,
                "components": [{"name": item.name, "cost": item.total_price_usd} for item in materials]
            })

        return materials

    def _calculate_ground_mounting(self, num_panels: int, price_factor: float) -> List[MaterialItem]:
        """Calculo especifico para montaje en suelo"""
        materials = []

        # Estructura mas robusta para suelo
        materials.append(MaterialItem(
            name="Estructura galvanizada montaje suelo",
            quantity=num_panels,
            unit="kits",
            unit_price_usd=120 * price_factor,
            total_price_usd=num_panels * 120 * price_factor,
            category="mounting_structure",
            mandatory=True,
            regulation_source="Estructura resistente intemperie",
            calculation_method="1 kit por panel"
        ))

        return materials

    def _calculate_total_summary(
        self,
        materials_list: Dict[str, Any],
        country: str
    ) -> Dict[str, Any]:
        """Calcula resumen total de costos"""

        total_by_category = {}
        grand_total = 0
        total_items = 0

        for category, items in materials_list.items():
            if isinstance(items, list):
                category_total = sum(item.total_price_usd for item in items)
                total_by_category[category] = category_total
                grand_total += category_total
                total_items += len(items)

        # Aplicar factores regionales
        regional_factors = self.regional_prices[country]
        transport_cost = grand_total * regional_factors["transport"]
        tax_cost = grand_total * regional_factors["iva"]

        final_total = grand_total + transport_cost + tax_cost

        return {
            "subtotal_materials": round(grand_total, 2),
            "transport_logistics": round(transport_cost, 2),
            "taxes": round(tax_cost, 2),
            "final_total": round(final_total, 2),
            "total_by_category": total_by_category,
            "total_items_count": total_items,
            "average_cost_per_item": round(grand_total / total_items if total_items > 0 else 0, 2)
        }

    def _get_compliance_info(
        self,
        country: str,
        installation_type: InstallationType
    ) -> Dict[str, Any]:
        """Informacion de cumplimiento normativo"""

        compliance_info = {
            "country": country,
            "installation_type": installation_type.value,
            "applicable_regulations": [],
            "compliance_level": "Full"
        }

        if country == "Colombia":
            compliance_info["applicable_regulations"] = [
                "RETIE (Reglamento Tecnico de Instalaciones Electricas)",
                "CREG 030/2018 (Autogeneracion)",
                "NTC 2050 (Codigo Electrico Colombiano)"
            ]
        else:
            compliance_info["applicable_regulations"] = [
                "NEC 2023 (National Electrical Code)",
                "IEC 61215 (Solar Panel Standards)",
                "IEEE 1547 (Interconnection Standards)"
            ]

        return compliance_info

    def _get_material_stats(self, materials_list: Dict[str, Any]) -> Dict[str, Any]:
        """Estadisticas de materiales"""

        mandatory_count = 0
        optional_count = 0
        total_count = 0

        for category, items in materials_list.items():
            if isinstance(items, list):
                for item in items:
                    total_count += 1
                    if item.mandatory:
                        mandatory_count += 1
                    else:
                        optional_count += 1

        return {
            "total_materials": total_count,
            "mandatory_materials": mandatory_count,
            "optional_materials": optional_count,
            "mandatory_percentage": round(mandatory_count / total_count * 100, 1) if total_count > 0 else 0
        }