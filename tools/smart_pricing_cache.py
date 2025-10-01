# -*- coding: utf-8 -*-
"""
Smart Pricing Cache - Sistema de cache inteligente para precios de materiales
Optimiza busquedas y reduce costos de APIs manteniendo datos actualizados
"""

import json
import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from pathlib import Path


class SmartPricingCache:
    """
    Sistema de cache inteligente que optimiza busquedas de precios
    con politicas de expiracion diferenciadas por tipo de material
    """

    def __init__(self, cache_dir: str = "cache/pricing"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Politicas de cache por tipo de material (en horas)
        self.cache_policies = {
            "paneles_fotovoltaicos": 48,    # Precios estables, cache 48h
            "baterias": 72,                 # Tecnologia estable, cache 72h
            "inversores": 48,               # Precios moderadamente estables
            "controladores": 96,            # Tecnologia madura, cache 96h
            "estructura_montaje": 168,      # Precios muy estables, cache 1 semana
            "cableado": 120,                # Commodities, cache 5 dias
            "protecciones": 120,            # Estandares, cache 5 dias
            "accesorios": 168,              # Precios estables, cache 1 semana
            "default": 24                   # Cache por defecto 24h
        }

        # Configuracion de cache
        self.config = {
            "max_cache_size_mb": 50,        # Maximo 50MB de cache
            "cleanup_interval_hours": 24,   # Limpieza cada 24h
            "confidence_threshold": 0.6,    # Minima confianza para cachear
            "max_entries_per_material": 5   # Maximo 5 precios por material
        }

        # Estadisticas de cache
        self.stats = {
            "hits": 0,
            "misses": 0,
            "updates": 0,
            "cleanups": 0
        }

    async def get_cached_price(
        self,
        material_name: str,
        country: str,
        category: str = "default"
    ) -> Optional[Dict[str, Any]]:
        """
        Obtiene precio cacheado si esta disponible y vigente
        """

        cache_key = self._generate_cache_key(material_name, country)
        cache_file = self.cache_dir / f"{cache_key}.json"

        if not cache_file.exists():
            self.stats["misses"] += 1
            return None

        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)

            # Verificar si esta vigente
            if self._is_cache_valid(cached_data, category):
                self.stats["hits"] += 1
                return cached_data["best_price"]
            else:
                # Cache expirado, eliminar
                cache_file.unlink(missing_ok=True)
                self.stats["misses"] += 1
                return None

        except (json.JSONDecodeError, FileNotFoundError, KeyError):
            # Cache corrupto, eliminar
            cache_file.unlink(missing_ok=True)
            self.stats["misses"] += 1
            return None

    async def cache_price(
        self,
        material_name: str,
        country: str,
        price_data: Dict[str, Any],
        category: str = "default"
    ) -> bool:
        """
        Cachea precio con metadatos de validez
        """

        # Solo cachear si confianza es suficiente
        if price_data.get('confidence', 0) < self.config['confidence_threshold']:
            return False

        cache_key = self._generate_cache_key(material_name, country)
        cache_file = self.cache_dir / f"{cache_key}.json"

        # Cargar cache existente o crear nuevo
        cached_data = await self._load_or_create_cache_entry(cache_file, material_name, country, category)

        # Agregar nuevo precio
        cached_data["price_history"].append({
            **price_data,
            "cached_at": datetime.now().isoformat(),
            "category": category
        })

        # Mantener solo los mejores precios (ordenar por confianza)
        cached_data["price_history"].sort(key=lambda x: x.get('confidence', 0), reverse=True)
        cached_data["price_history"] = cached_data["price_history"][:self.config['max_entries_per_material']]

        # Actualizar mejor precio actual
        cached_data["best_price"] = cached_data["price_history"][0]
        cached_data["last_updated"] = datetime.now().isoformat()

        # Guardar cache
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cached_data, f, indent=2, ensure_ascii=False)

            self.stats["updates"] += 1
            return True

        except (OSError, json.JSONEncodeError) as e:
            print(f"ERROR Error guardando cache para {material_name}: {e}")
            return False

    async def _load_or_create_cache_entry(
        self,
        cache_file: Path,
        material_name: str,
        country: str,
        category: str
    ) -> Dict[str, Any]:
        """
        Carga entrada de cache existente o crea nueva
        """

        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass

        # Crear nueva entrada de cache
        return {
            "material_name": material_name,
            "country": country,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "price_history": [],
            "best_price": None
        }

    def _is_cache_valid(self, cached_data: Dict[str, Any], category: str) -> bool:
        """
        Verifica si el cache esta vigente segun politicas
        """

        last_updated = cached_data.get("last_updated")
        if not last_updated:
            return False

        try:
            updated_time = datetime.fromisoformat(last_updated)
            cache_duration_hours = self.cache_policies.get(category, self.cache_policies["default"])
            expiry_time = updated_time + timedelta(hours=cache_duration_hours)

            return datetime.now() < expiry_time

        except (ValueError, TypeError):
            return False

    def _generate_cache_key(self, material_name: str, country: str) -> str:
        """
        Genera clave unica para cache basada en material y pais
        """

        # Normalizar nombre del material
        normalized_name = self._normalize_material_name(material_name)

        # Crear hash unico
        key_string = f"{normalized_name}_{country.lower()}"
        return hashlib.md5(key_string.encode('utf-8')).hexdigest()

    def _normalize_material_name(self, material_name: str) -> str:
        """
        Normaliza nombre del material para consistencia en cache
        """

        # Convertir a minusculas y eliminar caracteres especiales
        normalized = material_name.lower()
        normalized = ''.join(c for c in normalized if c.isalnum() or c in ' -_')

        # Normalizar espacios
        normalized = ' '.join(normalized.split())

        return normalized

    async def cleanup_expired_cache(self) -> Dict[str, int]:
        """
        Limpia cache expirado y mantiene tamano controlado
        """

        cleanup_stats = {
            "files_checked": 0,
            "files_expired": 0,
            "files_deleted": 0,
            "size_freed_mb": 0
        }

        if not self.cache_dir.exists():
            return cleanup_stats

        for cache_file in self.cache_dir.glob("*.json"):
            cleanup_stats["files_checked"] += 1

            try:
                # Verificar si archivo esta expirado
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)

                category = cached_data.get("category", "default")

                if not self._is_cache_valid(cached_data, category):
                    # Cache expirado, eliminar
                    file_size = cache_file.stat().st_size
                    cache_file.unlink()

                    cleanup_stats["files_expired"] += 1
                    cleanup_stats["files_deleted"] += 1
                    cleanup_stats["size_freed_mb"] += file_size / (1024 * 1024)

            except (json.JSONDecodeError, FileNotFoundError, KeyError):
                # Archivo corrupto, eliminar
                try:
                    file_size = cache_file.stat().st_size
                    cache_file.unlink()
                    cleanup_stats["files_deleted"] += 1
                    cleanup_stats["size_freed_mb"] += file_size / (1024 * 1024)
                except:
                    pass

        # Verificar tamano total de cache
        total_size_mb = await self._get_cache_size_mb()
        if total_size_mb > self.config["max_cache_size_mb"]:
            cleanup_stats.update(await self._reduce_cache_size())

        self.stats["cleanups"] += 1
        return cleanup_stats

    async def _get_cache_size_mb(self) -> float:
        """
        Calcula tamano total del cache en MB
        """

        total_size = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                total_size += cache_file.stat().st_size
            except FileNotFoundError:
                pass

        return total_size / (1024 * 1024)

    async def _reduce_cache_size(self) -> Dict[str, int]:
        """
        Reduce tamano de cache eliminando archivos mas antiguos
        """

        reduction_stats = {
            "files_by_age_deleted": 0,
            "size_reduced_mb": 0
        }

        # Obtener archivos ordenados por fecha de modificacion
        cache_files = []
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                mtime = cache_file.stat().st_mtime
                cache_files.append((mtime, cache_file))
            except FileNotFoundError:
                pass

        # Ordenar por antiguedad (mas antiguos primero)
        cache_files.sort(key=lambda x: x[0])

        # Eliminar archivos hasta reducir tamano
        current_size_mb = await self._get_cache_size_mb()
        target_size_mb = self.config["max_cache_size_mb"] * 0.8  # Reducir a 80% del maximo

        for mtime, cache_file in cache_files:
            if current_size_mb <= target_size_mb:
                break

            try:
                file_size = cache_file.stat().st_size
                cache_file.unlink()

                current_size_mb -= file_size / (1024 * 1024)
                reduction_stats["files_by_age_deleted"] += 1
                reduction_stats["size_reduced_mb"] += file_size / (1024 * 1024)

            except FileNotFoundError:
                pass

        return reduction_stats

    async def get_cache_statistics(self) -> Dict[str, Any]:
        """
        Obtiene estadisticas completas del cache
        """

        cache_size_mb = await self._get_cache_size_mb()
        file_count = len(list(self.cache_dir.glob("*.json")))

        hit_rate = (
            self.stats["hits"] / (self.stats["hits"] + self.stats["misses"]) * 100
            if (self.stats["hits"] + self.stats["misses"]) > 0 else 0
        )

        return {
            "cache_stats": self.stats,
            "hit_rate_percentage": round(hit_rate, 2),
            "cache_size_mb": round(cache_size_mb, 2),
            "cache_files_count": file_count,
            "cache_policies": self.cache_policies,
            "config": self.config
        }

    async def invalidate_material_cache(self, material_name: str, country: str = None) -> int:
        """
        Invalida cache para un material especifico
        """

        files_deleted = 0

        if country:
            # Invalidar cache especifico
            cache_key = self._generate_cache_key(material_name, country)
            cache_file = self.cache_dir / f"{cache_key}.json"

            if cache_file.exists():
                cache_file.unlink()
                files_deleted = 1

        else:
            # Invalidar cache para el material en todos los paises
            normalized_name = self._normalize_material_name(material_name)

            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    with open(cache_file, 'r', encoding='utf-8') as f:
                        cached_data = json.load(f)

                    cached_material = self._normalize_material_name(
                        cached_data.get("material_name", "")
                    )

                    if cached_material == normalized_name:
                        cache_file.unlink()
                        files_deleted += 1

                except (json.JSONDecodeError, FileNotFoundError, KeyError):
                    pass

        return files_deleted

    async def preload_common_materials(self, common_materials: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Precarga cache con materiales comunes (para optimizacion)
        """

        preload_stats = {
            "materials_processed": 0,
            "cache_entries_created": 0,
            "errors": 0
        }

        for material_info in common_materials:
            preload_stats["materials_processed"] += 1

            try:
                # Simular precio base para materiales comunes
                base_price = {
                    "price": material_info.get("estimated_price", 100),
                    "confidence": 0.6,  # Confianza base para precios estimados
                    "source": "preload_estimation",
                    "title": f"Base price for {material_info['name']}",
                    "currency_original": "USD",
                    "price_original": material_info.get("estimated_price", 100)
                }

                success = await self.cache_price(
                    material_info["name"],
                    material_info.get("country", "Colombia"),
                    base_price,
                    material_info.get("category", "default")
                )

                if success:
                    preload_stats["cache_entries_created"] += 1

            except Exception as e:
                preload_stats["errors"] += 1
                print(f"ERROR Error precargando {material_info.get('name', 'unknown')}: {e}")

        return preload_stats