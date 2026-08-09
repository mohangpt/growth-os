import os
import sqlite3
import asyncio
import math
import random
from datetime import datetime, timedelta

DB_DIR = os.path.join(os.path.dirname(__file__), "data")
DB_PATH = os.path.join(DB_DIR, "mock_metrics.db")

def get_db_connection():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table 1: hourly_metrics
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hourly_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            sku TEXT NOT NULL,
            city TEXT NOT NULL,
            ad_spend REAL NOT NULL,
            revenue REAL NOT NULL,
            soh INTEGER NOT NULL
        )
    """)
    
    # Table 2: active_campaigns
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS active_campaigns (
            sku TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            status TEXT NOT NULL,
            target_roas REAL NOT NULL,
            ad_spend REAL NOT NULL,
            soh INTEGER NOT NULL,
            bleed_hours INTEGER DEFAULT 0
        )
    """)
    
    # Seed initial campaigns if empty
    cursor.execute("SELECT COUNT(*) FROM active_campaigns")
    if cursor.fetchone()[0] == 0:
        seed_campaigns = [
            ("SKU-MILK-1L", "Milk 1L Boost", "Mumbai", "running", 3.5, 25.0, 5, 0),
            ("SKU-BREAD-500G", "Whole Wheat Bread Promo", "Delhi", "running", 4.0, 15.0, 30, 0),
            ("SKU-EGGS-12P", "Farm Eggs Pack Campaign", "Bengaluru", "running", 3.0, 20.0, 50, 0),
            ("SKU-CHIPS-100G", "Spicy Chips Flash Sale", "Mumbai", "running", 2.5, 30.0, 0, 1),
        ]
        cursor.executemany("""
            INSERT INTO active_campaigns (sku, name, city, status, target_roas, ad_spend, soh, bleed_hours)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_campaigns)
        
        # Seed initial metrics so endpoints return data immediately
        now = datetime.now()
        for hour_offset in range(12, 0, -1):
            ts = (now - timedelta(hours=hour_offset)).strftime("%Y-%m-%d %H:00:00")
            cursor.execute("""
                INSERT INTO hourly_metrics (timestamp, sku, city, ad_spend, revenue, soh)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (ts, "SKU-MILK-1L", "Mumbai", 20.0, 80.0, max(0, 10 - hour_offset)))
            cursor.execute("""
                INSERT INTO hourly_metrics (timestamp, sku, city, ad_spend, revenue, soh)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (ts, "SKU-BREAD-500G", "Delhi", 15.0, 60.0, 30))
            cursor.execute("""
                INSERT INTO hourly_metrics (timestamp, sku, city, ad_spend, revenue, soh)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (ts, "SKU-CHIPS-100G", "Mumbai", 25.0, 0.0, 0))

    conn.commit()
    conn.close()

async def background_simulation_loop():
    """
    Background worker running every 10 seconds (representing 1 simulated hour).
    Generates synthetic hourly data, models peak hour demand (8 AM & 8 PM),
    and enforces the Ad Bleed Rule when SOH is 0.
    """
    simulated_hour = 8
    
    while True:
        try:
            await asyncio.sleep(10)
            
            simulated_hour = (simulated_hour + 1) % 24
            timestamp_str = datetime.now().strftime("%Y-%m-%d ") + f"{simulated_hour:02d}:00:00"
            
            # Peak hour curve calculation (Peaks at 8 AM [hour 8] and 8 PM [hour 20])
            peak_8am = math.exp(-((simulated_hour - 8) ** 2) / 8.0)
            peak_8pm = math.exp(-((simulated_hour - 20) ** 2) / 8.0)
            demand_multiplier = 1.0 + 3.0 * (peak_8am + peak_8pm)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT sku, name, city, status, target_roas, ad_spend, soh, bleed_hours FROM active_campaigns")
            campaigns = cursor.fetchall()
            
            for camp in campaigns:
                sku = camp["sku"]
                city = camp["city"]
                status = camp["status"]
                soh = camp["soh"]
                bleed_hours = camp["bleed_hours"]
                
                if status == "paused":
                    ad_spend = 0.0
                    revenue = 0.0
                elif soh == 0:
                    # Ad Bleed Rule: Keep generating ad_spend > 0 for 3 simulated hours when soh == 0
                    if bleed_hours < 3:
                        bleed_hours += 1
                        ad_spend = round(random.uniform(15.0, 35.0), 2)
                        revenue = 0.0  # No stock available to fulfill orders
                    else:
                        ad_spend = 0.0
                        revenue = 0.0
                else:
                    # SOH > 0
                    bleed_hours = 0
                    base_sales = random.randint(2, 6)
                    units_sold = min(soh, int(base_sales * demand_multiplier))
                    soh = max(0, soh - units_sold)
                    unit_price = random.uniform(10.0, 25.0)
                    revenue = round(units_sold * unit_price, 2)
                    ad_spend = round(random.uniform(10.0, 30.0), 2)
                
                # Update campaign table
                cursor.execute("""
                    UPDATE active_campaigns 
                    SET soh = ?, bleed_hours = ?, ad_spend = ?
                    WHERE sku = ?
                """, (soh, bleed_hours, ad_spend, sku))
                
                # Insert metric entry
                cursor.execute("""
                    INSERT INTO hourly_metrics (timestamp, sku, city, ad_spend, revenue, soh)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (timestamp_str, sku, city, ad_spend, revenue, soh))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error in background simulation loop: {e}")
