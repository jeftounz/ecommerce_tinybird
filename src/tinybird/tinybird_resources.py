from tinybird_sdk import define_datasource, define_endpoint, define_token, engine, node, t

app_token = define_token("app_token")

# PARTE 4: Modelado y Duplicados
ecommerce_events = define_datasource(
    "ecommerce_events",
    {
        "schema": {
            "event_id": t.string(),
            "user_id": t.string(),
            "event_type": t.string().low_cardinality(),
            "product_id": t.string(),
            "timestamp": t.date_time64(3),
            "price": t.float64(),
            "country": t.string().low_cardinality(),
        },
        "engine": engine.merge_tree({
            "sorting_key": ["timestamp", "event_id"],
            "ver": "timestamp"
        }),
        "tokens": [{"token": app_token, "scope": "APPEND"}],
    },
)

# PARTE 2: Métricas
ecommerce_metrics = define_endpoint(
    "ecommerce_metrics",
    {
        "nodes": [
            node({
                "name": "analytics",
                "sql": """
                    SELECT
                        round(sumIf(price, event_type = 'purchase'), 2) AS total_revenue,
                        countIf(event_type = 'purchase') AS purchases,
                        uniqExact(user_id) AS unique_users,
                        round(
                            uniqExactIf(user_id, event_type = 'purchase') / 
                            nullIf(uniqExactIf(user_id, event_type = 'product_view'), 0), 
                        4) AS conversion_rate,
                        topK(5)(product_id) AS top_products
                    FROM ecommerce_events
                    WHERE 1=1
                    {% if defined(country) %} AND country = {{String(country)}} {% end %}
                """,
            })
        ],
        "output": {
            "total_revenue": t.float64(),
            "purchases": t.uint64(),
            "unique_users": t.uint64(),
            "conversion_rate": t.float64(),
            "top_products": t.array(t.string()),
        },
        "tokens": [{"token": app_token, "scope": "READ"}],
    },
)