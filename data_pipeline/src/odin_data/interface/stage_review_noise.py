"""Этап review_noise: карта шума против жалоб гостей в отзывах Островка (domain/review_noise.py).

Выход: data/labels/review_noise.md и review_noise.prom — во сколько раз чаще гости жалуются на уличный шум у
громких по карте отелей (и внутренний шум как отрицательный контроль), с интервалом и p по отелям.
"""

import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.review_noise import LOUD_LN_DB, Contrast, HotelReviews, bands, complaint_kinds, contrast
from odin_data.infrastructure import db, labels_independent

log = structlog.get_logger()
LN_SQL = """SELECT h.id, max(n.db_value) FROM hotels h JOIN noise_facades n ON n.layer = 'total' AND n.period = 'ln'
            AND ST_DWithin(n.geom, h.geom, 30) GROUP BY h.id"""


def review_noise(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        ln = dict(conn.execute(LN_SQL).fetchall())
        cards = labels_independent.cards(conn, s.cache_dir)
    hotels = []
    for hid, card in cards:
        if card.reviews and hid in ln:
            kinds = [complaint_kinds(text) for text in card.reviews]
            hotels.append(HotelReviews(float(ln[hid]), len(kinds), sum(k[0] for k in kinds), sum(k[1] for k in kinds)))
    result = [contrast(hotels, "street"), contrast(hotels, "inner")]
    (s.labels_dir / "review_noise.md").write_text(report_md(hotels, result), encoding="utf-8")
    (s.labels_dir / "review_noise.prom").write_text(prom_text(hotels, result), encoding="utf-8")
    log.info("review_noise_done", hotels=len(hotels), **{f"ratio_{c.kind}": round(c.ratio, 2) for c in result})


def report_md(hotels: list[HotelReviews], result: list[Contrast]) -> str:
    kind = {"street": "уличный шум", "inner": "соседи/стены (контроль)"}
    rows = [f"| {kind[c.kind]} | {c.complaints} | {c.loud_rate:.1%} | {c.quiet_rate:.1%} | {c.ratio:.2f} "
            f"({c.ci_low:.2f}–{c.ci_high:.2f}) | {c.p_value:.4f} |" for c in result]  # fmt: skip
    band_rows = [
        f"| {b['band']} | {b['hotels']} | {b['reviews']} | {b['street']} | {b['rate']:.1%} |" for b in bands(hotels)
    ]
    return (
        "# Карта шума против отзывов гостей\n\n"
        f"Отелей с отзывами и картой: {len(hotels)}, отзывов {sum(h.reviews for h in hotels)} (избранные отзывы "
        f"карточки Островка). Громкий отель — самый шумный фасад карты в 30 м с Ln ≥ {LOUD_LN_DB:.0f} дБ. Интервал — "
        "бутстрэп по отелям, p — перестановка Ln между отелями (односторонний).\n\n"
        "| жалоба | всего | доля у громких | доля у остальных | во сколько раз (95% ДИ) | p |\n"
        "|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\n## Уличные жалобы по полосам ночного шума карты\n\n| Ln карты, дБ | отелей | отзывов | жалоб | доля |\n"
        "|---|---|---|---|---|\n" + "\n".join(band_rows) + "\n"
    )


def prom_text(hotels: list[HotelReviews], result: list[Contrast]) -> str:
    out = []
    for name in ("ratio", "ci_low", "ci_high", "p_value", "loud_rate", "quiet_rate", "complaints"):
        out.append(f"# TYPE odin_review_noise_{name} gauge")
        out += [f'odin_review_noise_{name}{{kind="{c.kind}"}} {getattr(c, name)}' for c in result]
    out.append("# TYPE odin_review_noise_band_rate gauge")
    out += [f'odin_review_noise_band_rate{{band="{b["band"]}"}} {b["rate"]}' for b in bands(hotels)]
    return "\n".join(out) + "\n"
