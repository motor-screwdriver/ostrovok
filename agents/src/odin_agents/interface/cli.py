"""CLI: `python -m odin_agents [run|seed|refresh|sync|purge-invented|reverify-all|recollect CODE...]`.

Без аргументов — воркер-луп.
"""

import argparse
import asyncio
import contextlib
import signal
import sys

import structlog
from odin_common.logging import setup_logging

from odin_agents.application.orchestrator import recollect, reverify_all, run_refresh, seed_all
from odin_agents.application.purge import invented
from odin_agents.bootstrap import App, build_app
from odin_agents.infrastructure.files import LabelTruth, load_specs
from odin_agents.infrastructure.purge import purge, simulator_answers
from odin_agents.interface.health import start_health
from odin_agents.interface.worker import maintenance, worker


async def sync_catalog(app: App) -> int:
    """YAML-каталог → features (новые и изменённые; признаки агента не трогаем)."""
    async with app.ctx.uow() as repo:
        return sum([await repo.sync_feature(spec) for spec in load_specs(app.settings.catalog_dir)])


async def purge_invented(app: App) -> dict[str, int]:
    """Одноразово: убрать ответы симулятора, которых нет в разметке (идемпотентно)."""
    truth = await LabelTruth.load(app.settings.labels_path, app.engine)
    async with app.engine.begin() as conn:
        return await purge(conn, invented(await simulator_answers(conn), truth))


async def run(app: App) -> None:
    await sync_catalog(app)
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)
    server = await start_health(app.engine, app.settings.health_port)
    tasks = [asyncio.create_task(worker(app, stop)) for _ in range(app.settings.concurrency)]
    tasks.append(asyncio.create_task(maintenance(app, stop)))
    await stop.wait()
    server.close()
    for t in tasks:
        t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


async def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="odin_agents")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("run", help="воркер-луп (по умолчанию)")
    sub.add_parser("seed", help="стартовый засев: fan_out всех признаков каталога")
    sub.add_parser("sync", help="загрузить catalog/features в БД")
    sub.add_parser("purge-invented", help="убрать выдуманные симулятором ответы (нет строки в разметке)")
    sub.add_parser("reverify-all", help="поставить verify на все значения: пересвёртка живой БД новыми правилами")
    sub.add_parser("recollect", help="пересобрать значения признаков (новая логика инструментов)").add_argument(
        "codes", nargs="+"
    )
    r = sub.add_parser("refresh", help="актуализация: истёкшие значения → stale + collect")
    r.add_argument("--clock-offset-days", type=float, default=None)
    args = p.parse_args(argv)
    setup_logging("agents")
    if args.cmd not in (None, "run"):  # разовые команды печатают результат в stdout, логи — в stderr
        structlog.configure(logger_factory=structlog.PrintLoggerFactory(sys.__stderr__))
    app = await build_app(offset_days=getattr(args, "clock_offset_days", None))
    try:
        if args.cmd in (None, "run"):
            await run(app)
        elif args.cmd == "sync":
            print(f"sync: changed={await sync_catalog(app)}")
        elif args.cmd == "purge-invented":
            print("purge-invented: " + " ".join(f"{k}={v}" for k, v in (await purge_invented(app)).items()))
        elif args.cmd == "reverify-all":
            print(f"reverify-all: verify={await reverify_all(app.ctx)}")
        elif args.cmd == "recollect":
            print(f"recollect: collect={await recollect(app.ctx, args.codes)}")
        elif args.cmd == "seed":
            await sync_catalog(app)
            print(f"seed: fan_out={await seed_all(app.ctx)}")
        else:
            await sync_catalog(app)
            res = await run_refresh(app.ctx)
            print(f"refresh: stale={res['stale']} jobs={res['jobs']}")
    finally:
        await app.engine.dispose()
    return 0


def entry() -> None:
    with contextlib.suppress(KeyboardInterrupt):
        sys.exit(asyncio.run(main(sys.argv[1:])))
