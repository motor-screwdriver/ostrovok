"""parse_pages: фото и видео (рилс) становятся кандидатами, прочие форматы — мимо."""

from odin_data.infrastructure.commons import parse_pages


def _page(url: str) -> dict:
    return {
        "title": "File:Hotel Marina Sunset",
        "imageinfo": [
            {
                "url": url,
                "thumburl": "https://commons/thumb.jpg",
                "extmetadata": {
                    "LicenseShortName": {"value": "CC BY-SA 4.0"},
                    "Artist": {"value": "<b>Ann</b>"},
                },
            }
        ],
    }


def test_photos_and_videos_are_candidates_other_files_are_dropped() -> None:
    doc = {
        "query": {
            "pages": {
                "1": _page("https://commons/1.jpg"),
                "2": _page("https://commons/2.webm?utm_source=x"),
                "3": _page("https://commons/3.pdf"),
            }
        }
    }

    out = parse_pages(doc, "geo")

    assert [p.url.rsplit(".", 1)[1].split("?")[0] for p in out] == ["jpg", "webm"]
    assert out[0].license == "CC BY-SA 4.0" and out[0].author == "Ann"  # разметка чистится от html
