# -*- coding: utf-8 -*-
"""
Caso de Uso A: Tunja, Colombia
Sistema off-grid residencial para vivienda rural
"""

import asyncio
import json
from typing import Dict, Any

# Configuracion del caso de uso
CASO_TUNJA = {
    "proyecto_info": {
        "nombre": "Sistema FV Residencial Tunja",
        "descripcion": "Instalacion off-grid para vivienda rural en Tunja, Boyaca",
        "fecha_creacion": "2024-01-15"
    },
    "ubicacion": {
        "pais": "Colombia",
        "ciudad": "Tunja",
        "latitud": 5.537,
        "longitud": -73.367,
        "altitud": 2775,  # metros sobre el nivel del mar
        "zona_climatica": "Tropical de montana"
    },
    "demanda_energetica": {
        "demanda_kwh_dia": 12.0,
        "consumo_detallado": {
            "iluminacion": {"potencia_w": 200, "horas_dia": 6, "consumo_kwh": 1.2},
            "refrigerador": {"potencia_w": 150, "horas_dia": 12, "consumo_kwh": 1.8},
            "television": {"potencia_w": 100, "horas_dia": 6, "consumo_kwh": 0.6},
            "computador": {"potencia_w": 300, "horas_dia": 8, "consumo_kwh": 2.4},
            "electrodomesticos": {"potencia_w": 500, "horas_dia": 3, "consumo_kwh": 1.5},
            "otros": {"potencia_w": 200, "horas_dia": 4, "consumo_kwh": 0.8},
            "reserva": {"descripcion": "Margen de seguridad", "consumo_kwh": 3.7}
        },
        "perfil_uso": {
            "madrugada": 0.05,  # 00:00-06:00
            "manana": 0.25,     # 06:00-12:00
            "tarde": 0.35,      # 12:00-18:00
            "noche": 0.35       # 18:00-24:00
        }
    },
    "caracteristicas_sistema": {
        "tipo_instalacion": "off-grid",
        "autonomia_dias": 2,
        "voltage_sistema": 48,
        "tipo_montaje": "suelo_estructura_fija",
        "acceso_red": False
    },
    "condiciones_sitio": {
        "tipo_tejado": "No aplica",
        "superficie_disponible_m2": 100,
        "orientacion_disponible": "Sur",
        "sombreado": "Minimo (arboles lejanos)",
        "accesibilidad": "Buena (via carreteable)",
        "seguridad": "Media (zona rural)",
        "suelo": "Firme, pendiente leve"
    },
    "restricciones": {
        "presupuesto_max_usd": None,  # No especificado
        "tiempo_instalacion_max_dias": 7,
        "mantenimiento": "Basico por usuario",
        "experiencia_tecnica": "Baja"
    },
    "objetivos": [
        "Independencia energetica completa",
        "Sistema confiable con minimo mantenimiento",
        "Capacidad de expansion futura",
        "Costo-efectividad a largo plazo"
    ]
}


