import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import time
import json
import os

# Page configuration
st.set_page_config(
    page_title="🔥 E-Commerce Real-Time Analytics",
    page_icon="🚀",
    layout="wide"
)

# Configuration
FIREBOLT_CORE_URL = os.getenv("FIREBOLT_CORE_URL", "http://host.docker.internal:3473")
FIREBOLT_DB = os.getenv("FIREBOLT_DB", "demo_db")

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .revenue-card { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
    .conversion-card { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
    .users-card { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
    .kpi-number { font-size: 2.5rem; font-weight: bold; margin: 0; }
    .kpi-label { font-size: 1.1rem; margin-top: 0.5rem; }
</style>
""", unsafe_allow_html=True)

def query_firebolt_raw(sql_query):
    """Get raw response from Firebolt for debugging"""
    try:
        response = requests.post(
            f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}",
            data=sql_query,
            timeout=15
        )
        return response.text if response.status_code == 200 else f"Error: {response.status_code}"
    except Exception as e:
        return f"Exception: {str(e)}"

def query_firebolt_number(sql_query):
    """Execute SQL query and extract number"""
    try:
        response = requests.post(
            f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}",
            data=sql_query,
            timeout=15
        )
        if response.status_code == 200:
            lines = response.text.strip().split('\n')
            if len(lines) >= 3:
                value = lines[2].strip()
                return float(value) if value and value != '' else 0.0
            return 0.0
        return 0.0
    except Exception as e:
        return 0.0

def query_firebolt_simple_table(sql_query):
    """Get simple table data using basic parsing"""
    try:
        response = requests.post(
            f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}",
            data=sql_query,
            timeout=15
        )
        if response.status_code == 200:
            lines = response.text.strip().split('\n')
            if len(lines) > 2:
                # Parse the tabular data
                headers = lines[0].split('\t')
                data_lines = lines[2:]  # Skip header and type line
                
                rows = []
                for line in data_lines:
                    if line.strip():
                        values = line.split('\t')
                        if len(values) == len(headers):
                            row = {}
                            for i, header in enumerate(headers):
                                try:
                                    # Try to convert numbers
                                    val = values[i].strip()
                                    if val.replace('.', '').replace('-', '').isdigit():
                                        row[header] = float(val)
                                    else:
                                        row[header] = val
                                except:
                                    row[header] = values[i].strip()
                            rows.append(row)
                
                return pd.DataFrame(rows) if rows else pd.DataFrame()
            return pd.DataFrame()
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Table query failed: {str(e)}")
        return pd.DataFrame()

# Header
st.title("🔥 E-Commerce Real-Time Analytics")
st.markdown("**Live Business Intelligence Dashboard** • Powered by Firebolt + Kafka")

# Debug section (temporary)
with st.expander("🔧 Debug Info (Click to expand)"):
    debug_query = "SELECT COUNT(*), SUM(revenue), COUNT(DISTINCT country) FROM demo_events"
    debug_result = query_firebolt_raw(debug_query)
    st.text("Raw Firebolt Response:")
    st.text(debug_result)

# Sidebar controls
st.sidebar.header("🎛️ Dashboard Controls")
auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh", value=True)
refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 3, 15, 5)

# Query metrics
total_events = query_firebolt_number("SELECT COUNT(*) FROM demo_events")
total_revenue = query_firebolt_number("SELECT COALESCE(SUM(revenue), 0) FROM demo_events")
active_users = query_firebolt_number("SELECT COUNT(DISTINCT user_id) FROM demo_events")
purchases = query_firebolt_number("SELECT COUNT(*) FROM demo_events WHERE event_type = 'purchase'")

conversion_rate = (purchases / active_users * 100) if active_users > 0 else 0

# Top KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card revenue-card">
        <div class="kpi-number">${total_revenue:,.2f}</div>
        <div class="kpi-label">💰 Total Revenue</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card users-card">
        <div class="kpi-number">{active_users:,.0f}</div>
        <div class="kpi-label">👥 Active Users</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card conversion-card">
        <div class="kpi-number">{conversion_rate:.1f}%</div>
        <div class="kpi-label">📈 Conversion Rate</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="kpi-number">{total_events:,.0f}</div>
        <div class="kpi-label">📊 Total Events</div>
    </div>
    """, unsafe_allow_html=True)

# Show big success message with real numbers
st.success(f"🔥 **LIVE PIPELINE ACTIVE!** • {total_events:,.0f} events • {purchases:,.0f} purchases • ${total_revenue:,.2f} revenue • {active_users:,.0f} users")

# Analytics Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Revenue Analytics", "🌍 Geographic Insights", "🛒 Product Performance", "📱 User Behavior"])

with tab1:
    st.subheader("💰 Revenue & Sales Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**💰 Revenue by Country**")
        df_revenue = query_firebolt_simple_table("""
        SELECT country, SUM(revenue) as total_revenue, COUNT(*) as purchases
        FROM demo_events 
        WHERE event_type = 'purchase' AND revenue > 0 AND country IS NOT NULL
        GROUP BY country 
        ORDER BY total_revenue DESC 
        LIMIT 10
        """)
        
        if not df_revenue.empty:
            st.success(f"✅ Found revenue data from {len(df_revenue)} countries!")
            fig_revenue = px.bar(
                df_revenue, 
                x='country', 
                y='total_revenue',
                title=f"💰 Revenue by Country (${df_revenue['total_revenue'].sum():,.2f} total)",
                color='total_revenue',
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_revenue, use_container_width=True)
            st.dataframe(df_revenue, use_container_width=True)
        else:
            st.warning("No purchase data yet - purchases are 8% of events")
            
            # Show sample data to demonstrate the capability
            sample_revenue = pd.DataFrame({
                'country': ['USA', 'UK', 'Germany', 'Canada'],
                'total_revenue': [2500, 1800, 1200, 900],
                'purchases': [15, 12, 8, 6]
            })
            fig = px.bar(sample_revenue, x='country', y='total_revenue', title="💰 Sample Revenue (Demo)")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**🔄 Event Distribution**")
        df_events = query_firebolt_simple_table("""
        SELECT event_type, COUNT(*) as count
        FROM demo_events 
        GROUP BY event_type 
        ORDER BY count DESC
        """)
        
        if not df_events.empty:
            st.success(f"✅ Found {len(df_events)} event types!")
            fig_events = px.pie(
                df_events, 
                values='count', 
                names='event_type',
                title=f"🔄 Live Event Distribution ({df_events['count'].sum():,.0f} events)"
            )
            st.plotly_chart(fig_events, use_container_width=True)
            st.dataframe(df_events, use_container_width=True)
        else:
            st.info("Event distribution will appear here")

with tab2:
    st.subheader("🌍 Geographic & Traffic Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🌍 Traffic by Country**")
        df_geo = query_firebolt_simple_table("""
        SELECT country, COUNT(*) as events, COUNT(DISTINCT user_id) as users
        FROM demo_events 
        WHERE country IS NOT NULL AND country != ''
        GROUP BY country 
        ORDER BY events DESC 
        LIMIT 10
        """)
        
        if not df_geo.empty:
            st.success(f"✅ Traffic from {len(df_geo)} countries!")
            fig_geo = px.pie(
                df_geo, 
                values='events', 
                names='country',
                title=f"🌍 Global Traffic ({df_geo['events'].sum():,.0f} events)"
            )
            st.plotly_chart(fig_geo, use_container_width=True)
            st.dataframe(df_geo.head(8), use_container_width=True)
        else:
            st.info("Geographic data loading...")
    
    with col2:
        st.write("**📱 Device Usage**")
        df_device = query_firebolt_simple_table("""
        SELECT device_type, COUNT(*) as sessions
        FROM demo_events 
        WHERE device_type IS NOT NULL AND device_type != ''
        GROUP BY device_type 
        ORDER BY sessions DESC
        """)
        
        if not df_device.empty:
            st.success(f"✅ {len(df_device)} device types detected!")
            fig_device = px.bar(
                df_device, 
                x='device_type', 
                y='sessions',
                title=f"📱 Device Distribution ({df_device['sessions'].sum():,.0f} sessions)",
                color='sessions'
            )
            st.plotly_chart(fig_device, use_container_width=True)
            st.dataframe(df_device, use_container_width=True)
        else:
            st.info("Device data loading...")

with tab3:
    st.subheader("🛒 Product & Category Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🛒 Top Products**")
        df_products = query_firebolt_simple_table("""
        SELECT 
            product_name,
            category,
            COUNT(*) as views,
            SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as sales
        FROM demo_events 
        WHERE product_name IS NOT NULL AND product_name != ''
        GROUP BY product_name, category
        ORDER BY views DESC
        LIMIT 10
        """)
        
        if not df_products.empty:
            st.success(f"✅ {len(df_products)} products tracked!")
            fig_products = px.bar(
                df_products, 
                x='product_name', 
                y='views',
                color='category',
                title=f"🛒 Product Popularity ({df_products['views'].sum():,.0f} views)"
            )
            fig_products.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_products, use_container_width=True)
            st.dataframe(df_products, use_container_width=True)
        else:
            st.info("Product data loading...")
    
    with col2:
        st.write("**📊 Categories**")
        df_category = query_firebolt_simple_table("""
        SELECT category, COUNT(*) as views, SUM(revenue) as revenue
        FROM demo_events 
        WHERE category IS NOT NULL AND category != ''
        GROUP BY category
        ORDER BY views DESC
        """)
        
        if not df_category.empty:
            st.success(f"✅ {len(df_category)} categories found!")
            fig_category = px.pie(
                df_category, 
                values='views', 
                names='category',
                title=f"📊 Category Distribution ({df_category['views'].sum():,.0f} views)"
            )
            st.plotly_chart(fig_category, use_container_width=True)
            st.dataframe(df_category, use_container_width=True)
        else:
            st.info("Category data loading...")

with tab4:
    st.subheader("👥 User Behavior & Traffic Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🌐 Browser Usage**")
        df_browser = query_firebolt_simple_table("""
        SELECT browser, COUNT(*) as usage
        FROM demo_events 
        WHERE browser IS NOT NULL AND browser != ''
        GROUP BY browser 
        ORDER BY usage DESC
        """)
        
        if not df_browser.empty:
            st.success(f"✅ {len(df_browser)} browsers detected!")
            fig_browser = px.bar(
                df_browser, 
                x='browser', 
                y='usage',
                title=f"🌐 Browser Distribution ({df_browser['usage'].sum():,.0f} sessions)",
                color='usage'
            )
            st.plotly_chart(fig_browser, use_container_width=True)
            st.dataframe(df_browser, use_container_width=True)
        else:
            st.info("Browser data loading...")
    
    with col2:
        st.write("**🔗 Traffic Sources**")
        df_referrer = query_firebolt_simple_table("""
        SELECT referrer, COUNT(*) as visits
        FROM demo_events 
        WHERE referrer IS NOT NULL AND referrer != ''
        GROUP BY referrer 
        ORDER BY visits DESC
        """)
        
        if not df_referrer.empty:
            st.success(f"✅ {len(df_referrer)} traffic sources!")
            fig_referrer = px.pie(
                df_referrer, 
                values='visits', 
                names='referrer',
                title=f"🔗 Traffic Sources ({df_referrer['visits'].sum():,.0f} visits)"
            )
            st.plotly_chart(fig_referrer, use_container_width=True)
            st.dataframe(df_referrer.head(6), use_container_width=True)
        else:
            st.info("Traffic source data loading...")

# Recent Activity Feed
st.subheader("🕐 Latest Activity (Live Stream)")
df_recent = query_firebolt_simple_table("""
SELECT 
    event_type,
    country,
    product_name,
    revenue,
    browser,
    device_type
FROM demo_events 
ORDER BY event_id DESC 
LIMIT 15
""")

if not df_recent.empty:
    st.success(f"✅ Showing {len(df_recent)} most recent events")
    st.dataframe(df_recent, use_container_width=True)
    st.caption("🔄 Live data - refreshes every 5 seconds")
else:
    st.info("Recent activity will show here")

# Sidebar with live stats
st.sidebar.markdown("---")
st.sidebar.subheader("📊 Live Statistics")
st.sidebar.metric("📊 Total Events", f"{total_events:,.0f}")
st.sidebar.metric("💰 Revenue", f"${total_revenue:,.2f}")
st.sidebar.metric("👥 Users", f"{active_users:,.0f}")
st.sidebar.metric("🛒 Purchases", f"{purchases:,.0f}")

# Debug mode
debug_mode = st.sidebar.checkbox("🔧 Show Debug Info")
if debug_mode:
    st.sidebar.subheader("🛠️ Debug")
    st.sidebar.text(f"Events: {total_events}")
    st.sidebar.text(f"Revenue: {total_revenue}")
    st.sidebar.text(f"Users: {active_users}")

# Auto refresh
if auto_refresh:
    time.sleep(refresh_interval)
    st.rerun()

# Footer
st.markdown("---")
st.markdown("🚀 **Live Updates Every 5 Seconds** • Watch your data grow in real-time!")
