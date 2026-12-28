from src.apihelpers import ApiHelpers

from datetime import date

import pytest


@pytest.mark.network
def test_get_close_price():
    # The market was closed on 10 April 2020 (Good Friday), so this is the close of 9 April.
    assert ApiHelpers.get_close_price('DOW', date(2020, 4, 10)) == pytest.approx(36.56, abs=0.01)
