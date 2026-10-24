from prometheus_client import Counter, Gauge, Histogram

SOURCE_REQUESTS = Counter("odin_source_requests_total", "Запросы к внешним источникам", ["source", "status"])
SOURCE_LATENCY = Histogram("odin_source_latency_seconds", "Задержка внешних источников", ["source"])
CACHE_HITS = Counter("odin_cache_hits_total", "Попадания в кэш источников", ["source", "layer"])
CIRCUIT_STATE = Gauge("odin_circuit_state", "Брейкер источника: 0 closed, 1 half_open, 2 open", ["source"])
