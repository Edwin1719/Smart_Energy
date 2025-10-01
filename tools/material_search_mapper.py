# -*- coding: utf-8 -*-
"""
Material Search Mapper - Convierte especificaciones tecnicas en parametros de busqueda
Mapea materiales calculados a busquedas efectivas en marketplaces
"""

import re
from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class SearchParams:
    """Parametros de busqueda para un material especifico"""
    base_name: str
    keywords: Dict[str, str]
    search_variations: List[str]
    marketplaces: List[str]
    price_range_expected: tuple
    unit_type: str
    specifications: Dict[str, Any]


class MaterialSearchMapper:
    """
    Mapea materiales tecnicos calculados a parametros de busqueda optimizados
    para encontrar precios reales en marketplaces
    """

    def __init__(self):
        # Configuracion de marketplaces por region
        self.regional_marketplaces = {
            "Colombia": ["mercadolibre.com.co", "olx.com.co", "compraloquenecesitas.com"],
            "Chile": ["mercadolibre.cl", "yapo.cl", "chilecompra.cl"],
            "Mexico": ["mercadolibre.com.mx", "segundamano.mx"],
            "global": ["alibaba.com", "aliexpress.com", "amazon.com"]
        }

        # Patrones de extraccion de especificaciones
        self.spec_patterns = {
            "power_watts": r'(\d+)W',
            "voltage": r'(\d+)V',
            "capacity_kwh": r'(\d+(?:\.\d+)?)kWh',
            "capacity_ah": r'(\d+(?:\.\d+)?)Ah',
            "current_amps": r'(\d+(?:\.\d+)?)A',
            "diameter_mm": r'(\d+(?:\.\d+)?)mm',
            "length_m": r'(\d+(?:\.\d+)?)m',
            "awg_gauge": r'(\d+)\s*AWG'
        }

        # Rangos de precios esperados por categoria (USD)
        self.price_ranges = {
            "paneles_fotovoltaicos": (200, 500),    # por panel
            "baterias": (300, 800),                  # por kWh
            "inversores": (500, 3000),               # por unidad
            "controladores": (100, 800),             # por unidad
            "estructura_montaje": (50, 200),        # por panel
            "cableado": (2, 15),                     # por metro
            "protecciones": (50, 300),               # por unidad
            "accesorios": (5, 100)                   # por unidad
        }

    def map_material_to_search_params(self, material_item: Dict[str, Any]) -> SearchParams:
        """
        Convierte MaterialItem en parametros de busqueda especificos
        """

        name = material_item.get('name', '')
        category = material_item.get('category', '')
        quantity = material_item.get('quantity', 1)
        unit = material_item.get('unit', 'unidades')

        # Determinar tipo de material y crear busqueda especifica
        if self._is_solar_panel(name):
            return self._map_solar_panel(material_item)
        elif self._is_battery(name):
            return self._map_battery(material_item)
        elif self._is_inverter(name):
            return self._map_inverter(material_item)
        elif self._is_charge_controller(name):
            return self._map_charge_controller(material_item)
        elif self._is_mounting_structure(name):
            return self._map_mounting_structure(material_item)
        elif self._is_wiring(name):
            return self._map_wiring(material_item)
        elif self._is_protection_device(name):
            return self._map_protection_device(material_item)
        else:
            return self._map_generic_material(material_item)

    def _is_solar_panel(self, name: str) -> bool:
        """Detecta si es un panel solar"""
        keywords = ["panel solar", "panel fotovoltaico", "solar panel", "photovoltaic"]
        return any(keyword in name.lower() for keyword in keywords)

    def _map_solar_panel(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea panel solar a parametros de busqueda"""
        name = material_item.get('name', '')

        # Extraer especificaciones tecnicas
        specs = self._extract_specifications(name)
        power_watts = specs.get('power_watts', '540')
        technology = self._extract_panel_technology(name)

        # Crear variaciones de busqueda
        search_variations = [
            f"panel solar {power_watts}W {technology}",
            f"solar panel {power_watts} watts {technology}",
            f"panel fotovoltaico {power_watts}W monocristalino",
            f"{power_watts}W solar panel tier 1",
            f"panel solar {power_watts} watts precio"
        ]

        # Filtrar duplicados y vacios
        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "power": power_watts,
                "technology": technology,
                "type": "solar_panel"
            },
            search_variations=search_variations,
            marketplaces=["mercadolibre", "alibaba", "solaredge", "sunpower"],
            price_range_expected=self.price_ranges["paneles_fotovoltaicos"],
            unit_type="per_panel",
            specifications=specs
        )

    def _map_battery(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea bateria a parametros de busqueda"""
        name = material_item.get('name', '')

        specs = self._extract_specifications(name)
        voltage = specs.get('voltage', '48')
        capacity_kwh = specs.get('capacity_kwh', '')
        capacity_ah = specs.get('capacity_ah', '')

        # Determinar tipo de bateria
        battery_type = self._extract_battery_type(name)

        search_variations = [
            f"bateria {battery_type} {voltage}V {capacity_kwh}kWh",
            f"battery {battery_type} {voltage}V solar",
            f"lithium battery {voltage}V {capacity_ah}Ah",
            f"bateria solar {battery_type} {voltage} voltios",
            f"{battery_type} battery {voltage}V energy storage"
        ]

        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "voltage": voltage,
                "capacity_kwh": capacity_kwh,
                "capacity_ah": capacity_ah,
                "technology": battery_type,
                "type": "battery"
            },
            search_variations=search_variations,
            marketplaces=["batteryspace", "alibaba", "mercadolibre", "energysage"],
            price_range_expected=self.price_ranges["baterias"],
            unit_type="per_kwh",
            specifications=specs
        )

    def _map_inverter(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea inversor a parametros de busqueda"""
        name = material_item.get('name', '')

        specs = self._extract_specifications(name)
        power_watts = specs.get('power_watts', '')

        # Determinar tipo de inversor
        inverter_type = self._extract_inverter_type(name)

        search_variations = [
            f"inversor {inverter_type} {power_watts}W",
            f"inverter {inverter_type} {power_watts} watts",
            f"solar inverter {power_watts}W MPPT",
            f"inversor solar {power_watts} watts",
            f"{inverter_type} inverter {power_watts}W hybrid"
        ]

        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "power": power_watts,
                "type": inverter_type,
                "application": "solar"
            },
            search_variations=search_variations,
            marketplaces=["solaredge", "sma", "alibaba", "mercadolibre"],
            price_range_expected=self.price_ranges["inversores"],
            unit_type="per_unit",
            specifications=specs
        )

    def _map_charge_controller(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea controlador de carga a parametros de busqueda"""
        name = material_item.get('name', '')

        specs = self._extract_specifications(name)
        current_amps = specs.get('current_amps', '')
        voltage = specs.get('voltage', '')

        search_variations = [
            f"controlador carga MPPT {current_amps}A",
            f"charge controller MPPT {current_amps} amp",
            f"controlador solar {current_amps}A {voltage}V",
            f"MPPT controller {current_amps}A solar",
            f"regulador carga solar {current_amps} amperios"
        ]

        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "current": current_amps,
                "voltage": voltage,
                "type": "MPPT",
                "application": "solar"
            },
            search_variations=search_variations,
            marketplaces=["victronenergy", "alibaba", "mercadolibre"],
            price_range_expected=self.price_ranges["controladores"],
            unit_type="per_unit",
            specifications=specs
        )

    def _map_mounting_structure(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea estructura de montaje a parametros de busqueda"""
        name = material_item.get('name', '')

        # Determinar tipo de estructura
        if "riel" in name.lower() or "rail" in name.lower():
            component_type = "rail"
            search_base = "riel aluminio solar"
        elif "gancho" in name.lower() or "hook" in name.lower():
            component_type = "hook"
            search_base = "gancho tejado solar"
        elif "abrazadera" in name.lower() or "clamp" in name.lower():
            component_type = "clamp"
            search_base = "abrazadera panel solar"
        else:
            component_type = "structure"
            search_base = "estructura montaje solar"

        search_variations = [
            f"{search_base} panel fotovoltaico",
            f"solar {component_type} mounting",
            f"estructura montaje paneles solares",
            f"solar panel mounting {component_type}",
            f"{search_base} instalacion"
        ]

        return SearchParams(
            base_name=name,
            keywords={
                "component_type": component_type,
                "material": "aluminio",
                "application": "solar_mounting"
            },
            search_variations=search_variations,
            marketplaces=["alibaba", "mercadolibre", "solar-electric"],
            price_range_expected=self.price_ranges["estructura_montaje"],
            unit_type="per_unit",
            specifications=self._extract_specifications(name)
        )

    def _map_wiring(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea cableado a parametros de busqueda"""
        name = material_item.get('name', '')

        specs = self._extract_specifications(name)
        awg_gauge = specs.get('awg_gauge', '')

        # Determinar tipo de cable
        if "DC" in name.upper():
            cable_type = "DC"
            search_base = "cable solar DC"
        elif "AC" in name.upper():
            cable_type = "AC"
            search_base = "cable electrico AC"
        else:
            cable_type = "electrical"
            search_base = "cable electrico"

        search_variations = [
            f"{search_base} {awg_gauge} AWG",
            f"cable {cable_type} {awg_gauge} AWG solar",
            f"solar cable {awg_gauge} gauge",
            f"cable fotovoltaico {awg_gauge} AWG",
            f"{search_base} calibre {awg_gauge}"
        ]

        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "gauge": awg_gauge,
                "type": cable_type,
                "application": "solar"
            },
            search_variations=search_variations,
            marketplaces=["alibaba", "mercadolibre", "electrical-supplies"],
            price_range_expected=self.price_ranges["cableado"],
            unit_type="per_meter",
            specifications=specs
        )

    def _map_protection_device(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea dispositivos de proteccion a parametros de busqueda"""
        name = material_item.get('name', '')

        # Determinar tipo de proteccion
        if "interruptor" in name.lower() or "breaker" in name.lower():
            device_type = "breaker"
            search_base = "interruptor automatico"
        elif "protector" in name.lower() or "surge" in name.lower():
            device_type = "surge_protector"
            search_base = "protector sobretension"
        elif "fusible" in name.lower() or "fuse" in name.lower():
            device_type = "fuse"
            search_base = "fusible solar"
        else:
            device_type = "protection"
            search_base = "proteccion electrica"

        specs = self._extract_specifications(name)
        current_amps = specs.get('current_amps', '')

        search_variations = [
            f"{search_base} {current_amps}A solar",
            f"solar {device_type} {current_amps} amp",
            f"proteccion solar {current_amps}A",
            f"{device_type} {current_amps}A photovoltaic",
            f"{search_base} sistema fotovoltaico"
        ]

        search_variations = list(filter(None, list(set(search_variations))))

        return SearchParams(
            base_name=name,
            keywords={
                "current": current_amps,
                "type": device_type,
                "application": "solar_protection"
            },
            search_variations=search_variations,
            marketplaces=["alibaba", "mercadolibre", "electrical-supplies"],
            price_range_expected=self.price_ranges["protecciones"],
            unit_type="per_unit",
            specifications=specs
        )

    def _map_generic_material(self, material_item: Dict[str, Any]) -> SearchParams:
        """Mapea material generico"""
        name = material_item.get('name', '')

        search_variations = [
            name,
            f"{name} solar",
            f"{name} fotovoltaico",
            f"{name} installation"
        ]

        return SearchParams(
            base_name=name,
            keywords={"type": "generic"},
            search_variations=search_variations,
            marketplaces=["alibaba", "mercadolibre"],
            price_range_expected=self.price_ranges["accesorios"],
            unit_type="per_unit",
            specifications=self._extract_specifications(name)
        )

    def _extract_specifications(self, text: str) -> Dict[str, str]:
        """Extrae especificaciones tecnicas del texto usando regex"""
        specs = {}

        for spec_name, pattern in self.spec_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                specs[spec_name] = match.group(1)

        return specs

    def _extract_panel_technology(self, name: str) -> str:
        """Extrae tecnologia del panel solar"""
        name_lower = name.lower()

        if "monocristalino" in name_lower or "monocrystalline" in name_lower:
            return "monocristalino"
        elif "policristalino" in name_lower or "polycrystalline" in name_lower:
            return "policristalino"
        elif "perc" in name_lower:
            return "PERC"
        elif "bifacial" in name_lower:
            return "bifacial"
        else:
            return "monocristalino"  # Por defecto

    def _extract_battery_type(self, name: str) -> str:
        """Extrae tipo de bateria"""
        name_lower = name.lower()

        if "lifepo4" in name_lower or "lfp" in name_lower:
            return "LiFePO4"
        elif "lithium" in name_lower or "litio" in name_lower:
            return "lithium"
        elif "agm" in name_lower:
            return "AGM"
        elif "gel" in name_lower:
            return "gel"
        elif "plomo" in name_lower or "lead" in name_lower:
            return "plomo-acido"
        else:
            return "lithium"  # Por defecto

    def _extract_inverter_type(self, name: str) -> str:
        """Extrae tipo de inversor"""
        name_lower = name.lower()

        if "hibrido" in name_lower or "hybrid" in name_lower:
            return "hybrid"
        elif "grid" in name_lower and "tie" in name_lower:
            return "grid-tie"
        elif "off" in name_lower and "grid" in name_lower:
            return "off-grid"
        elif "mppt" in name_lower:
            return "MPPT"
        else:
            return "hybrid"  # Por defecto

    def _is_battery(self, name: str) -> bool:
        """Detecta si es una bateria"""
        keywords = ["bateria", "battery", "acumulador"]
        return any(keyword in name.lower() for keyword in keywords)

    def _is_inverter(self, name: str) -> bool:
        """Detecta si es un inversor"""
        keywords = ["inversor", "inverter"]
        return any(keyword in name.lower() for keyword in keywords)

    def _is_charge_controller(self, name: str) -> bool:
        """Detecta si es un controlador de carga"""
        keywords = ["controlador", "controller", "regulador", "mppt"]
        return any(keyword in name.lower() for keyword in keywords)

    def _is_mounting_structure(self, name: str) -> bool:
        """Detecta si es estructura de montaje"""
        keywords = ["riel", "rail", "gancho", "hook", "abrazadera", "clamp", "estructura", "mounting"]
        return any(keyword in name.lower() for keyword in keywords)

    def _is_wiring(self, name: str) -> bool:
        """Detecta si es cableado"""
        keywords = ["cable", "wire", "conductor", "awg"]
        return any(keyword in name.lower() for keyword in keywords)

    def _is_protection_device(self, name: str) -> bool:
        """Detecta si es dispositivo de proteccion"""
        keywords = ["interruptor", "breaker", "protector", "surge", "fusible", "fuse"]
        return any(keyword in name.lower() for keyword in keywords)