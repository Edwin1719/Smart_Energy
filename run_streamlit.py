# -*- coding: utf-8 -*-
"""
Script para ejecutar la aplicación Streamlit Smart Energy
"""

import subprocess
import sys
import os

def run_streamlit():
    """Ejecuta la aplicación Streamlit"""

    # Cambiar al directorio del proyecto
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)

    # Verificar que existe el archivo .env
    if not os.path.exists('.env'):
        print("⚠️  ADVERTENCIA: No se encontró el archivo .env")
        print("   Asegúrate de configurar OPENAI_API_KEY en .env")
        print()

    # Comando para ejecutar Streamlit
    cmd = [sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.port=8501"]

    print("🚀 Iniciando Smart Energy Web App...")
    print(f"📂 Directorio: {project_dir}")
    print("🌐 URL: http://localhost:8501")
    print("⏹️  Presiona Ctrl+C para detener")
    print("-" * 50)

    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n⏹️  Aplicación detenida por el usuario")
    except FileNotFoundError:
        print("❌ Error: Streamlit no está instalado")
        print("   Ejecuta: pip install streamlit")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == "__main__":
    run_streamlit()