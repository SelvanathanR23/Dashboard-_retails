import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIGURATION & STYLES
# ==============================================================================
st.set_page_config(
    page_title="Executive Performance & Operations Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Corporate Minimalist Styling
st.markdown("""
    <style>
    .reportview-container { background: #ffffff; }
    .main .block-container { padding-top: 2rem; }
    div[data-testid="stMetricValue"] { font-size: 2rem; font-weight: 700; color: #1a365d; }
    div[data-testid="stMetricLabel"] { font-size: 0.9rem; color: #4a5568; }
    h1, h2, h3 { color: #2d3748; font-weight: 700; }
    </style>
""", unsafe_allow_html=True)

# Enforce clean white seaborn styling matching business parameters
sns.set_theme(style="whitegrid")

# ==============================================================================
# 2. DATA LOADING & PREPARATION
# ==============================================================================
@st.cache_data
def load_data():
    df = pd.read_csv("final_imputed_retail_sales.csv")
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['product_category'] = df['product_category'].str.strip()
    df['customer_segment'] = df['customer_segment'].str.strip()
    df['year'] = df['order_date'].dt.year
    df['year_month'] = df['order_date'].dt.to_period('M')
    return df

try:
    df_raw = load_data()
except Exception as e:
    st.error(f"Error loading data file 'final_imputed_retail_sales.csv': {e}")
    st.stop()

# ==============================================================================
# 3. INTERACTIVE SIDEBAR CONTROLS
# ==============================================================================
st.sidebar.image("https://img.icons8.com/fluency/96/000000/analytics.png", width=70)
st.sidebar.title("Dashboard Controls")
st.sidebar.markdown("Filter enterprise metrics dynamically below:")

# Year Selector
available_years = sorted(df_raw['year'].unique())
selected_years = st.sidebar.multiselect("Select Fiscal Years", available_years, default=available_years)

# Customer Segment Selector
available_segments = sorted(df_raw['customer_segment'].unique())
selected_segments = st.sidebar.multiselect("Customer Segments", available_segments, default=available_segments)

# Filter Dataset based on sidebar inputs
df = df_raw[
    (df_raw['year'].isin(selected_years)) & 
    (df_raw['customer_segment'].isin(selected_segments))
]

# ==============================================================================
# 4. DASHBOARD HEADER & EXECUTIVE METRICS
# ==============================================================================
st.title("📊 Executive Performance & Operational Analytics")
st.markdown("##### Real-time insights, macro trajectories, and leakage audits for Senior Leadership.")
st.write("---")

# Row 1: Key Performance Indicators (KPIs)
col1, col2, col3, col4 = st.columns(4)

total_sales = df['sales'].sum()
total_profit = df['profit'].sum()
avg_discount = df['discount'].mean() * 100
total_orders = df['order_id'].nunique()

col1.metric(label="Cumulative Gross Sales", value=f"${total_sales:,.2f}")
col2.metric(label="Net Operational Profit", value=f"${total_profit:,.2f}")
col3.metric(label="Average Discount Granted", value=f"{avg_discount:.2f}%")
col4.metric(label="Unique Orders Handled", value=f"{total_orders:,}")

st.write("---")

# ==============================================================================
# 5. DATA VISUALIZATION TAB WORKFLOW
# ==============================================================================
tab1, tab2, tab3 = st.tabs(["📉 Trajectory Trends", "🏷️ Pricing & Discounts", "📋 Strategic Reports"])

with tab1:
    st.subheader("Delineated Monthly Sales Trajectory over Time")
    st.markdown("*Visualization Type: Ultra-Wide Line Chart (Seaborn)*")
    
    # Process time-series data
    monthly_cat_sales = df.groupby(['year_month', 'product_category'])['sales'].sum().reset_index()
    monthly_cat_sales['year_month'] = monthly_cat_sales['year_month'].dt.to_timestamp()
    
    # Generate Line Chart
    fig1, ax1 = plt.subplots(figsize=(15, 5))
    semantic_colors = {"Technology": "#2b6cb0", "Furniture": "#cc7000", "Office Supplies": "#4a5568"}
    
    sns.lineplot(
        data=monthly_cat_sales, x='year_month', y='sales', hue='product_category', 
        palette=semantic_colors, linewidth=2.5, marker='o', markersize=4, ax=ax1
    )
    ax1.set_xlabel("Timeline (Monthly Intervals)", labelpad=10)
    ax1.set_ylabel("Monthly Gross Sales ($)", labelpad=10)
    ax1.grid(True, linestyle="--", alpha=0.5, color="#cbd5e0")
    ax1.legend(title="Product Category", loc='upper left')
    
    st.pyplot(fig1)
    
    # Add textual context
    st.info("**Trend Observation:** Technology and Furniture continuously drive our high-volume seasonal spikes every Q4, while Office Supplies provides a lower, flatline transaction cushion.")

with tab2:
    st.subheader("Pricing and Promotion Strategy Assessment")
    st.markdown("*Visualization Type: Corporate Bar Chart (Seaborn)*")
    
    # Aggregate data for bar chart
    avg_disc_cat = df.groupby('product_category')['discount'].mean().reset_index()
    
    # Generate Bar Chart
    fig2, ax2 = plt.subplots(figsize=(8, 4.5))
    bar_colors = {"Technology": "#1a365d", "Furniture": "#b7791f", "Office Supplies": "#4a5568"}
    
    sns.barplot(
        data=avg_disc_cat, x="product_category", y="discount", hue="product_category",
        palette=bar_colors, width=0.4, ax=ax2, legend=False
    )
    
    # Text data tags on bars
    for p in ax2.patches:
        h = p.get_height()
        if h > 0:
            ax2.annotate(f'{h*100:.2f}%', (p.get_x() + p.get_width() / 2., h),
                        ha='center', va='center', xytext=(0, 8), textcoords='offset points',
                        fontweight='bold', color='#2d3748')
                        
    ax2.set_ylabel("Average Discount Rate (%)", labelpad=10)
    ax2.set_xlabel("Portfolio Segment", labelpad=10)
    ax2.set_ylim(0, max(avg_disc_cat['discount']) * 1.3)
    ax2.xaxis.grid(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.5, color="#cbd5e0")
    
    st.pyplot(fig2)
    st.warning("**Pricing Alignment Insight:** Promotional distribution remains structurally identical (averaging ~5.00%) across all products, failing to adjust for size, weight, or base margin constraints.")

# ==============================================================================
# 6. STRATEGIC NARRATIVE DISPLAY LAYER
# ==============================================================================
with tab3:
    st.subheader("1. Executive Health Summary")
    st.markdown("""
    * **Compounding Top-Line Vitality:** Annual sales revenue exhibits powerful, accelerating growth driven primarily by dominant market expansion in the Central region.
    * **Persistent Q1 Vulnerability:** Every single fiscal year experiences a severe, repeating operational slump in the first quarter (Q1), dropping into net losses or bare-minimum gains before recovering.
    * **Divergent Regional Trajectories:** The Central macro-region serves as the organization's primary growth engine, while the East and West territories show structural plateaus.
    """)
    
    st.subheader("2. Strategic Drivers & Friction Points")
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("### 🚀 The Engine Room")
        st.markdown("""
        * **The Corporate Segment Anchor:** Generates over \$3.26M in sales and \$505K in net profit with a steady \$968 average order size.
        * **High-Margin Technology Infrastructure:** Office Machines and Copiers act as profitability multipliers, netting single-line transaction returns above \$10K.
        """)
    with col_b:
        st.markdown("### ⚓ The Anchors (Friction)")
        st.markdown("""
        * **The Tables & Bookcases Furniture Trap:** Bulky profiles incur extreme freight charges, rendering high catalog margins completely net-negative during fulfillment.
        * **Commodity Mid-Tier Discount Slumps:** Broadly applying 5–10% markdowns to commodity sectors like Benders triggers immediate revenue leakage.
        """)

    st.subheader("3. Operational Supply Chain Leaks")
    st.error("**Leak 1: Priority Queue Inversion:** Critical and High-priority orders wait just as long as normal batches on average (1.4 - 1.5 days), with severe exceptions lagging up to 84 days.")
    st.error("**Leak 2: Box-Utilization Drift:** Low-value items packaged in premium Jumbo or Large Boxes incur massive shipping overhead (\$37 - \$51), turning high volume into net operational deficits.")