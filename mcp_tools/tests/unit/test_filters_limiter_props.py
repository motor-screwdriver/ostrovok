import pytest
from hypothesis import given
from hypothesis import strategies as st

from odin_mcp.domain.model import ToolFailure
from odin_mcp.infrastructure.db.filters import compile_filter
from odin_mcp.infrastructure.http.limiter import bucket_step


def test_compile_filter_osm_kind_and_tags_use_only_bound_parameters():
    lay = compile_filter(
        {"layer": "osm", "kind": "poi", "tags": {"amenity": ["bar", "pub"], "wheelchair": "*", "name": "O'Brien"}}
    )

    assert lay.table == "osm_features"
    assert lay.params["kind"] == "poi" and lay.params["tv0"] == ["bar", "pub"] and "O'Brien" in lay.params.values()
    assert "O'Brien" not in lay.where_sql and "bar" not in lay.where_sql  # значения только параметрами
    assert "jsonb_exists" in lay.where_sql


@pytest.mark.parametrize(
    ("flt", "table", "param"),
    [
        ({"layer": "overture", "category": "cafe"}, "overture_places", ("category", "cafe")),
        ({"layer": "city:wifi"}, "city_points", ("dataset", "wifi")),
    ],
)
def test_compile_filter_other_layers(flt, table, param):
    lay = compile_filter(flt)

    assert lay.table == table and lay.params[param[0]] == param[1]


@pytest.mark.parametrize(
    "flt", [{}, {"layer": ""}, {"layer": "city:"}, {"layer": "mongo"}, {"layer": "osm", "tags": [1]}]
)
def test_compile_filter_rejects_bad_input(flt):
    with pytest.raises(ToolFailure) as err:
        compile_filter(flt)

    assert err.value.code == "invalid_input"


@given(key=st.text(max_size=30), value=st.text(max_size=30).filter(lambda v: v != "*"))  # "*" — маска «ключ есть»
def test_compile_filter_never_inlines_user_text(key, value):
    lay = compile_filter({"layer": "osm", "tags": {key: value}})

    assert lay.params["tk0"] == key and lay.params["tv0"] == value
    assert "CAST(:tk0 AS text)" in lay.where_sql and "CAST(:tv0 AS text)" in lay.where_sql


@given(
    tokens=st.floats(0, 100),
    ts=st.floats(0, 1e6),
    dt=st.floats(-10, 1000),
    rate=st.floats(0.01, 100),
    burst=st.floats(1, 100),
)
def test_bucket_step_invariants(tokens, ts, dt, rate, burst):
    tokens = min(tokens, burst)

    new_tokens, wait = bucket_step(tokens, ts, ts + dt, rate, burst)

    assert 0.0 <= new_tokens <= burst and wait >= 0.0
    # ждём, только когда токенов нет или время ушло назад (резерв в будущем)
    assert wait == 0.0 or new_tokens == 0.0 or dt < 0


def test_compile_filter_star_value_means_key_exists_without_value_param():
    lay = compile_filter({"layer": "osm", "tags": {"shop": "*"}})

    assert lay.params == {"tk0": "shop"} and "jsonb_exists" in lay.where_sql
