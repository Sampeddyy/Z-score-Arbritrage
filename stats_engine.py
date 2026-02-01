# stats_engine.py
# Handles the spread calculation, rolling mean, std dev, and Z-score computation.

import numpy as np
import pandas as pd
from collections import defaultdict, deque
from config import ROLLING_WINDOW_SIZE

class StatsEngine:
    """
    A class to maintain rolling windows of spread data for pairs of exchanges
    and compute Z-scores in real-time with improved performance.
    """
    def __init__(self):
        # For each (pair_of_exchanges, trading_pair), store a rolling list of spreads
        self.spread_data = defaultdict(lambda: deque(maxlen=ROLLING_WINDOW_SIZE))
        
        # Cache for computed statistics
        self.stats_cache = {}
        self.cache_valid_for = {}

    def calculate_spread(self, price_a, price_b):
        """
        Spread = price_a - price_b (positive means A > B, negative means B > A)
        Returns spread percentage as well.
        """
        if price_a is None or price_b is None or price_a == 0 or price_b == 0:
            return None, None
        
        raw_spread = price_a - price_b
        avg_price = (price_a + price_b) / 2
        spread_pct = (raw_spread / avg_price) * 100 if avg_price != 0 else 0
        
        return raw_spread, spread_pct

    def update_spread_and_get_zscore(self, ex_a, ex_b, pair, raw_spread):
        """
        Update rolling spread data for the given (ex_a, ex_b, pair),
        compute and return the Z-score for the new spread value.
        """
        if raw_spread is None:
            return None, None, None, None
        
        key = (ex_a, ex_b, pair)
        self.spread_data[key].append(raw_spread)

        # Compute Z-score if we have enough data
        window_data = list(self.spread_data[key])
        if len(window_data) < 5:  # Minimum 5 points to compute meaningful stats
            return None, None, None, None

        series = pd.Series(window_data)
        mean_ = series.mean()
        std_ = series.std()

        if std_ == 0 or np.isnan(std_) or std_ < 0.000001:
            z_score = 0
        else:
            current_spread = window_data[-1]
            z_score = (current_spread - mean_) / std_

        # Also compute current spread percentage for monitoring
        avg_price = 1  # Placeholder - actual avg price needed from price data
        spread_pct = (raw_spread / avg_price) * 100 if avg_price != 0 else 0
        
        return z_score, mean_, std_, spread_pct