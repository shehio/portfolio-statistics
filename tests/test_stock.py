from src.currency import Currency
from src.security import Security


def test_init_stock():
    stock = Security('AAPL', 10, 'NASDAQ', Currency.Dollars)
    assert stock.ticker == 'AAPL'
    assert stock.shares == 10
