"""Записанные (упрощённые, но по реальной схеме) ответы внешних источников для MockTransport."""

import json
from math import cos, radians
from typing import Any

import httpx

from tests.support.world_db import hotel_latlon

HOME = "<html><head><title>Hotel Test</title><style>.x{}</style><script>var a=1;</script></head><body><h1>Hotel Test</h1><p>Pets are welcome  in our hotel.</p><p>We offer free Wi-Fi.</p></body></html>"


def _json(data: Any, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json=data, headers={"Date": "Fri, 23 Oct 2026 10:00:00 GMT"})


def _route(request: httpx.Request) -> httpx.Response:
    pts = request.url.params.get_list("point")
    ll = [tuple(float(v) for v in p.split(",")) for p in pts]
    return _json(
        {
            "paths": [
                {
                    "distance": 480.0,
                    "time": 345_000,
                    "ascend": 4.0,
                    "descend": 1.0,
                    "points": {"coordinates": [[lon, lat, 5.0] for lat, lon in ll]},
                    "details": {"road_class": [[0, 1, "footway"]]},
                }
            ]
        }
    )


def _gh(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/route":
        return _route(request)
    ring = [[2.17, 41.38], [2.18, 41.38], [2.18, 41.39], [2.17, 41.39], [2.17, 41.38]]
    return _json({"polygons": [{"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]}}]})


def _otp(_: httpx.Request) -> httpx.Response:
    leg = {"mode": "BUS", "duration": 600, "route": {"shortName": "N7"}, "from": {"name": "A"}, "to": {"name": "B"}}
    walk = {"mode": "WALK", "duration": 120, "route": None, "from": {"name": "B"}, "to": {"name": "Hotel"}}
    return _json({"data": {"plan": {"itineraries": [{"duration": 720, "legs": [leg, walk]}]}}})


def _air(_: httpx.Request) -> httpx.Response:
    cur = {
        "pm10": 17.3,
        "pm2_5": 10.8,
        "nitrogen_dioxide": 57.5,
        "ozone": 29.0,
        "sulphur_dioxide": 4.4,
        "european_aqi": 59,
    }
    return _json({"current": cur})


def _archive(_: httpx.Request) -> httpx.Response:
    days = [f"2025-{m:02d}-{d:02d}" for m in range(1, 13) for d in (1, 2)]
    n = len(days)
    daily = {"time": days, "temperature_2m_mean": [15.0] * n, "precipitation_sum": [1.0] * n,
             "sunshine_duration": [30000.0] * n, "daylight_duration": [40000.0] * n}  # fmt: skip
    return _json({"daily": daily})


def _marine(_: httpx.Request) -> httpx.Response:
    stamps = [f"2025-{m:02d}-01T00:00" for m in range(1, 13)]
    return _json(
        {"hourly": {"time": stamps, "sea_surface_temperature": [12.0, 12, 13, 14, 17, 20, 23, 25, 24, 21, 17, 14]}}
    )


def _soda(_: httpx.Request) -> httpx.Response:
    row = {
        "nom_estacio": "Barcelona (Test)",
        "data": "2026-10-23T00:00:00.000",
        "unitats": "ug/m3",
        "latitud": "41.38",
        "longitud": "2.18",
    }
    return _json(
        [
            {**row, "contaminant": "NO2", "h01": "30", "h02": "35"},
            {**row, "contaminant": "PM10", "h01": "20", "h02": None},
        ]
    )


def _openaq(request: httpx.Request) -> httpx.Response:
    if request.url.path.endswith("/latest"):
        return _json({"results": [{"sensorsId": 1, "value": 14.0}, {"sensorsId": 2, "value": 40.0}]})
    sensors = [{"id": 1, "parameter": {"name": "pm25"}}, {"id": 2, "parameter": {"name": "no2"}}]
    return _json({"results": [{"id": 7, "name": "OpenAQ Test", "distance": 900, "sensors": sensors}]})


def _eea(_: httpx.Request) -> httpx.Response:
    attrs = {"bathingWaterName": "PLAYA TEST", "latitude": 41.38, "longitude": 2.19, "qualityStatus": "Excellent"}
    return _json({"fieldAliases": {"qualityStatus": "2024"}, "features": [{"attributes": attrs}]})


def _wikidata(request: httpx.Request) -> httpx.Response:
    if "Torre Test" in request.url.params.get(
        "query", ""
    ):  # поиск ориентира: башня 100 м в 600 м к востоку, за стеной 30 м
        lat, lon = hotel_latlon()
        tower = {"item": {"value": "http://www.wikidata.org/entity/Q999"}, "itemLabel": {"value": "Torre Test"},
                 "coord": {"value": f"Point({lon + 600 / 111_320 / cos(radians(lat))} {lat})"}, "height": {"value": "100"}}  # fmt: skip
        return _json({"results": {"bindings": [tower]}})
    b = {"item": {"value": "http://www.wikidata.org/entity/Q1"}, "itemLabel": {"value": "Casa Test"},
         "dist": {"value": "0.03"}, "inception": {"value": "1905-01-01T00:00:00Z"}}  # fmt: skip
    return _json({"results": {"bindings": [b, b]}})


def _hotel_site(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/robots.txt":
        return httpx.Response(404)
    return httpx.Response(200, text=HOME, headers={"Date": "Fri, 23 Oct 2026 10:00:00 GMT"})


HOSTS = {
    "gh.test": _gh,
    "otp.test": _otp,
    "air-quality-api.open-meteo.com": _air,
    "archive-api.open-meteo.com": _archive,
    "marine-api.open-meteo.com": _marine,
    "analisi.transparenciacatalunya.cat": _soda,
    "api.openaq.org": _openaq,
    "water.discomap.eea.europa.eu": _eea,
    "query.wikidata.org": _wikidata,
    "commons.wikimedia.org": lambda _: _json({"query": {"geosearch": [{"title": "File:Casa Test.jpg", "dist": 20.0}]}}),
    "barcelona.publicbikesystem.net": lambda _: _json(
        {"data": {"stations": [{"station_id": "1", "lat": 41.3866, "lon": 2.1706}]}}
    ),
    "api.openchargemap.io": lambda request: _json(
        [
            {
                "StatusTypeID": 50,
                "NumberOfPoints": 2,
                "AddressInfo": {
                    "Title": "Parking Test",
                    "Latitude": float(request.url.params["latitude"]) + 0.001,
                    "Longitude": float(request.url.params["longitude"]),
                },
            }
        ]
    ),
    "opencellid.org": lambda _: _json({"count": 3, "cells": [{"radio": "LTE"}, {"radio": "LTE"}, {"radio": "NR"}]}),
    "graph.mapillary.com": lambda _: _json(
        {"data": [{"id": "1", "thumb_1024_url": "https://img.test/1.jpg", "captured_at": 1, "compass_angle": 90}]}
    ),
    "hotel.test": _hotel_site,
}


def handler(request: httpx.Request) -> httpx.Response:
    fn = HOSTS.get(request.url.host)
    return fn(request) if fn else httpx.Response(500, text=json.dumps({"unexpected": str(request.url)}))
