# -*- coding: utf-8 -*-
"""
Caso de Uso B: Santiago, Chile
Sistema off-grid para instalacion comercial/residencial grande
"""

import asyncio
import json
from typing import Dict, Any

# Configuracion del caso de uso
CASO_SANTIAGO = {
    "proyecto_info": {
        "nombre": "Sistema FV Residencial Premium Santiago",
        "descripcion": "Instalacion off-grid para vivienda premium con alta demanda energetica",
        "fecha_creacion": "2024-01-15",
        "tipo_cliente": "Residencial premium"
    },
    "ubicacion": {
        "pais": "Chile",
        "ciudad": "Santiago",
        "region": "Metropolitana",
        "latitud": -33.45,
        "longitud": -70.65,
        "altitud": 520,  # metros sobre el nivel del mar
        "zona_climatica": "Mediterraneo continental"
    },
    "demanda_energetica": {
        "demanda_kwh_dia": 25.0,
        "consumo_detallado": {
            "iluminacion": {"potencia_w": 500, "horas_dia": 8, "consumo_kwh": 4.0},
            "climatizacion": {"potencia_w": 2000, "horas_dia": 6, "consumo_kwh": 12.0},
            "refrigeracion": {"potencia_w": 300, "horas_dia": 16, "consumo_kwh": 4.8},
            "electrodomesticos": {"potencia_w": 800, "horas_dia": 4, "consumo_kwh": 3.2},
            "piscina_sistema": {"potencia_w": 1200, "horas_dia": 3, "consumo_kwh": 3.6},
            "oficina_hogar": {"potencia_w": 600, "horas_dia": 8, "consumo_kwh": 4.8},
            "sistemas_seguridad": {"potencia_w": 200, "horas_dia": 24, "consumo_kwh": 4.8},
            "otros": {"potencia_w": 400, "horas_dia": 5, "consumo_kwh": 2.0},
            "reserva": {"descripcion": "Margen de seguridad y futuras expansiones", "consumo_kwh": 5.8}
        },
        "perfil_uso": {
            "madrugada": 0.15,  # 00:00-06:00 (sistemas de seguridad, refrigeracion)
            "manana": 0.25,     # 06:00-12:00 (actividad domestica)
            "tarde": 0.30,      # 12:00-18:00 (pico de consumo)
            "noche": 0.30       # 18:00-24:00 (iluminacion, entretenimiento)
        },
        "cargas_criticas": [
            "sistemas_seguridad",
            "refrigeracion",
            "iluminacion_basica",
            "sistemas_comunicacion"
        ]
    },
    "caracteristicas_sistema": {
        "tipo_instalacion": "off-grid",
        "autonomia_dias": 3,  # Mayor autonomia por demanda critica
        "voltage_sistema": 48,
        "tipo_montaje": "tejado_coplanar",
        "backup_generador": True,  # Respaldo adicional
        "acceso_red": False,
        "expansion_futura": True
    },
    "condiciones_sitio": {
        "tipo_tejado": "Tejas ceramicas, estructura solida",
        "superficie_disponible_m2": 200,
        "orientacion_disponible": "Norte (hemisferio sur)",
        "inclinacion_tejado": 25,
        "sombreado": "Parcial (chimeneas, arboles ornamentales)",
        "accesibilidad": "Excelente (zona urbana)",
        "seguridad": "Alta (barrio residencial premium)",
        "restricciones_esteticas": "Importantes (regulaciones municipales)"
    },
    "restricciones": {
        "presupuesto_max_usd": 45000,  # Presupuesto especifico
        "tiempo_instalacion_max_dias": 10,
        "mantenimiento": "Profesional programado",
        "experiencia_tecnica": "Media (propietario informado)",
        "normativas_especiales": "Regulaciones municipales estrictas"
    },
    "objetivos": [
        "Independencia energetica total con maxima confiabilidad",
        "Sistema esteticamente integrado al diseno arquitectonico",
        "Monitoreo avanzado y control inteligente",
        "Preparacion para futura electrificacion de vehiculos",
        "ROI atractivo considerando tarifas electricas locales",
        "Contribucion a objetivos de sostenibilidad familiar"
    ],
    "contexto_economico": {
        "tarifa_electrica_usd_kwh": 0.21,
        "consumo_red_actual_kwh_mes": 750,
        "costo_electricidad_mensual_usd": 157.5,
        "incremento_tarifas_anual": 0.025,
        "incentivos_disponibles": [
            "Depreciacion acelerada (Ley 21.210)",
            "Exencion IVA para sistemas residenciales <100kW"
        ]
    }
}


