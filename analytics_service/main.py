import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from generator import init_db, get_db_connection, background_simulation_loop

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    init_db()
    bg_task = asyncio.create_task(background_simulation_loop())
    yield
    # Shutdown logic
    bg_task.cancel()

app = FastAPI(
    title="Quick Commerce Growth OS - Analytics API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "online", "service": "QC Growth OS Analytics Engine"}

@app.get("/api/v1/metrics/daypart")
def get_daypart_metrics():
    """
    Returns aggregated ad spend, revenue, and calculated ROAS by hour.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT 
            substr(timestamp, 12, 2) || ':00' as hour,
            SUM(ad_spend) as total_ad_spend,
            SUM(revenue) as total_revenue
        FROM hourly_metrics
        GROUP BY hour
        ORDER BY hour ASC
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for r in rows:
        spend = round(r["total_ad_spend"] or 0.0, 2)
        rev = round(r["total_revenue"] or 0.0, 2)
        roas = round(rev / spend, 2) if spend > 0 else 0.0
        results.append({
            "hour": r["hour"],
            "ad_spend": spend,
            "revenue": rev,
            "roas": roas
        })
        
    return results

@app.get("/api/v1/alerts/bleeding")
def get_bleeding_alerts():
    """
    Returns active SKUs where Stock On Hand (SOH) == 0 AND ad_spend > 0.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT sku, name, city, ad_spend, soh, status
        FROM active_campaigns
        WHERE soh = 0 AND ad_spend > 0 AND status != 'paused'
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    
    bleeding_skus = []
    for r in rows:
        bleeding_skus.append({
            "sku": r["sku"],
            "campaign_name": r["name"],
            "city": r["city"],
            "ad_spend": r["ad_spend"],
            "soh": r["soh"],
            "status": "bleeding",
            "alert": "Ad budget bleeding detected: SOH is 0 while ad spend is active!"
        })
        
    return bleeding_skus

@app.post("/api/v1/campaigns/{sku}/pause")
def pause_campaign(sku: str):
    """
    Sets ad_spend = 0 and status = 'paused' for the given SKU.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT sku FROM active_campaigns WHERE sku = ?", (sku,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Campaign with SKU {sku} not found")
        
    cursor.execute("""
        UPDATE active_campaigns
        SET ad_spend = 0.0, status = 'paused'
        WHERE sku = ?
    """, (sku,))
    
    # Also update recent metrics entry to zero spend
    cursor.execute("""
        UPDATE hourly_metrics
        SET ad_spend = 0.0
        WHERE sku = ? AND timestamp = (SELECT MAX(timestamp) FROM hourly_metrics WHERE sku = ?)
    """, (sku, sku))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": f"Campaign for SKU '{sku}' successfully paused. Ad spend set to 0.",
        "sku": sku
    }
