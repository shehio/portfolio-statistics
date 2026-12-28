import numpy as np


class AttributionLinker:

    # Returns and attributions are decimals here (0.05 for 5%), unlike the percentages in AssetAttribution.
    @staticmethod  # A property could be allocation, selection, or interaction.
    def link_attributions(
            benchmark_returns: np.ndarray,
            portfolio_returns: np.ndarray,
            portfolio_attributions: np.ndarray):

        assert len(benchmark_returns) == len(portfolio_returns)
        assert len(benchmark_returns) == len(portfolio_attributions)

        linked_property = 0
        total_portfolio_return = 1
        total_benchmark_return = 1
        for benchmark_return, portfolio_return, portfolio_attribution \
                in zip(benchmark_returns, portfolio_returns, portfolio_attributions):
            kt = AttributionLinker.__calculate_kt(portfolio_return, benchmark_return)
            linked_property += (kt * portfolio_attribution)

            total_portfolio_return *= (1 + portfolio_return)
            total_benchmark_return *= (1 + benchmark_return)

        # Carino scaling needs the whole-horizon K as well as the per period k_t. Without dividing
        # by it the linked effects do not add up to the excess return over the horizon.
        big_k = AttributionLinker.__calculate_kt(total_portfolio_return - 1, total_benchmark_return - 1)

        return linked_property / big_k

    @staticmethod
    def __calculate_kt(benchmark_return, portfolio_return):
        num = np.log(1 + portfolio_return) - np.log(1 + benchmark_return)
        denum = portfolio_return - benchmark_return

        if denum == 0:
            kt = 1 / (1 + portfolio_return)
        else:
            kt = num / denum

        return kt