async def ejecutar_caso_santiago():
    """
    Ejecuta el analisis completo para el caso de Santiago
    """
    print("="*60)
    print("CASO DE USO: SANTIAGO, CHILE")
    print("="*60)

    print("\n1. INFORMACION DEL PROYECTO:")
    print(f"   Ubicacion: {CASO_SANTIAGO['ubicacion']['ciudad']}, {CASO_SANTIAGO['ubicacion']['pais']}")
    print(f"   Coordenadas: {CASO_SANTIAGO['ubicacion']['latitud']}, {CASO_SANTIAGO['ubicacion']['longitud']}")
    print(f"   Region: {CASO_SANTIAGO['ubicacion']['region']}")
    print(f"   Tipo cliente: {CASO_SANTIAGO['proyecto_info']['tipo_cliente']}")

    print("\n2. DEMANDA ENERGETICA:")
    print(f"   Demanda diaria: {CASO_SANTIAGO['demanda_energetica']['demanda_kwh_dia']} kWh/dia")
    print(f"   Consumo mensual equiv.: {CASO_SANTIAGO['demanda_energetica']['demanda_kwh_dia'] * 30:.0f} kWh/mes")
    print(f"   Tipo sistema: {CASO_SANTIAGO['caracteristicas_sistema']['tipo_instalacion']}")
    print(f"   Autonomia requerida: {CASO_SANTIAGO['caracteristicas_sistema']['autonomia_dias']} dias")

    print("\n3. DESGLOSE DE CONSUMO DETALLADO:")
    total_verificacion = 0
    for carga, datos in CASO_SANTIAGO['demanda_energetica']['consumo_detallado'].items():
        if 'consumo_kwh' in datos:
            print(f"   {carga.replace('_', ' ').title()}: {datos['consumo_kwh']} kWh/dia")
            total_verificacion += datos['consumo_kwh']
    print(f"   TOTAL VERIFICADO: {total_verificacion} kWh/dia")

    print("\n4. CONDICIONES DEL SITIO:")
    print(f"   Superficie disponible: {CASO_SANTIAGO['condiciones_sitio']['superficie_disponible_m2']} m2")
    print(f"   Orientacion: {CASO_SANTIAGO['condiciones_sitio']['orientacion_disponible']}")
    print(f"   Tipo tejado: {CASO_SANTIAGO['condiciones_sitio']['tipo_tejado']}")
    print(f"   Restricciones esteticas: {CASO_SANTIAGO['condiciones_sitio']['restricciones_esteticas']}")

    print("\n5. ASPECTOS ECONOMICOS:")
    print(f"   Presupuesto maximo: ${CASO_SANTIAGO['restricciones']['presupuesto_max_usd']:,} USD")
    print(f"   Tarifa electrica actual: ${CASO_SANTIAGO['contexto_economico']['tarifa_electrica_usd_kwh']} USD/kWh")
    print(f"   Costo electrico mensual: ${CASO_SANTIAGO['contexto_economico']['costo_electricidad_mensual_usd']} USD")
    print(f"   Ahorro potencial anual: ${CASO_SANTIAGO['contexto_economico']['costo_electricidad_mensual_usd'] * 12:,.0f} USD")

    print("\n6. OBJETIVOS ESPECIFICOS:")
    for i, objetivo in enumerate(CASO_SANTIAGO['objetivos'], 1):
        print(f"   {i}. {objetivo}")

    # Preparar input para el sistema Smart_Energy
    smart_energy_input = {
        "pais": CASO_SANTIAGO['ubicacion']['pais'],
        "ciudad": CASO_SANTIAGO['ubicacion']['ciudad'],
        "latitud": CASO_SANTIAGO['ubicacion']['latitud'],
        "longitud": CASO_SANTIAGO['ubicacion']['longitud'],
        "demanda_kwh_dia": CASO_SANTIAGO['demanda_energetica']['demanda_kwh_dia'],
        "tipo_instalacion": CASO_SANTIAGO['caracteristicas_sistema']['tipo_instalacion'],
        "autonomia_dias": CASO_SANTIAGO['caracteristicas_sistema']['autonomia_dias'],
        "presupuesto": CASO_SANTIAGO['restricciones']['presupuesto_max_usd'],
        # Informacion adicional para analisis avanzado
        "superficie_disponible": CASO_SANTIAGO['condiciones_sitio']['superficie_disponible_m2'],
        "tarifa_electrica": CASO_SANTIAGO['contexto_economico']['tarifa_electrica_usd_kwh'],
        "orientacion_preferida": CASO_SANTIAGO['condiciones_sitio']['orientacion_disponible'],
        "restricciones_esteticas": True
    }

    print("\n" + "="*60)
    print("INPUT PARA SMART_ENERGY:")
    print("="*60)
    print(json.dumps(smart_energy_input, indent=2, ensure_ascii=False))

    return smart_energy_input


