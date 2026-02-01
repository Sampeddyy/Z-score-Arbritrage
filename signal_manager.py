# signal_manager.py
# Applies the mean reversion logic and thresholds to generate signals.

import time
from config import (
    Z_SCORE_THRESHOLD,
    MIN_SPREAD_PCT,
    SIGNAL_COOLDOWN
)

class SignalManager:
    """
    Checks if conditions are met to trigger an arbitrage signal 
    (|Z-score| >= threshold and spread >= min percentage).
    Applies cooldown so the same pair/exchanges aren't spammed.
    """
    def __init__(self):
        # Record the last time we triggered a signal for a given key
        self.last_signal_time = {}
        
        # Statistics tracking
        self.signals_triggered = 0
        self.last_signal_info = None

    def check_signal(
        self, 
        ex_a, 
        ex_b, 
        pair, 
        z_score, 
        price_a, 
        price_b, 
        spread,
        spread_pct=None
    ):
        """
        Returns a dict with signal info if triggered, else None.
        """
        if z_score is None or price_a is None or price_b is None:
            return None

        # Calculate min spread in raw price terms
        avg_price = (price_a + price_b) / 2.0
        if avg_price == 0:
            return None

        # Calculate spread percentage if not provided
        if spread_pct is None:
            spread_pct = (spread / avg_price) * 100
        
        # Check if spread is large enough (in percentage terms)
        if abs(spread_pct) < MIN_SPREAD_PCT * 100:  # Convert to percentage
            return None  # spread not large enough

        # Check if z-score is significant enough
        if abs(z_score) < Z_SCORE_THRESHOLD:
            return None  # not statistically significant

        # Determine direction
        if z_score > 0:
            # Price_A is higher than Price_B by a lot
            direction = f"SELL {ex_a.upper()}, BUY {ex_b.upper()}"
            action = "sell_a_buy_b"
        else:
            # Price_B is higher than Price_A by a lot
            direction = f"BUY {ex_a.upper()}, SELL {ex_b.upper()}"
            action = "buy_a_sell_b"

        # Cooldown check
        key = (ex_a, ex_b, pair, action)
        current_time = time.time()
        
        if key in self.last_signal_time:
            time_since_last = current_time - self.last_signal_time[key]
            if time_since_last < SIGNAL_COOLDOWN:
                # Still in cooldown
                return None

        # Record the new trigger time
        self.last_signal_time[key] = current_time
        self.signals_triggered += 1

        # Build the signal data
        signal_data = {
            "timestamp": current_time,
            "pair": pair,
            "exchange_a": ex_a,
            "price_a": price_a,
            "exchange_b": ex_b,
            "price_b": price_b,
            "spread": spread,
            "spread_pct": spread_pct,
            "z_score": z_score,
            "direction": direction,
            "action": action,
            "signal_id": self.signals_triggered
        }
        
        self.last_signal_info = signal_data
        return signal_data
    
    def get_stats(self):
        """Get statistics about signals triggered."""
        return {
            "total_signals": self.signals_triggered,
            "last_signal": self.last_signal_info,
            "active_cooldowns": len([t for t in self.last_signal_time.values() 
                                    if time.time() - t < SIGNAL_COOLDOWN])
        }