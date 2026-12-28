from src.iohelpers import IoHelpers

from datetime import date

import importlib.util
import os
import pytest


HOLDINGS_DIRECTORY = os.path.join(os.path.dirname(__file__), '..', 'assignments', 'statements', 'holdings')


# assignments/assignment4.py shadows the assignments/assignment4 package, so question2 cannot be
# imported by name.
def load_question2():
    path = os.path.join(os.path.dirname(__file__), '..', 'assignments', 'assignment4', 'question2.py')
    spec = importlib.util.spec_from_file_location('question2', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_cash_holdings(file_name):
    holdings = IoHelpers.get_securities_from_holdings_file(os.path.join(HOLDINGS_DIRECTORY, file_name))
    return {'CASHX': holdings['CASHX']}


# The Liquidity Reserve is the one sector whose value needs no market prices, so it pins the cash
# flow contamination down exactly: the account took a 100,000 deposit in the week ending 2020-04-09
# and cash went from 739 to 101,425. Valuing the end of week holdings turned that into a 13,624.63%
# weekly "return", which is what sits in the committed S-yassers-2020-04-24.csv.
def test_sector_return_leaves_out_the_week_s_cash_flows():
    question2 = load_question2()

    beginning_of_week = date(2020, 4, 3)
    end_of_week = date(2020, 4, 9)

    holdings1 = read_cash_holdings('H-yassers-2020-04-03.csv')
    holdings2 = read_cash_holdings('H-yassers-2020-04-09.csv')
    sectors1 = question2.get_sectors_from_holdings(holdings1, {})
    sectors2 = question2.get_sectors_from_holdings(holdings2, {})

    flow_contaminated_returns = question2.get_returns_per_sector(
        question2.get_money_by_sector(sectors1, holdings1, beginning_of_week),
        question2.get_money_by_sector(sectors2, holdings2, end_of_week))
    assert flow_contaminated_returns[question2.CASH_SECTOR] * 100 == pytest.approx(13624.627875507444)

    returns = question2.get_returns_per_sector_for_week(sectors1, holdings1, beginning_of_week, end_of_week)
    assert returns[question2.CASH_SECTOR] == 0
