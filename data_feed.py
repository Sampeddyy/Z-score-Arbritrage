import time
import ccxt
import threading
from collections import defaultdict, deque
from config import TARGET_EXCHANGES, TARGET_PAIRS

class ExchangeDataFeed:
    """
    A class that connects to multiple exchanges via ccxt (REST) to fetch mid-prices in real time,
    with improved error handling and rate limiting.
    """
    def __init__(self):
        self.exchanges = {}
        for ex_id in TARGET_EXCHANGES:
            try:
                exchange_class = getattr(ccxt, ex_id)
                # Initialize with proper rate limiting
                self.exchanges[ex_id] = exchange_class({
                    "enableRateLimit": True,
                    "timeout": 30000,
                    "options": {
                        'defaultType': 'spot',
                    }
                })
                print(f"✓ Successfully initialized {ex_id}")
            except Exception as e:
                print(f"✗ Error initializing exchange {ex_id}: {e}")
                self.exchanges[ex_id] = None

        # Price storage: { (exchange, pair): (bid, ask, timestamp) }
        self.prices = defaultdict(lambda: {"bid": None, "ask": None, "timestamp": None})
        
        # Lock for thread-safe price updates
        self.price_lock = threading.Lock()
        
        self.running = False
        self.fetch_interval = 2  # Fetch every 2 seconds to avoid rate limits

    def fetch_and_update_prices(self):
        """Fetch prices from all exchanges with improved error handling."""
        while self.running:
            for ex_id, exchange in self.exchanges.items():
                if exchange is None:
                    continue  # skip if exchange didn't init
                    
                for pair in TARGET_PAIRS:
                    try:
                        # Fetch ticker with error handling
                        ticker = exchange.fetch_ticker(pair)
                        best_bid = ticker['bid'] if ticker['bid'] else 0
                        best_ask = ticker['ask'] if ticker['ask'] else 0
                        
                        with self.price_lock:
                            self.prices[(ex_id, pair)] = {
                                "bid": best_bid,
                                "ask": best_ask,
                                "timestamp": time.time()
                            }
                        
                        mid_price = (best_bid + best_ask) / 2.0 if best_bid and best_ask else 0
                        
                        # Only print every 10 fetches to reduce console spam
                        if int(time.time()) % 20 == 0:  # Print every ~20 seconds
                            print(f"[{ex_id:12}] {pair:10} | Bid: {best_bid:10.4f} | Ask: {best_ask:10.4f} | Mid: {mid_price:10.4f}")
                            
                    except ccxt.NetworkError as e:
                        print(f"Network error from {ex_id} for {pair}: {str(e)[:80]}...")
                        continue
                    except ccxt.ExchangeError as e:
                        print(f"Exchange error from {ex_id} for {pair}: {str(e)[:80]}...")
                        continue
                    except Exception as e:
                        if "timeout" not in str(e).lower():
                            print(f"Error fetching from {ex_id} for {pair}: {e}")
                        continue
            
            time.sleep(self.fetch_interval)

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.fetch_and_update_prices, daemon=True)
        self.thread.start()
        print(f"\n📊 Started price feed for {len(self.exchanges)} exchanges")
        print(f"📈 Monitoring {len(TARGET_PAIRS)} trading pairs")
        print("-" * 60)

    def stop(self):
        self.running = False
        if hasattr(self, 'thread'):
            self.thread.join(timeout=5)

    def get_mid_price(self, ex_id, pair):
        """Get the mid price for a specific exchange and pair."""
        with self.price_lock:
            data = self.prices.get((ex_id, pair), None)
        
        if data is None:
            return None
        
        bid = data["bid"]
        ask = data["ask"]
        
        if bid is None or ask is None or bid == 0 or ask == 0:
            return None
            
        return (bid + ask) / 2.0
    
    def get_all_prices(self):
        """Get all current prices for debugging."""
        with self.price_lock:
            return dict(self.prices)