def calcular_dimensionado_avanzado():
    """
    Calculo preliminar avanzado considerando restricciones especificas
    """
    demanda_kwh = CASO_SANTIAGO['demanda_energetica']['demanda_kwh_dia']
    autonomia = CASO_SANTIAGO['caracteristicas_sistema']['autonomia_dias']
    latitud = abs(CASO_SANTIAGO['ubicacion']['latitud'])
    superficie_disponible = CASO_SANTIAGO['condiciones_sitio']['superficie_disponible_m2']
    presupuesto = CASO_SANTIAGO['restricciones']['presupuesto_max_usd']

    # Estimaciones para Santiago (datos mejorados)
    horas_sol_pico = 4.8  # Excelente recurso solar en Santiago
    perdidas_sistema = 0.15
    dod_bateria = 0.5
    factor_sombreado = 0.95  # Sombreado parcial

    # Calculo de paneles con factor de sombreado
    energia_necesaria = demanda_kwh / (1 - perdidas_sistema)
    potencia_paneles_kw = (energia_necesaria / horas_sol_pico) / factor_sombreado

    # Calculo de baterias con mayor autonomia
    capacidad_bateria_kwh = (demanda_kwh * autonomia) / dod_bateria

    # Verificacion de superficie
    paneles_necesarios = int(potencia_paneles_kw * 1000 / 540)  # Paneles 540W
    area_paneles_necesaria = paneles_necesarios * 2.5  # m2 por panel
    superficie_suficiente = area_paneles_necesaria <= superficie_disponible

    # Estimacion de costos
    costo_estimado_usd_wp = 2.5  # Sistema premium con baterias
    costo_sistema_estimado = potencia_paneles_kw * 1000 * costo_estimado_usd_wp
    dentro_presupuesto = costo_sistema_estimado <= presupuesto

    # Analisis financiero preliminar
    tarifa_actual = CASO_SANTIAGO['contexto_economico']['tarifa_electrica_usd_kwh']
    ahorro_anual = demanda_kwh * 365 * tarifa_actual
    payback_simple = costo_sistema_estimado / ahorro_anual if ahorro_anual > 0 else float('inf')

    print("\n" + "="*60)
    print("DIMENSIONADO AVANZADO SANTIAGO:")
    print("="*60)
    print(f"Potencia paneles requerida: {potencia_paneles_kw:.2f} kW")
    print(f"Capacidad baterias requerida: {capacidad_bateria_kwh:.1f} kWh")
    print(f"Paneles 540W necesarios: {paneles_necesarios} unidades")
    print(f"Area paneles necesaria: {area_paneles_necesaria:.1f} m2")
    print(f"Area disponible: {superficie_disponible} m2")
    print(f" Superficie suficiente: {'SI' if superficie_suficiente else 'NO'}")

    print(f"\nCOSTO Y VIABILIDAD:")
    print(f"Costo estimado: ${costo_sistema_estimado:,.0f} USD")
    print(f"Presupuesto disponible: ${presupuesto:,} USD")
    print(f" Dentro de presupuesto: {'SI' if dentro_presupuesto else 'NO'}")
    print(f"Ahorro anual estimado: ${ahorro_anual:,.0f} USD")
    print(f"Payback simple: {payback_simple:.1f} anos")

    return {
        "potencia_paneles_kw": potencia_paneles_kw,
        "capacidad_bateria_kwh": capacidad_bateria_kwh,
        "paneles_necesarios": paneles_necesarios,
        "area_necesaria_m2": area_paneles_necesaria,
        "superficie_suficiente": superficie_suficiente,
        "costo_estimado_usd": costo_sistema_estimado,
        "dentro_presupuesto": dentro_presupuesto,
        "ahorro_anual_usd": ahorro_anual,
        "payback_anos": payback_simple,
        "viabilidad": "ALTA" if superficie_suficiente and dentro_presupuesto and payback_simple < 10 else "MEDIA"
    }


def analizar_restricciones_especiales():
    """
    Analiza restricciones especificas del caso Santiago
    """
    print("\n" + "="*60)
    print("ANALISIS DE RESTRICCIONES ESPECIALES:")
    print("="*60)

    restricciones = CASO_SANTIAGO['condiciones_sitio']
    print(f" Integracion estetica: {restricciones['restricciones_esteticas']}")
    print(f"  Tipo montaje recomendado: Coplanar (integrado al tejado)")
    print(f" Inclinacion tejado: {restricciones['inclinacion_tejado']} grados (cercana a optima)")
    print(f" Manejo de sombras: Requerira optimizadores de potencia")

    print(f"\n NORMATIVAS CHILENAS APLICABLES:")
    print(f"   * SEC: Superintendencia de Electricidad y Combustibles")
    print(f"   * NCh Elec 4/2003: Codigo electrico chileno")
    print(f"   * Normativas municipales de Santiago")
    print(f"   * Regulaciones esteticas de barrio residencial")

    print(f"\n INCENTIVOS ECONOMICOS:")
    for incentivo in CASO_SANTIAGO['contexto_economico']['incentivos_disponibles']:
        print(f"   * {incentivo}")


if __name__ == "__main__":
    # Ejecutar el caso de uso
    input_data = asyncio.run(ejecutar_caso_santiago())
    sizing_analysis = calcular_dimensionado_avanzado()
    analizar_restricciones_especiales()

    print("\n" + "="*60)
    print("RESUMEN CASO SANTIAGO:")
    print("="*60)
    print(" Caso de uso complejo estructurado correctamente")
    print(" Analisis de viabilidad tecnico-economica realizado")
    print(f" Viabilidad preliminar: {sizing_analysis['viabilidad']}")
    print(" Restricciones especiales identificadas")
    print(" Input preparado para Smart_Energy con analisis avanzado")
    print(" Listo para procesamiento completo por multiagente")