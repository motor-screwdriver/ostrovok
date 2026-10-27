"""Ссылка отельера: токен привязан к отелю и секрету; без секрета кабинет открыт."""

import pytest

from odin_api.application.errors import Forbidden
from odin_api.application.hotelier_access import HotelierAccess

HOTEL = "21111111-1111-4111-8111-111111111111"


def test_token_is_stable_per_hotel_and_secret() -> None:
    a = HotelierAccess("one")

    assert a.token(HOTEL) == a.token(HOTEL.upper()) and a.token(HOTEL) != HotelierAccess("two").token(HOTEL)
    assert a.link("http://x/", HOTEL) == f"http://x/#/hotelier?hotel={HOTEL}&token={a.token(HOTEL)}"
    a.check(HOTEL, a.token(HOTEL))


@pytest.mark.parametrize("token", [None, "", "wrong"])
def test_wrong_or_missing_token_is_forbidden(token: str | None) -> None:
    with pytest.raises(Forbidden):
        HotelierAccess("one").check(HOTEL, token)


def test_without_secret_everything_is_open() -> None:
    open_access = HotelierAccess(None)

    open_access.check(HOTEL, None)
    assert not open_access.enabled
