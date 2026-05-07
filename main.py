import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Cargamos el entorno y luego importamos el cliente
load_dotenv(".env.local")
from src.tinybird.client import tinybird

# PARTE 1 - PROCESAMIENTO (Validación de eventos)
def validate_events(events):
    stats = {
        "total_events": len(events), 
        "valid_events": 0, 
        "invalid_events": 0, 
        "duplicated_events": 0
    }
    valid_list = []
    seen_ids = set()
    valid_types = {"product_view", "add_to_cart", "purchase"}

    for ev in events:
        eid = ev.get("event_id")
        uid = ev.get("user_id")
        etype = ev.get("event_type")
        ts = ev.get("timestamp")

        # 1. Validaciones de campos requeridos y tipos
        if not eid or not uid or etype not in valid_types:
            stats["invalid_events"] += 1
            continue
        
        # 2. Validación de Timestamp (formato ISO)
        try:
            datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            stats["invalid_events"] += 1
            continue

        # 3. Regla de negocio: si es purchase, el precio debe ser mayor a 0
        try:
            price = float(ev.get("price", 0))
            if etype == "purchase" and price <= 0:
                stats["invalid_events"] += 1
                continue
        except ValueError:
            stats["invalid_events"] += 1
            continue

        # 4. Control de duplicados por event_id en el lote actual
        if eid in seen_ids:
            stats["duplicated_events"] += 1
            continue

        # Si pasa todas las validaciones
        seen_ids.add(eid)
        stats["valid_events"] += 1
        valid_list.append(ev)
        
    return stats, valid_list

# PARTE 3 - API (Lógica de ingesta y consulta)
def get_metrics(events, country=None):
    # Procesamos los eventos primero
    stats, clean_data = validate_events(events)
    print(f"Estadísticas de procesamiento: {stats}")
    
    if clean_data:
        print(f" Ingestando {len(clean_data)} eventos válidos...")
        # Corregimos el error anterior: el SDK espera los registros de uno en uno
        for record in clean_data:
            tinybird.ecommerce_events.ingest(record)

    # Consultamos las métricas al endpoint de Tinybird
    # Se pasan filtros dinámicos (como country)
    params = {}
    if country:
        params["country"] = country
    
    print(f"🔎 Consultando métricas finales en Tinybird...")
    result = tinybird.ecommerce_metrics.query(params)
    
    # Retornamos el primer registro de la respuesta si existe
    return result["data"][0] if result.get("data") else {}

if __name__ == "__main__":
    # Lote de datos de prueba (incluye un duplicado)
    test_batch = [
        {
            "event_id": "evt_001", 
            "user_id": "u_1", 
            "event_type": "product_view", 
            "product_id": "p_10", 
            "timestamp": "2026-05-07T10:00:00Z", 
            "price": 0, 
            "country": "CR"
        },
        {
            "event_id": "evt_002", 
            "user_id": "u_1", 
            "event_type": "purchase", 
            "product_id": "p_10", 
            "timestamp": "2026-05-07T10:05:00Z", 
            "price": 99.9, 
            "country": "CR"
        },
        {
            "event_id": "evt_001", 
            "user_id": "u_1", 
            "event_type": "product_view", 
            "product_id": "p_10", 
            "timestamp": "2026-05-07T10:00:00Z", 
            "price": 0, 
            "country": "CR"
        }
    ]

    print("--- 🏁 INICIANDO PRUEBA TÉCNICA ---")
    try:
        resultado_final = get_metrics(test_batch, country="CR")
        print("\n RESULTADOS OBTENIDOS:")
        print(json.dumps(resultado_final, indent=4))
    except Exception as e:
        print(f"\n Error durante la ejecución: {e}")