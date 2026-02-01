# app.py - WORKING VERSION - Streamlit Frontend for Arbitrage Bot
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import threading
import queue
import json
import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

# Page config
st.set_page_config(
    page_title="Z-Score Arbitrage Monitor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import bot modules
try:
    from config import TARGET_EXCHANGES, TARGET_PAIRS, Z_SCORE_THRESHOLD, MIN_SPREAD_PCT, ROLLING_WINDOW_SIZE
    from data_feed import ExchangeDataFeed
    from stats_engine import StatsEngine
    from signal_manager import SignalManager
    IMPORT_SUCCESS = True
except ImportError as e:
    st.error(f"Import Error: {e}")
    IMPORT_SUCCESS = False

# Initialize session state
if 'bot_running' not in st.session_state:
    st.session_state.bot_running = False
if 'signals' not in st.session_state:
    st.session_state.signals = []
if 'price_history' not in st.session_state:
    st.session_state.price_history = {}
if 'last_update' not in st.session_state:
    st.session_state.last_update = datetime.now()
if 'bot_components' not in st.session_state:
    st.session_state.bot_components = {}
if 'current_prices_display' not in st.session_state:
    st.session_state.current_prices_display = []

# Global variables for bot thread
bot_thread = None
stop_event = threading.Event()
data_queue = queue.Queue()

# SIMPLIFIED BOT THREAD
def run_bot_simple():
    """Simplified bot runner that works with Streamlit"""
    try:
        # Initialize bot components
        data_feed = ExchangeDataFeed()
        stats_engine = StatsEngine()
        signal_manager = SignalManager()
        
        # Store in session state via queue
        data_queue.put({
            'type': 'init',
            'components': {
                'data_feed': data_feed,
                'stats_engine': stats_engine,
                'signal_manager': signal_manager
            }
        })
        
        # Start data feed
        data_feed.start()
        
        iteration = 0
        while not stop_event.is_set() and st.session_state.bot_running:
            iteration += 1
            
            # Get active exchanges
            ex_list = [ex for ex, obj in data_feed.exchanges.items() if obj is not None]
            
            current_prices = {}
            current_signals = []
            
            if len(ex_list) >= 2:
                # Compare exchanges
                for i in range(len(ex_list)):
                    for j in range(i + 1, len(ex_list)):
                        ex_a = ex_list[i]
                        ex_b = ex_list[j]
                        
                        for pair in TARGET_PAIRS:
                            price_a = data_feed.get_mid_price(ex_a, pair)
                            price_b = data_feed.get_mid_price(ex_b, pair)
                            
                            if price_a is None or price_b is None:
                                continue
                            
                            # Store prices
                            current_prices[f"{ex_a}_{pair}"] = price_a
                            current_prices[f"{ex_b}_{pair}"] = price_b
                            
                            # Calculate spread
                            raw_spread, spread_pct = stats_engine.calculate_spread(price_a, price_b)
                            
                            if raw_spread is None:
                                continue
                            
                            # Get Z-score
                            z_score, mean, std, _ = stats_engine.update_spread_and_get_zscore(
                                ex_a, ex_b, pair, raw_spread
                            )
                            
                            # Check for signal
                            signal_data = signal_manager.check_signal(
                                ex_a=ex_a,
                                ex_b=ex_b,
                                pair=pair,
                                z_score=z_score,
                                price_a=price_a,
                                price_b=price_b,
                                spread=raw_spread,
                                spread_pct=spread_pct
                            )
                            
                            if signal_data:
                                signal_data['detection_time'] = datetime.now().isoformat()
                                current_signals.append(signal_data)
                            
                            # Send price update to queue
                            data_queue.put({
                                'type': 'price_update',
                                'timestamp': datetime.now().isoformat(),
                                'pair': pair,
                                'ex_a': ex_a,
                                'ex_b': ex_b,
                                'price_a': price_a,
                                'price_b': price_b,
                                'spread': raw_spread,
                                'spread_pct': spread_pct,
                                'z_score': z_score if z_score is not None else 0
                            })
            
            # Send batch updates
            if current_signals:
                data_queue.put({
                    'type': 'signals',
                    'signals': current_signals
                })
            
            if iteration % 10 == 0:  # Send status every 10 iterations
                data_queue.put({
                    'type': 'status',
                    'iteration': iteration,
                    'timestamp': datetime.now().isoformat()
                })
            
            time.sleep(2)  # 2-second intervals
            
    except Exception as e:
        data_queue.put({
            'type': 'error',
            'error': str(e)
        })
    finally:
        try:
            data_feed.stop()
        except:
            pass

# Process queue updates
def process_queue():
    """Process updates from bot thread"""
    try:
        while not data_queue.empty():
            data = data_queue.get_nowait()
            
            if data['type'] == 'init':
                st.session_state.bot_components = data['components']
                
            elif data['type'] == 'price_update':
                # Store price history
                key = f"{data['ex_a']}_{data['ex_b']}_{data['pair']}"
                if key not in st.session_state.price_history:
                    st.session_state.price_history[key] = []
                
                st.session_state.price_history[key].append({
                    'timestamp': data['timestamp'],
                    'price_a': data['price_a'],
                    'price_b': data['price_b'],
                    'spread': data['spread'],
                    'spread_pct': data['spread_pct'],
                    'z_score': data['z_score']
                })
                
                # Keep only last 100 points
                if len(st.session_state.price_history[key]) > 100:
                    st.session_state.price_history[key] = st.session_state.price_history[key][-100:]
                
            elif data['type'] == 'signals':
                for signal in data['signals']:
                    st.session_state.signals.append(signal)
                
            elif data['type'] == 'status':
                st.session_state.last_update = datetime.fromisoformat(data['timestamp'])
                
            elif data['type'] == 'error':
                st.error(f"Bot error: {data['error']}")
                
    except queue.Empty:
        pass
    except Exception as e:
        st.error(f"Queue processing error: {e}")

# Custom CSS
st.markdown("""
<style>
    .stButton > button {
        width: 100%;
        margin: 5px 0;
    }
    .signal-card {
        padding: 15px;
        margin: 10px 0;
        border-radius: 10px;
        border-left: 5px solid;
    }
    .signal-buy {
        border-left-color: #00C853;
        background-color: rgba(0, 200, 83, 0.1);
    }
    .signal-sell {
        border-left-color: #FF5252;
        background-color: rgba(255, 82, 82, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📈 Z-Score Arbitrage Monitor")
st.markdown("---")

# Process any updates from bot thread
process_queue()

# Sidebar
with st.sidebar:
    st.header("⚙️ Control Panel")
    
    # Bot control buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶️ Start Bot", type="primary", use_container_width=True, 
                    disabled=st.session_state.bot_running):
            st.session_state.bot_running = True
            stop_event.clear()
            # Start bot thread
            bot_thread = threading.Thread(target=run_bot_simple, daemon=True)
            bot_thread.start()
            st.rerun()
    
    with col2:
        if st.button("⏹️ Stop Bot", type="secondary", use_container_width=True,
                    disabled=not st.session_state.bot_running):
            st.session_state.bot_running = False
            stop_event.set()
            st.rerun()
    
    st.markdown("---")
    
    # Configuration info
    st.subheader("📊 Configuration")
    st.info(f"**Exchanges:** {', '.join(TARGET_EXCHANGES[:3])}")
    st.info(f"**Pairs:** {', '.join(TARGET_PAIRS)}")
    st.info(f"**Z-Score Threshold:** {Z_SCORE_THRESHOLD}")
    st.info(f"**Min Spread:** {MIN_SPREAD_PCT*100}%")
    
    st.markdown("---")
    
    # Stats
    st.subheader("📈 Statistics")
    st.metric("Total Signals", len(st.session_state.signals))
    st.metric("Bot Status", "🟢 Running" if st.session_state.bot_running else "🔴 Stopped")
    
    if st.session_state.signals:
        latest_signal = st.session_state.signals[-1]
        st.info(f"**Latest:** {latest_signal.get('pair')} - Z:{latest_signal.get('z_score', 0):.2f}")
    
    # Clear data button
    if st.button("🗑️ Clear Data", use_container_width=True):
        st.session_state.signals = []
        st.session_state.price_history = {}
        st.rerun()

# Main content
if not IMPORT_SUCCESS:
    st.error("Bot modules not found. Make sure all Python files are in the same directory.")
    st.stop()

# Show bot status
if not st.session_state.bot_running:
    st.warning("⚠️ Bot is not running. Click 'Start Bot' in the sidebar.")
    
    # Quick start guide
    with st.expander("🚀 Quick Start Guide", expanded=True):
        st.write("""
        1. Click **▶️ Start Bot** in the sidebar
        2. Bot will connect to exchanges: Binance, Kraken, Coinbase
        3. Monitor real-time prices and spreads
        4. Receive alerts when arbitrage signals are detected
        5. Click **⏹️ Stop Bot** to stop monitoring
        
        **Signal Conditions:**
        - |Z-Score| ≥ {} (statistical significance)
        - Spread ≥ {}% (minimum profit margin)
        """.format(Z_SCORE_THRESHOLD, MIN_SPREAD_PCT*100))
    
    # Show what will be monitored
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Exchanges", len(TARGET_EXCHANGES))
    with col2:
        st.metric("Trading Pairs", len(TARGET_PAIRS))
    with col3:
        st.metric("Window Size", ROLLING_WINDOW_SIZE)
    
else:
    # Bot is running - show dashboard
    st.success("✅ Bot is running and collecting data...")
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📊 Live Dashboard", "🚨 Signals", "📈 Analysis"])
    
    with tab1:
        st.subheader("📊 Live Dashboard")
        
        # Status indicators
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Signals Detected", len(st.session_state.signals))
        with col2:
            st.metric("Last Update", st.session_state.last_update.strftime("%H:%M:%S"))
        with col3:
            if st.session_state.price_history:
                active_pairs = len(set([k.split('_')[-1] for k in st.session_state.price_history.keys()]))
                st.metric("Active Pairs", active_pairs)
            else:
                st.metric("Active Pairs", 0)
        
        st.markdown("---")
        
        # Current prices (simplified view)
        st.subheader("💰 Current Prices")
        if st.session_state.price_history:
            # Get latest prices for each pair
            price_data = []
            for key in list(st.session_state.price_history.keys())[:6]:  # Show first 6
                if st.session_state.price_history[key]:
                    latest = st.session_state.price_history[key][-1]
                    ex_a, ex_b, pair = key.split('_')
                    price_data.append({
                        "Pair": pair,
                        f"{ex_a.upper()}": f"${latest['price_a']:.2f}",
                        f"{ex_b.upper()}": f"${latest['price_b']:.2f}",
                        "Spread": f"${latest['spread']:.2f}",
                        "Spread %": f"{latest['spread_pct']:.3f}%",
                        "Z-Score": f"{latest['z_score']:.2f}"
                    })
            
            if price_data:
                st.dataframe(pd.DataFrame(price_data), use_container_width=True)
            else:
                st.info("Collecting initial price data...")
        else:
            st.info("Waiting for price data from exchanges...")
    
    with tab2:
        st.subheader("🚨 Arbitrage Signals")
        
        if not st.session_state.signals:
            st.info("No signals detected yet. The bot is collecting data...")
        else:
            # Show latest signals first
            for signal in reversed(st.session_state.signals[-10:]):  # Show last 10
                # Determine card style
                if "BUY" in signal.get('direction', ''):
                    card_class = "signal-card signal-buy"
                else:
                    card_class = "signal-card signal-sell"
                
                st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)
                
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.markdown(f"### {signal.get('pair')}")
                    st.markdown(f"**Z-Score:** `{signal.get('z_score', 0):.2f}`")
                    
                with col2:
                    st.markdown(f"**Direction:** {signal.get('direction')}")
                    spread_pct = signal.get('spread_pct', 0)
                    color = "green" if spread_pct > 0 else "red"
                    st.markdown(f"**Spread:** :{color}[{spread_pct:.3f}%] (${signal.get('spread', 0):.2f})")
                    st.markdown(f"**Exchanges:** {signal.get('exchange_a').upper()} vs {signal.get('exchange_b').upper()}")
                    
                    # Show detection time
                    if 'detection_time' in signal:
                        try:
                            dt = datetime.fromisoformat(signal['detection_time'])
                            st.markdown(f"**Time:** {dt.strftime('%H:%M:%S')}")
                        except:
                            pass
                
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Download button
            if st.session_state.signals:
                df = pd.DataFrame(st.session_state.signals)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download All Signals",
                    data=csv,
                    file_name=f"signals_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with tab3:
        st.subheader("📈 Analysis Dashboard")
        
        if not st.session_state.price_history:
            st.info("Waiting for price data to generate charts...")
        else:
            # Pair selector for charts
            available_pairs = list(set([k.split('_')[-1] for k in st.session_state.price_history.keys()]))
            if available_pairs:
                selected_pair = st.selectbox("Select pair for analysis:", available_pairs)
                
                # Filter data for selected pair
                pair_data = []
                for key in st.session_state.price_history:
                    if key.endswith(f"_{selected_pair}"):
                        pair_data.extend(st.session_state.price_history[key])
                
                if pair_data:
                    df = pd.DataFrame(pair_data)
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    
                    # Create charts
                    chart_col1, chart_col2 = st.columns(2)
                    
                    with chart_col1:
                        # Price chart
                        st.markdown("#### Price Comparison")
                        fig = go.Figure()
                        
                        # Group by exchange combination
                        for key in st.session_state.price_history:
                            if key.endswith(f"_{selected_pair}"):
                                ex_a, ex_b = key.split('_')[0], key.split('_')[1]
                                ex_data = pd.DataFrame(st.session_state.price_history[key])
                                ex_data['timestamp'] = pd.to_datetime(ex_data['timestamp'])
                                
                                fig.add_trace(go.Scatter(
                                    x=ex_data['timestamp'],
                                    y=ex_data['price_a'],
                                    mode='lines',
                                    name=f"{ex_a.upper()} Price"
                                ))
                                fig.add_trace(go.Scatter(
                                    x=ex_data['timestamp'],
                                    y=ex_data['price_b'],
                                    mode='lines',
                                    name=f"{ex_b.upper()} Price"
                                ))
                        
                        fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0))
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with chart_col2:
                        # Z-Score chart
                        st.markdown("#### Z-Score Trend")
                        fig = go.Figure()
                        
                        for key in st.session_state.price_history:
                            if key.endswith(f"_{selected_pair}"):
                                ex_a, ex_b = key.split('_')[0], key.split('_')[1]
                                ex_data = pd.DataFrame(st.session_state.price_history[key])
                                ex_data['timestamp'] = pd.to_datetime(ex_data['timestamp'])
                                
                                fig.add_trace(go.Scatter(
                                    x=ex_data['timestamp'],
                                    y=ex_data['z_score'],
                                    mode='lines',
                                    name=f"{ex_a} vs {ex_b}"
                                ))
                        
                        # Add threshold lines
                        fig.add_hline(y=Z_SCORE_THRESHOLD, line_dash="dash", line_color="green")
                        fig.add_hline(y=-Z_SCORE_THRESHOLD, line_dash="dash", line_color="red")
                        fig.add_hline(y=0, line_dash="dot", line_color="gray")
                        
                        fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0))
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Recent data table
                    st.markdown("#### Recent Data")
                    recent_df = df.sort_values('timestamp', ascending=False).head(10)
                    st.dataframe(recent_df[['timestamp', 'price_a', 'price_b', 'spread', 'spread_pct', 'z_score']], 
                               use_container_width=True)
                else:
                    st.info(f"No data yet for {selected_pair}")
            else:
                st.info("No pair data available yet")

# Auto-refresh when bot is running
if st.session_state.bot_running:
    time.sleep(3)
    st.rerun()

# Footer
st.markdown("---")
st.caption("Z-Score Arbitrage Monitor • Real-time crypto arbitrage detection • Educational purposes only")