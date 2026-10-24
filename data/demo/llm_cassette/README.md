Кассета ответов LLM для `LLM_MODE=replay`: `<purpose>/<sha256>.json`, ключ — sha256 от purpose и нормализованного
replay_key. Сейчас пусто: при разработке ключа не было, демо работает на детерминированных фолбэках.
Заполнить: `ANTHROPIC_API_KEY=... LLM_MODE=record make demo`, затем прогнать демо-запросы.
