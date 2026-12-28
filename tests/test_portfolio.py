from src.apihelpers import ApiHelpers
from src.currency import Currency
from src.portfolio import Portfolio
from src.portfoliohelpers import PortfolioHelpers
from src.security import Security
from src.transaction import Transaction

from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

WEEK1, WEEK2, WEEK3 = date(2020, 5, 1), date(2020, 5, 8), date(2020, 5, 15)


def series(events):
    return pd.Series(list(events.values()), index=pd.to_datetime(list(events)), dtype=float)


@pytest.fixture
def market(monkeypatch):
    # Every ticker costs 50 and has the dividends and splits that the test puts here.
    events = SimpleNamespace(dividends=series({}), splits=series({}))
    monkeypatch.setattr('src.apihelpers.yf.Ticker', lambda ticker: events)
    monkeypatch.setattr(ApiHelpers, 'get_close_price', staticmethod(lambda ticker, day: 50.0))
    return events


def stock(ticker, shares):
    return Security(ticker, shares, 'NASDAQ', Currency.Dollars)


def portfolio_of(*securities, **kwargs):
    return Portfolio(Security('CASHX', 1000, 'None', Currency.Dollars), WEEK1, np.array(securities), **kwargs)


def holdings(portfolio):
    return {security.ticker: security.shares for security in portfolio.securities}


def trade(portfolio, security):
    transaction = Transaction(WEEK2, security, security.shares, 0.001, Currency.Dollars)
    return PortfolioHelpers.make_trade(portfolio, security, transaction)


def test_trade_adds_a_security_the_portfolio_does_not_hold(market):
    after = trade(portfolio_of(stock('AAPL', 5)), stock('ALK', 10))
    assert holdings(after) == {'AAPL': 5, 'ALK': 10}
    assert after.cash.shares == pytest.approx(1000 - 500 - 0.5)


def test_trade_merges_shares_and_leaves_its_inputs_alone(market):
    before, bought = portfolio_of(stock('AAPL', 5)), stock('AAPL', 3)
    assert holdings(trade(before, bought)) == {'AAPL': 8}
    assert holdings(before) == {'AAPL': 5}
    assert bought.shares == 3


def test_event_on_a_week_end_counts_once(market):
    market.dividends = series({'2020-05-08': 0.8})
    market.splits = series({'2020-05-08': 2})
    assert ApiHelpers.get_range_dividends('AAPL', WEEK1, WEEK2) == pytest.approx(0.8)
    assert ApiHelpers.get_range_dividends('AAPL', WEEK2, WEEK3) == 0
    assert ApiHelpers.get_range_splits('AAPL', WEEK1, WEEK2) == 2
    assert ApiHelpers.get_range_splits('AAPL', WEEK2, WEEK3) == 0


def test_splits_multiply(market):
    market.splits = series({'2020-05-04': 2, '2020-05-06': 3})
    assert ApiHelpers.get_range_splits('AAPL', WEEK1, WEEK2) == 6


def test_split_returns_a_new_portfolio(market):
    market.splits = series({'2020-05-06': 2})
    before = portfolio_of(stock('AAPL', 5), stock('ALK', 10), transactions_history='history', constraints='limits')
    after = PortfolioHelpers.get_portfolio_after_splits(before, WEEK1, WEEK2)
    assert holdings(after) == {'AAPL': 10, 'ALK': 20}
    assert holdings(before) == {'AAPL': 5, 'ALK': 10}
    assert (after.transactions_history, after.constraints) == ('history', 'limits')


def test_dividends_add_up_and_keep_the_history(market):
    market.dividends = series({'2020-05-06': 0.5})
    before = portfolio_of(stock('AAPL', 10), transactions_history='history', constraints='limits', dividends=2)
    after = PortfolioHelpers.collect_dividends_if_any(before, WEEK1, WEEK2)
    assert after.cash.shares == pytest.approx(1005)
    assert after.dividends == pytest.approx(7)
    assert (after.transactions_history, after.constraints) == ('history', 'limits')
