# pip install python-dotenv requests
from pathlib import Path
import requests
from datetime import datetime
from dotenv import load_dotenv
import os

# =========================
# CARGAR CREDENCIALES
# =========================
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / "credentials.env"

load_dotenv(ENV_FILE)
API_TOKEN = os.getenv("API_TOKEN")

if not API_TOKEN:
    print("❌ Error: No se encontró API_TOKEN en credentials.env")
    exit(1)

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

# =========================
# FUNCIÓN PARA OBTENER TASAS
# =========================
def obtener_tasas_por_fecha(fecha):
    """
    Obtiene tasas de cambio para una fecha específica
    fecha: string en formato YYYY-MM-DD
    """
    
    print(f"\n📅 Consultando tasas para: {fecha}\n")
    
    try:
        # SBS - COMPRA / VENTA (AVERAGE)
        print("🔍 Obteniendo SBS (Compra/Venta)...")
        url_sbs = "https://api.decolecta.com/v1/tipo-cambio/sbs/average"
        resp_sbs = requests.get(
            url_sbs, 
            headers=HEADERS, 
            params={"currency": "USD", "date": fecha},
            timeout=10
        )
        resp_sbs.raise_for_status()
        sbs_data = resp_sbs.json()
        
        compra_sbs = float(sbs_data["buy_price"])
        venta_sbs = float(sbs_data["sell_price"])
        
        # SUNAT
        print("🔍 Obteniendo SUNAT...")
        url_sunat = "https://api.decolecta.com/v1/tipo-cambio/sunat"
        resp_sunat = requests.get(
            url_sunat,
            headers=HEADERS,
            params={"date": fecha},
            timeout=10
        )
        resp_sunat.raise_for_status()
        sunat_data = resp_sunat.json()
        
        compra_sunat = float(sunat_data["buy_price"])
        venta_sunat = float(sunat_data["sell_price"])
        
        # SBS CONTABLE
        print("🔍 Obteniendo SBS Contable...")
        url_contable = "https://api.decolecta.com/v1/tipo-cambio/sbs/accounting"
        resp_contable = requests.get(
            url_contable,
            headers=HEADERS,
            params={"currency": "USD", "date": fecha},
            timeout=10
        )
        resp_contable.raise_for_status()
        contable_data = resp_contable.json()
        
        promedio_sbs = float(contable_data["price"])
        
        # ===== MOSTRAR RESULTADOS =====
        print("\n" + "="*60)
        print(f"📊 TASAS DE CAMBIO - {fecha}")
        print("="*60)
        
        print(f"\n💵 SBS (Superintendencia de Banca y Seguros)")
        print(f"   Compra:   {compra_sbs:.4f}")
        print(f"   Venta:    {venta_sbs:.4f}")
        print(f"   Promedio: {promedio_sbs:.4f}")
        
        print(f"\n🏛️  SUNAT (Superintendencia Nacional de Aduanas)")
        print(f"   Compra:   {compra_sunat:.4f}")
        print(f"   Venta:    {venta_sunat:.4f}")
        
        print("\n" + "="*60)
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error en la solicitud: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

# =========================
# MAIN
# =========================
def main():
    print("\n" + "🌍 CONSULTOR DE TASAS DE CAMBIO ".center(60, "="))
    
    while True:
        fecha_input = input("\n📅 Ingresa la fecha (YYYY-MM-DD) o 'salir': ").strip()
        
        if fecha_input.lower() == "salir":
            print("\n👋 ¡Hasta luego!")
            break
        
        # Validar formato de fecha
        try:
            datetime.strptime(fecha_input, "%Y-%m-%d")
            obtener_tasas_por_fecha(fecha_input)
        except ValueError:
            print("❌ Formato inválido. Usa YYYY-MM-DD (ej: 2026-02-05)")

if __name__ == "__main__":
    main()