async def ejecutar_caso_tunja():
    """
    Ejecuta el analisis completo para el caso de Tunja
    """
    print("="*60)
    print("CASO DE USO: TUNJA, COLOMBIA")
    print("="*60)

    # Aqui se integraria con el sistema Smart_Energy
    # Por ahora mostramos la estructura del caso

    print("\n1. INFORMACION DEL PROYECTO:")
    print(f"   Ubicacion: {CASO_TUNJA['ubicacion']['ciudad']}, {CASO_TUNJA['ubicacion']['pais']}")
    print(f"   Coordenadas: {CASO_TUNJA['ubicacion']['latitud']}, {CASO_TUNJA['ubicacion']['longitud']}")
    print(f"   Altitud: {CASO_TUNJA['ubicacion']['altitud']} msnm")

    print("\n2. DEMANDA ENERGETICA:")
    print(f"   Demanda diaria: {CASO_TUNJA['demanda_energetica']['demanda_kwh_dia']} kWh/dia")
    print(f"   Tipo sistema: {CASO_TUNJA['caracteristicas_sistema']['tipo_instalacion']}")
    print(f"   Autonomia requerida: {CASO_TUNJA['caracteristicas_sistema']['autonomia_dias']} dias")

    print("\n3. DESGLOSE DE CONSUMO:")
    for carga, datos in CASO_TUNJA['demanda_energetica']['consumo_detallado'].items():
        if 'consumo_kwh' in datos:
            print(f"   {carga.capitalize()}: {datos['consumo_kwh']} kWh/dia")

    print("\n4. CONDICIONES DEL SITIO:")
    print(f"   Superficie disponible: {CASO_TUNJA['condiciones_sitio']['superficie_disponible_m2']} m2")
    print(f"   Orientacion: {CASO_TUNJA['condiciones_sitio']['orientacion_disponible']}")
    print(f"   Sombreado: {CASO_TUNJA['condiciones_sitio']['sombreado']}")

    print("\n5. OBJETIVOS DEL PROYECTO:")
    for i, objetivo in enumerate(CASO_TUNJA['objetivos'], 1):
        print(f"   {i}. {objetivo}")

    # Preparar input para el sistema Smart_Energy
    smart_energy_input = {
        "pais": CASO_TUNJA['ubicacion']['pais'],
        "ciudad": CASO_TUNJA['ubicacion']['ciudad'],
        "latitud": CASO_TUNJA['ubicacion']['latitud'],
        "longitud": CASO_TUNJA['ubicacion']['longitud'],
        "demanda_kwh_dia": CASO_TUNJA['demanda_energetica']['demanda_kwh_dia'],
        "tipo_instalacion": CASO_TUNJA['caracteristicas_sistema']['tipo_instalacion'],
        "autonomia_dias": CASO_TUNJA['caracteristicas_sistema']['autonomia_dias'],
        "presupuesto": CASO_TUNJA['restricciones']['presupuesto_max_usd']
    }

    print("\n" + "="*60)
    print("INPUT PARA SMART_ENERGY:")
    print("="*60)
    print(json.dumps(smart_energy_input, indent=2, ensure_ascii=False))

    return smart_energy_input


def calcular_dimensionado_preliminar():
    """
    Calculo preliminar basico para validacion
    """
    demanda_kwh = CASO_TUNJA['demanda_energetica']['demanda_kwh_dia']
    autonomia = CASO_TUNJA['caracteristicas_sistema']['autonomia_dias']
    latitud = CASO_TUNJA['ubicacion']['latitud']

    # Estimaciones para Tunja (datos aproximados)
    horas_sol_pico = 4.3  # Promedio para Tunja
    perdidas_sistema = 0.15
    dod_bateria = 0.5

    # Calculo de paneles
    energia_necesaria = demanda_kwh / (1 - perdidas_sistema)
    potencia_paneles_kw = energia_necesaria / horas_sol_pico

    # Calculo de baterias
    capacidad_bateria_kwh = (demanda_kwh * autonomia) / dod_bateria

    print("\n" + "="*60)
    print("DIMENSIONADO PRELIMINAR:")
    print("="*60)
    print(f"Potencia paneles estimada: {potencia_paneles_kw:.2f} kW")
    print(f"Capacidad baterias estimada: {capacidad_bateria_kwh:.1f} kWh")
    print(f"Paneles 540W estimados: {int(potencia_paneles_kw * 1000 / 540)} unidades")
    print(f"Area paneles estimada: {int(potencia_paneles_kw * 1000 / 540) * 2.5:.1f} m2")

    return {
        "potencia_paneles_kw": potencia_paneles_kw,
        "capacidad_bateria_kwh": capacidad_bateria_kwh,
        "paneles_estimados": int(potencia_paneles_kw * 1000 / 540),
        "area_estimada_m2": int(potencia_paneles_kw * 1000 / 540) * 2.5
    }


if __name__ == "__main__":
    # Ejecutar el caso de uso
    input_data = asyncio.run(ejecutar_caso_tunja())
    preliminary_sizing = calcular_dimensionado_preliminar()

    print("\n" + "="*60)
    print("RESUMEN CASO TUNJA:")
    print("="*60)
    print(" Caso de uso estructurado correctamente")
    print(" Dimensionado preliminar calculado")
    print(" Input preparado para Smart_Energy")
    print(" Listo para procesamiento por multiagente")