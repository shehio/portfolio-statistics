import datetime
import pandas as pd
import yfinance as yf


class ApiHelpers:

    @staticmethod
    def get_close_price(ticker: str, date: datetime) -> float:
        return ApiHelpers.__get_price_common(ticker, date, 'Close')

    @staticmethod
    def get_open_price(ticker: str, date: datetime) -> float:
        return ApiHelpers.__get_price_common(ticker, date, 'Open')

    @staticmethod
    def get_high_price(ticker: str, date: datetime) -> float:
        return ApiHelpers.__get_price_common(ticker, date, 'High')

    @staticmethod
    def get_low_price(ticker: str, date: datetime) -> float:
        return ApiHelpers.__get_price_common(ticker, date, 'Low')

    @staticmethod
    def get_splits(ticker: str, date: datetime) -> float:
        security = yf.Ticker(ticker)
        return ApiHelpers.__extract_number_from_series(security.splits, date)

    @staticmethod
    def get_dividends(ticker: str, date: datetime) -> float:
        security = yf.Ticker(ticker)
        return ApiHelpers.__extract_number_from_series(security.dividends, date)

    @staticmethod
    def get_range_splits(ticker: str, start_date: datetime, end_date: datetime) -> float:
        security = yf.Ticker(ticker)
        splits = ApiHelpers.__extract_range_from_series(security.splits, start_date, end_date)
        return float(splits.prod()) if splits.size else 0  # 2:1 and then 3:1 is 6:1.

    @staticmethod
    def get_range_dividends(ticker: str, start_date: datetime, end_date: datetime) -> float:
        security = yf.Ticker(ticker)
        return float(ApiHelpers.__extract_range_from_series(security.dividends, start_date, end_date).sum())

    @staticmethod
    def __get_price_common(ticker: str, date: datetime, field: str) -> float:
        # Returns the price on the given date, falling back to the most recent trading day before it
        # (e.g. for weekends and holidays), matching the behavior of older yfinance versions.
        # auto_adjust=False keeps the raw (unadjusted) prices that older yfinance versions returned by default.
        data = yf.download(
            ticker,
            start=date - datetime.timedelta(days=7),
            end=date + datetime.timedelta(days=1),
            progress=False,
            auto_adjust=False)
        values = data[field]
        if isinstance(values, pd.DataFrame):  # Newer yfinance returns multi-indexed (field, ticker) columns.
            values = values.iloc[:, 0]
        return float(values.iloc[-1])

    @staticmethod
    def __extract_number_from_series(series, date):
        data_frame = pd.DataFrame({'date': ApiHelpers.__normalize_dates(series.index), 'value': series.values})
        series_value = data_frame.loc[(data_frame['date'] == date.__str__())]['value']

        if series_value.size == 0:
            return 0
        return float(series_value.iloc[0])

    @staticmethod
    def __extract_range_from_series(series, start_date, end_date):
        # The start date is left out: it ends the previous range, so its events are already counted.
        data_frame = pd.DataFrame({'date': ApiHelpers.__normalize_dates(series.index), 'value': series.values})
        mask = (data_frame['date'] > start_date.__str__()) & (data_frame['date'] <= end_date.__str__())
        return data_frame.loc[mask]['value']

    @staticmethod
    def __normalize_dates(index):
        # Newer yfinance returns tz-aware timestamps (e.g. 09:30 America/New_York); strip both so
        # comparisons against plain date strings keep working.
        index = pd.to_datetime(index)
        if index.tz is not None:
            index = index.tz_localize(None)
        return index.normalize()