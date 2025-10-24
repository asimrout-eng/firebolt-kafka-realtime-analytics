from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import requests
import json
import os
from datetime import datetime

app = FastAPI(title="🔥 Firebolt + Kafka Live Pipeline")

FIREBOLT_CORE_URL = os.getenv("FIREBOLT_CORE_URL", "http://host.docker.internal:3473")
FIREBOLT_DB = os.getenv("FIREBOLT_DB", "demo_db")

def query_firebolt_safe(sql):
    """Query Firebolt safely"""
    try:
        response = requests.post(f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}", data=sql, timeout=10)
        if response.status_code == 200:
            lines = response.text.strip().split('\n')
            if len(lines) >= 3:
                return float(lines[2].strip())
            return 0.0
        return 0.0
    except:
        return 0.0

@app.get("/")
async def dashboard():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>🔥 Firebolt + Kafka Live Pipeline</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'SF Pro Display', -apple-system, sans-serif;
                background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 50%, #16213e 100%);
                color: white;
                overflow-x: hidden;
            }
            .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
            .header { text-align: center; margin: 30px 0; }
            .header h1 { font-size: 3em; margin-bottom: 10px; }
            .live-indicator {
                display: inline-block;
                width: 15px;
                height: 15px;
                background: #4ECDC4;
                border-radius: 50%;
                animation: pulse 1.5s infinite;
                margin-right: 10px;
                box-shadow: 0 0 20px #4ECDC4;
            }
            
            /* Data Flow Pipeline */
            .pipeline-container {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin: 40px 0;
                padding: 30px;
                background: rgba(255,255,255,0.03);
                border-radius: 20px;
                border: 1px solid rgba(255,255,255,0.1);
            }
            .pipeline-step { 
                text-align: center; 
                padding: 20px;
                background: rgba(255,255,255,0.1);
                border-radius: 15px;
                min-width: 140px;
                transition: all 0.3s ease;
                border: 2px solid transparent;
            }
            .pipeline-step:hover { 
                transform: translateY(-5px);
                border-color: #4ECDC4;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            .pipeline-arrow { 
                font-size: 2.5em; 
                color: #4ECDC4;
                animation: flow 2s ease-in-out infinite;
            }
            .step-counter {
                font-size: 2em;
                font-weight: bold;
                color: #4ECDC4;
                margin: 10px 0;
            }
            
            /* Metrics Grid */
            .metrics-section { margin: 50px 0; }
            .metrics-grid { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); 
                gap: 25px;
            }
            .metric-card { 
                background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
                backdrop-filter: blur(15px);
                padding: 30px; 
                border-radius: 20px; 
                text-align: center;
                border: 1px solid rgba(255,255,255,0.15);
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
            }
            .metric-card:hover { 
                transform: translateY(-10px);
                box-shadow: 0 20px 40px rgba(0,0,0,0.2);
            }
            .metric-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
                animation: shine 3s infinite;
            }
            .metric-value { 
                font-size: 3.5em; 
                font-weight: 800; 
                margin-bottom: 10px;
                background: linear-gradient(45deg, #4ECDC4, #44A08D, #96CEB4);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: counting 2s ease-out;
            }
            .metric-label { font-size: 1.3em; opacity: 0.9; font-weight: 500; }
            .metric-change {
                font-size: 0.9em;
                color: #4ECDC4;
                margin-top: 5px;
            }
            
            /* Progress Bars */
            .progress-section {
                background: rgba(0,0,0,0.2);
                padding: 25px;
                border-radius: 15px;
                margin: 30px 0;
            }
            .progress-item {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin: 15px 0;
            }
            .progress-bar {
                flex: 1;
                height: 8px;
                background: rgba(255,255,255,0.2);
                border-radius: 4px;
                margin: 0 15px;
                overflow: hidden;
            }
            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #4ECDC4, #44A08D);
                width: 0%;
                animation: fillProgress 2s ease-out forwards;
            }
            
            @keyframes pulse {
                0%, 100% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.1); opacity: 0.8; }
            }
            @keyframes flow {
                0%, 100% { transform: translateX(0px); }
                50% { transform: translateX(10px); }
            }
            @keyframes shine {
                0% { left: -100%; }
                100% { left: 100%; }
            }
            @keyframes counting {
                from { transform: scale(0.5); opacity: 0; }
                to { transform: scale(1); opacity: 1; }
            }
            @keyframes fillProgress {
                from { width: 0%; }
                to { width: var(--progress-width, 75%); }
            }
            
            .link-btn {
                display: inline-block;
                padding: 18px 35px;
                background: linear-gradient(135deg, #4ECDC4 0%, #44A08D 100%);
                color: white;
                text-decoration: none;
                border-radius: 12px;
                margin: 15px;
                font-weight: 600;
                font-size: 1.1em;
                transition: all 0.3s ease;
                box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            }
            .link-btn:hover { 
                transform: translateY(-5px);
                box-shadow: 0 15px 35px rgba(0,0,0,0.3);
                background: linear-gradient(135deg, #5BDBCF 0%, #55B599 100%);
            }
        </style>
        <script>
            let animationId;
            
            async function updateDashboard() {
                try {
                    const response = await fetch('/metrics');
                    const data = await response.json();
                    
                    // Update pipeline counters
                    document.getElementById('kafkaCounter').textContent = 'Streaming';
                    document.getElementById('producerCounter').textContent = '~5/sec';
                    document.getElementById('fireboltCounter').textContent = data.total_events.toLocaleString();
                    
                    // Update main metrics with animation
                    updateMetricWithAnimation('events', data.total_events);
                    updateMetricWithAnimation('revenue', data.total_revenue, true);
                    updateMetricWithAnimation('users', data.active_users);
                    updateMetricWithAnimation('purchases', data.total_purchases);
                    updateMetricWithAnimation('conversion', data.conversion_rate, false, '%');
                    
                    // Update timestamp
                    document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString();
                    
                    // Update progress bars
                    updateProgressBar('eventsProgress', Math.min(data.total_events / 2000 * 100, 100));
                    updateProgressBar('revenueProgress', Math.min(data.total_revenue / 5000 * 100, 100));
                    
                } catch (error) {
                    console.error('Update failed:', error);
                }
            }
            
            function updateMetricWithAnimation(elementId, value, isCurrency = false, suffix = '') {
                const element = document.getElementById(elementId);
                let displayValue;
                
                if (isCurrency) {
                    displayValue = '$' + value.toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    });
                } else {
                    displayValue = value.toLocaleString() + suffix;
                }
                
                element.textContent = displayValue;
                element.style.animation = 'counting 0.5s ease-out';
            }
            
            function updateProgressBar(elementId, percentage) {
                const element = document.getElementById(elementId);
                element.style.setProperty('--progress-width', percentage + '%');
                element.style.width = percentage + '%';
            }
            
            // Update every 2 seconds for dynamic feel
            setInterval(updateDashboard, 2000);
            setTimeout(updateDashboard, 500);
        </script>
    </head>
    <body>
        <div class="container">
            <!-- Header -->
            <div class="header">
                <h1>🔥 Real-Time Data Pipeline</h1>
                <p><span class="live-indicator"></span><strong>LIVE STREAMING</strong> • Updated: <span id="lastUpdate">--</span></p>
            </div>
            
            <!-- Data Flow Pipeline Visualization -->
            <div class="pipeline-container">
                <div class="pipeline-step">
                    <h3>📊 Producer</h3>
                    <div class="step-counter" id="producerCounter">~5/sec</div>
                    <small>Events Generated</small>
                </div>
                <div class="pipeline-arrow">➤</div>
                <div class="pipeline-step">
                    <h3>📨 Kafka</h3>
                    <div class="step-counter" id="kafkaCounter">Streaming</div>
                    <small>Message Queue</small>
                </div>
                <div class="pipeline-arrow">➤</div>
                <div class="pipeline-step">
                    <h3>⚙️ Consumer</h3>
                    <div class="step-counter">Batch 10</div>
                    <small>Processing</small>
                </div>
                <div class="pipeline-arrow">➤</div>
                <div class="pipeline-step">
                    <h3>💾 Firebolt</h3>
                    <div class="step-counter" id="fireboltCounter">--</div>
                    <small>Rows Stored</small>
                </div>
                <div class="pipeline-arrow">➤</div>
                <div class="pipeline-step">
                    <h3>📈 Dashboard</h3>
                    <div class="step-counter">Live</div>
                    <small>Real-time UI</small>
                </div>
            </div>
            
            <!-- Progress Indicators -->
            <div class="progress-section">
                <h3>🚀 Pipeline Throughput</h3>
                <div class="progress-item">
                    <span>📊 Events Processed</span>
                    <div class="progress-bar">
                        <div class="progress-fill" id="eventsProgress"></div>
                    </div>
                    <span id="eventsProgressLabel">--</span>
                </div>
                <div class="progress-item">
                    <span>💰 Revenue Generated</span>
                    <div class="progress-bar">
                        <div class="progress-fill" id="revenueProgress"></div>
                    </div>
                    <span id="revenueProgressLabel">--</span>
                </div>
            </div>
            
            <!-- Business Metrics -->
            <div class="metrics-section">
                <h2 style="text-align: center; margin-bottom: 30px;">📊 Live Business Metrics</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-value" id="events">--</div>
                        <div class="metric-label">📊 Total Events</div>
                        <div class="metric-change">↗ Growing every second</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value" id="revenue">--</div>
                        <div class="metric-label">💰 Revenue Generated</div>
                        <div class="metric-change">💸 Live purchases</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value" id="users">--</div>
                        <div class="metric-label">👥 Active Users</div>
                        <div class="metric-change">🌍 Global audience</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value" id="purchases">--</div>
                        <div class="metric-label">🛒 Total Purchases</div>
                        <div class="metric-change">📈 Conversion tracking</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value" id="conversion">--%</div>
                        <div class="metric-label">📊 Conversion Rate</div>
                        <div class="metric-change">⚡ Real-time calculation</div>
                    </div>
                </div>
            </div>
            
            <!-- Enhanced Dashboard Links -->
            <div style="text-align: center; margin: 50px 0;">
                <h2>🎨 Advanced Analytics Dashboards</h2>
                <p style="margin: 20px 0; opacity: 0.8;">Dive deeper into your real-time data with interactive visualizations</p>
                <a href="http://localhost:8501" target="_blank" class="link-btn">
                    🎨 Interactive Streamlit Dashboard
                </a>
                <a href="/metrics" target="_blank" class="link-btn">
                    📊 Live Metrics API
                </a>
            </div>
        </div>
    </body>
    </html>
    """)

@app.get("/metrics")
async def get_metrics():
    """Enhanced metrics with more detail"""
    try:
        total_events = query_firebolt_safe("SELECT COUNT(*) FROM demo_events")
        total_revenue = query_firebolt_safe("SELECT COALESCE(SUM(revenue), 0) FROM demo_events")
        active_users = query_firebolt_safe("SELECT COUNT(DISTINCT user_id) FROM demo_events")
        purchases = query_firebolt_safe("SELECT COUNT(*) FROM demo_events WHERE event_type = 'purchase'")
        page_views = query_firebolt_safe("SELECT COUNT(*) FROM demo_events WHERE event_type = 'page_view'")
        
        return {
            "total_events": int(total_events),
            "total_revenue": round(float(total_revenue), 2),
            "active_users": int(active_users),
            "total_purchases": int(purchases),
            "page_views": int(page_views),
            "conversion_rate": round(purchases / active_users * 100, 2) if active_users > 0 else 0,
            "avg_revenue_per_user": round(total_revenue / active_users, 2) if active_users > 0 else 0,
            "status": "🟢 LIVE STREAMING",
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "pipeline_rate": "5 events/second",
            "data_freshness": "< 2 seconds"
        }
    except Exception as e:
        return {"error": str(e), "status": "❌ ERROR"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
