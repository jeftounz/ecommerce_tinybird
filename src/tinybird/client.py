import os
from tinybird_sdk import Tinybird
from src.tinybird.tinybird_resources import ecommerce_events, ecommerce_metrics

tinybird = Tinybird({
    "datasources": {"ecommerce_events": ecommerce_events},
    "pipes": {"ecommerce_metrics": ecommerce_metrics},
    "base_url": os.getenv("TINYBIRD_API_URL"),
    "token": os.getenv("TINYBIRD_TOKEN"),
})