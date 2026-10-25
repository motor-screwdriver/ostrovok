"""Метрики воркера (Prometheus, порт 9101). Вызовы LLM считает odin_common.llm."""

from prometheus_client import Counter, Gauge, Histogram

JOBS_DEPTH = Gauge("odin_jobs_depth", "Задачи в очереди", ["kind", "status"])
JOB_DURATION = Histogram("odin_job_duration_seconds", "Длительность задачи", ["kind", "outcome"])
JOB_ERRORS = Counter("odin_job_errors_total", "Ошибки задач", ["kind", "outcome"])  # retry | dead
VERIFY_OUTCOMES = Counter("odin_verify_total", "Итоги свёртки", ["feature_code", "status"])
HOTELIER_QUESTIONS = Counter("odin_hotelier_questions_total", "Вопросы отельеру", ["feature_code", "reason"])
HOTELIER_ANSWERS = Counter("odin_hotelier_answers_total", "Разобранные ответы отельера", ["understood", "parser"])
OBSERVATIONS = Counter("odin_observations_total", "Записанные наблюдения", ["feature_code", "method"])

INDEPENDENT_CHECKS = Counter(
    "odin_independent_checks_total", "Независимые проверки заявлений", ["feature_code", "status"]
)
COLLECTION_OUTCOMES = Counter("odin_collection_outcomes_total", "Результаты сбора, не статусы задач", ["outcome"])
SOURCE_FAILURES = Counter("odin_source_failures_total", "Отказы источников", ["tool", "category"])
