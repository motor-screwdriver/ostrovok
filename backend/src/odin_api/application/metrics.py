"""Метрики бизнес-уровня (HTTP-метрики — в interface)."""

from prometheus_client import Counter, Gauge, Histogram

SEARCH_REQUESTS = Counter("odin_search_requests_total", "Поисковые запросы", ["parsed_by"])
SEARCH_UNMAPPED = Counter("odin_search_unmapped_requests_total", "Поисковые запросы с нераспознанными частями")
SEARCH_LATENCY = Histogram(
    "odin_search_latency_seconds", "Время поиска целиком", buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10)
)
EXPLAIN_LATENCY = Histogram(
    "odin_search_explain_seconds", "Время до готовых объяснений", buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10)
)
FEATURE_VALUES = Gauge("odin_feature_values", "Значения признаков по статусам", ["feature_code", "status"])
FEATURE_COVERAGE = Gauge("odin_feature_coverage_ratio", "Доля юнитов с известным значением", ["feature_code"])
