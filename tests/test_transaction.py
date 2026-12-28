from src.apihelpers import ApiHelpers
from src.currency import Currency
from src.security import Security
from src.transaction import Transaction

from datetime import date

import pytest


@pytest.mark.parametrize('shares, value, cost', [(10, 500, 0.5), (-10, -500, 0.5)])
def test_price_includes_the_fee(monkeypatch, shares, value, cost):
    monkeypatch.setattr(ApiHelpers, 'get_close_price', staticmethod(lambda ticker, day: 50.0))
    security = Security('AAPL', shares, 'NASDAQ', Currency.Dollars)
    transaction = Transaction(date(2020, 4, 3), security, shares, 0.001, Currency.Dollars)
    assert transaction.transaction_value == pytest.approx(value)
    assert transaction.transaction_cost == pytest.approx(cost)
    assert transaction.price == pytest.approx(value + cost)
