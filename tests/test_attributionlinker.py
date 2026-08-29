from src.performance.attributionlinker import AttributionLinker
from src.performance.portfolioattribution import PortfolioAttribution

import numpy as np
import pytest


portfolio_weights = np.array([0.5, 0.3, 0.2])
benchmark_weights = np.array([0.4, 0.4, 0.2])

portfolio_asset_returns = [
    np.array([0.0242, 0.0551, 0.0115]),
    np.array([0.0189, -0.0278, 0.0061]),
    np.array([-0.0312, 0.0143, 0.0208]),
    np.array([0.0074, 0.0219, -0.0155])]

benchmark_asset_returns = [
    np.array([0.0212, 0.0611, 0.0106]),
    np.array([0.0398, -0.0241, 0.0061]),
    np.array([-0.0287, 0.0102, 0.0175]),
    np.array([0.0051, 0.0263, -0.0121])]


# The point of Carino linking is that the linked effects still add up to the excess return of the
# whole horizon. Summing k_t * effect_t without dividing by the whole-horizon K breaks that.
def test_linked_effects_sum_to_the_excess_return():
    attributions = [
        PortfolioAttribution(portfolio_weights, benchmark_weights, portfolio_returns, benchmark_returns)
        for portfolio_returns, benchmark_returns in zip(portfolio_asset_returns, benchmark_asset_returns)]

    period_portfolio_returns = np.array([sum(portfolio_weights * returns) for returns in portfolio_asset_returns])
    period_benchmark_returns = np.array([sum(benchmark_weights * returns) for returns in benchmark_asset_returns])

    allocations = np.array([sum(attribution.get_allocations()) for attribution in attributions])
    selections = np.array([sum(attribution.get_selections()) for attribution in attributions])
    interactions = np.array([sum(attribution.get_interactions()) for attribution in attributions])

    linked = 0
    for effects in (allocations, selections, interactions):
        linked += AttributionLinker.link_attributions(
            period_benchmark_returns, period_portfolio_returns, effects)

    total_portfolio_return = np.prod(1 + period_portfolio_returns) - 1
    total_benchmark_return = np.prod(1 + period_benchmark_returns) - 1

    assert linked == pytest.approx(total_portfolio_return - total_benchmark_return)
