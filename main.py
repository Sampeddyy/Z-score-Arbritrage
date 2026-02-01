import time
import sys
from datetime import datetime
from data_feed import ExchangeDataFeed
from stats_engine import StatsEngine
from signal_manager import SignalManager
from alert_system import send_alerts
from storage import init_db, store_signal
from config import TARGET_PAIRS, ROLLING_WINDOW_SIZE

def print_header():
    """Print a nice header for the bot."""
    print("\n" + "="*70)
    print("          Z-SCORE ARBITRAGE SIGNAL BOT v2.0")
    print("="*70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Rolling window size: {ROLLING_WINDOW_SIZE} data points")
    print("="*70 + "\n")

def print_status(data_feed, stats_engine, signal_manager, iteration):
    """Print periodic status updates."""
    if iteration % 30 == 0:  # Every ~30 seconds (30 iterations * 1 second sleep)
        print(f"\n{'='*60}")
        print(f"STATUS UPDATE - Iteration: {iteration} | Time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*60}")
        
        # Get exchange status
        active_exchanges = [ex for ex, obj in data_feed.exchanges.items() if obj is not None]
        print(f"Active exchanges: {', '.join(active_exchanges)}")
        
        # Get signal stats
        stats = signal_manager.get_stats()
        print(f"Signals triggered: {stats['total_signals']}")
        
        if stats['last_signal']:
            last = stats['last_signal']
            print(f"Last signal: {last['pair']} | Z-score: {last['z_score']:.2f} | {last['direction']}")
        
        print(f"{'='*60}\n")

def main():
    print_header()
    
    print("Initializing components...")
    
    # Initialize optional DB if desired
    db_conn = init_db()

    # Initialize data feed
    data_feed = ExchangeDataFeed()
    data_feed.start()

    # Initialize stats engine & signal manager
    stats_engine = StatsEngine()
    signal_manager = SignalManager()

    print(f"\n🎯 Monitoring {len(TARGET_PAIRS)} pairs for arbitrage opportunities")
    print(f"📊 Collecting data for Z-score calculation (need {ROLLING_WINDOW_SIZE} points)")
    print("💡 Press Ctrl+C to stop the bot")
    print("-" * 60 + "\n")

    iteration = 0
    try:
        while True:
            iteration += 1
            
            # Build a list of valid exchanges
            ex_list = [
                ex_id for ex_id, ex_obj in data_feed.exchanges.items()
                if ex_obj is not None
            ]

            if len(ex_list) < 2:
                print("⚠️  Need at least 2 active exchanges to compare. Waiting...")
                time.sleep(5)
                continue

            # Compare each pair of distinct exchanges
            for i in range(len(ex_list)):
                for j in range(i + 1, len(ex_list)):
                    ex_a = ex_list[i]
                    ex_b = ex_list[j]

                    # For each configured trading pair
                    for trading_pair in TARGET_PAIRS:
                        price_a = data_feed.get_mid_price(ex_a, trading_pair)
                        price_b = data_feed.get_mid_price(ex_b, trading_pair)
                        
                        if price_a is None or price_b is None:
                            # Only print this occasionally to avoid spam
                            if iteration % 50 == 0:
                                print(f"[{iteration:4}] Waiting for {trading_pair} prices from {ex_a}/{ex_b}...")
                            continue

                        # Calculate spread
                        raw_spread, spread_pct = stats_engine.calculate_spread(price_a, price_b)
                        
                        if raw_spread is None:
                            continue
                            
                        # Update rolling & get z-score
                        z_score, mean, std, _ = stats_engine.update_spread_and_get_zscore(
                            ex_a, ex_b, trading_pair, raw_spread
                        )

                        # Print debug info occasionally
                        if iteration % 10 == 0:  # Every 10 iterations
                            z_display = f"{z_score:.2f}" if z_score is not None else "N/A"
                            mean_display = f"{mean:.2f}" if mean is not None else "N/A"
                            std_display = f"{std:.2f}" if std is not None else "N/A"
                            
                            print(f"[{iteration:4}] {ex_a[:6]:6} vs {ex_b[:6]:6} | "
                                  f"{trading_pair:10} | "
                                  f"Spread: ${raw_spread:7.2f} ({spread_pct:.3f}%) | "
                                  f"Z: {z_display:6} | Mean: {mean_display:8} | Std: {std_display:8}")

                        # Check if a signal is triggered
                        signal_data = signal_manager.check_signal(
                            ex_a=ex_a,
                            ex_b=ex_b,
                            pair=trading_pair,
                            z_score=z_score,
                            price_a=price_a,
                            price_b=price_b,
                            spread=raw_spread,
                            spread_pct=spread_pct
                        )

                        if signal_data is not None:
                            print("\n" + "🚨" * 30)
                            print("🚨🚨🚨 ARBITRAGE SIGNAL DETECTED! 🚨🚨🚨")
                            print("🚨" * 30)
                            print(f"💰 Pair: {signal_data['pair']}")
                            print(f"📊 Z-Score: {signal_data['z_score']:.2f}")
                            print(f"📈 Spread: ${signal_data['spread']:.2f} ({signal_data['spread_pct']:.3f}%)")
                            print(f"🎯 Direction: {signal_data['direction']}")
                            print(f"💱 {ex_a.upper()}: ${signal_data['price_a']:.2f}")
                            print(f"💱 {ex_b.upper()}: ${signal_data['price_b']:.2f}")
                            print(f"⏰ Time: {datetime.fromtimestamp(signal_data['timestamp']).strftime('%H:%M:%S')}")
                            print("🚨" * 30 + "\n")
                            
                            # Send alerts
                            send_alerts(signal_data)
                            
                            # Store signal in DB (optional)
                            store_signal(db_conn, signal_data)

            # Print status update periodically
            print_status(data_feed, stats_engine, signal_manager, iteration)
            
            # Sleep a bit to avoid busy-waiting
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n" + "="*60)
        print("Shutting down arbitrage bot...")
        print("="*60)

    finally:
        # Clean shutdown
        print("Stopping data feed...")
        data_feed.stop()
        
        # Print final statistics
        stats = signal_manager.get_stats()
        print(f"\n📊 FINAL STATISTICS:")
        print(f"   Total iterations: {iteration}")
        print(f"   Signals triggered: {stats['total_signals']}")
        
        if db_conn:
            print("Closing database connection...")
            db_conn.close()
            
        print("\n✅ Bot shutdown complete. Goodbye!")
        print("="*60)

if __name__ == "__main__":
    main()