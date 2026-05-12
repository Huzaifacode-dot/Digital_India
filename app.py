import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Digital India: Growth of UPI Transactions",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS FOR MODERN UI
# ==========================================
st.markdown("""
<style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #FAFAFA;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #1A365D;
    }
    
    /* Style for metric cards */
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        color: #2B6CB0;
        font-weight: 700;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1.1rem;
        color: #4A5568;
        font-weight: 500;
    }
    
    /* Container/Card styles */
    .card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #EBF8FF;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# CACHED DATA LOADING & PREPROCESSING
# ==========================================
@st.cache_data
def load_raw_data(file_path):
    """Loads raw dataset"""
    try:
        return pd.read_excel(file_path)
    except Exception as e:
        return None

@st.cache_data
def preprocess_data(df_raw):
    """Preprocesses the raw dataset"""
    df = df_raw.copy()
    
    # Renaming columns for easier access
    df.columns = ['Month', 'Banks', 'Volume_Mn', 'Value_Cr']
    
    # Removing commas and converting to float
    df['Volume_Mn'] = df['Volume_Mn'].astype(str).str.replace(',', '').astype(float)
    df['Value_Cr'] = df['Value_Cr'].astype(str).str.replace(',', '').astype(float)
    
    return df

# ==========================================
# HELPER FUNCTIONS
# ==========================================
def get_csv_download_link(df, filename="processed_data.csv", text="Download Processed Data"):
    """Generates a link allowing the data in a given pandas dataframe to be downloaded"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()  # some strings <-> bytes conversions necessary here
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}" class="stButton>button">{text}</a>'
    return href

def get_plot_download_link(fig, filename="plot.png", text="Download Plot"):
    """Generates a link to download a matplotlib figure"""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches='tight')
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    href = f'<a href="data:image/png;base64,{b64}" download="{filename}">{text}</a>'
    return href

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
st.sidebar.title("📱 Navigation")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Go To:",
    ["🏠 Home", 
     "📄 Dataset Overview", 
     "⚙️ Data Preprocessing", 
     "📊 Exploratory Data Analysis", 
     "📈 Visualizations", 
     "💡 Insights & Conclusion"]
)

st.sidebar.markdown("---")
st.sidebar.info("Developed for Engineering Mini Project Showcase.")

# ==========================================
# FILE UPLOADER OR DEFAULT DATASET
# ==========================================
st.sidebar.subheader("📂 Upload Dataset")
uploaded_file = st.sidebar.file_uploader("Upload 'upi_transactions.xlsx'", type=['xlsx', 'csv'])

# Load data based on user input or default
if uploaded_file is not None:
    if uploaded_file.name.endswith('.csv'):
        raw_df = pd.read_csv(uploaded_file)
    else:
        raw_df = load_raw_data(uploaded_file)
else:
    # Attempt to load local default file
    raw_df = load_raw_data("upi_transactions.xlsx")

if raw_df is None:
    st.error("Dataset not found! Please upload 'upi_transactions.xlsx' using the sidebar.")
    st.stop()

# Preprocess the data
df = preprocess_data(raw_df)

# ==========================================
# 1. HOME PAGE
# ==========================================
if page == "🏠 Home":
    st.title("🇮🇳 Digital India: Growth of UPI Transactions")
    st.markdown("""
    <div class="card">
        <h3>Welcome to the UPI Data Analysis Dashboard</h3>
        <p>Unified Payments Interface (UPI) has revolutionized the digital payment ecosystem in India. 
        Developed by the National Payments Corporation of India (NPCI), UPI facilitates instant real-time 
        inter-bank peer-to-peer and person-to-merchant transactions.</p>
        <p>This project aims to analyze the incredible growth trajectory of UPI transactions, measuring the 
        volume, value, and increasing participation of banks across the network.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🌟 Project Highlights")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transactions", f"{df['Volume_Mn'].sum():,.2f} Mn")
    with col2:
        st.metric("Highest Value", f"₹{df['Value_Cr'].max():,.2f} Cr")
    with col3:
        st.metric("Peak Live Banks", int(df['Banks'].max()))
    with col4:
        st.metric("Total Records", len(df))
        
    st.image("https://upload.wikimedia.org/wikipedia/commons/e/e1/UPI-Logo-vector.svg", width=200)

# ==========================================
# 2. DATASET OVERVIEW PAGE
# ==========================================
elif page == "📄 Dataset Overview":
    st.title("📄 Dataset Overview")
    st.markdown("A brief look into the raw data before processing.")
    
    st.markdown("### Dataset Preview")
    st.dataframe(raw_df.head(), use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Dataset Shape")
        st.write(f"**Rows:** {raw_df.shape[0]}")
        st.write(f"**Columns:** {raw_df.shape[1]}")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Missing Values Summary")
        st.write(raw_df.isnull().sum())
        st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("Show Column Information"):
        st.write("Column Names:", list(raw_df.columns))
        # Capturing dataframe info
        buffer = io.StringIO()
        raw_df.info(buf=buffer)
        s = buffer.getvalue()
        st.text(s)

# ==========================================
# 3. DATA PREPROCESSING PAGE
# ==========================================
elif page == "⚙️ Data Preprocessing":
    st.title("⚙️ Data Preprocessing")
    st.markdown("""
    To perform mathematical analysis and generate visualizations, we must clean the raw data.
    The primary issues in the dataset are the string representations of numerical values (e.g., containing commas).
    """)
    
    with st.expander("View Preprocessing Code"):
        st.code("""
# Renaming columns for easier access
df.columns = ['Month', 'Banks', 'Volume_Mn', 'Value_Cr']

# Removing commas and converting to float
df['Volume_Mn'] = df['Volume_Mn'].astype(str).str.replace(',', '').astype(float)
df['Value_Cr'] = df['Value_Cr'].astype(str).str.replace(',', '').astype(float)
        """, language="python")
        
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Before Preprocessing")
        st.dataframe(raw_df.head(), use_container_width=True)
        st.text("Data Types:")
        st.write(raw_df.dtypes)
        
    with col2:
        st.subheader("After Preprocessing")
        st.dataframe(df.head(), use_container_width=True)
        st.text("Data Types:")
        st.write(df.dtypes)
        
    st.markdown("---")
    st.markdown(get_csv_download_link(df), unsafe_allow_html=True)

# ==========================================
# 4. EXPLORATORY DATA ANALYSIS PAGE
# ==========================================
elif page == "📊 Exploratory Data Analysis":
    st.title("📊 Exploratory Data Analysis (EDA)")
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("1. Statistical Summary")
    st.dataframe(df.describe(), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("2. Correlation Analysis")
    # Exclude non-numeric column 'Month'
    numeric_df = df[['Banks', 'Volume_Mn', 'Value_Cr']]
    corr_matrix = numeric_df.corr()
    st.dataframe(corr_matrix, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📝 Key Observations")
    st.markdown("""
    * **High Correlation:** There is a strong positive correlation between the number of participating banks, transaction volume, and transaction value.
    * **Consistent Growth:** The dataset clearly shows an upward trend in adoption across all metrics.
    * **Scale:** Values are extremely high, representing transactions in crores, indicating massive penetration of digital payments.
    """)
    st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 5. VISUALIZATIONS PAGE
# ==========================================
elif page == "📈 Visualizations":
    st.title("📈 Visualizations")
    
    # Interactive Filter
    st.sidebar.subheader("Filter Data")
    all_months = df['Month'].tolist()
    selected_months = st.sidebar.multiselect("Select Months to Display", options=all_months, default=all_months)
    
    if selected_months:
        filtered_df = df[df['Month'].isin(selected_months)]
    else:
        filtered_df = df
        
    # Reversing for chronological plotting assuming original data has newest first
    plot_df = filtered_df.iloc[::-1].reset_index(drop=True)

    sns.set_theme(style="whitegrid", palette="pastel")
    
    # 1. Line Chart
    st.subheader("1. Growth of UPI Transaction Volume")
    fig1, ax1 = plt.subplots(figsize=(10, 5))
    sns.lineplot(data=plot_df, x='Month', y='Volume_Mn', marker='o', color='#2B6CB0', linewidth=2, ax=ax1)
    ax1.set_title("UPI Transaction Volume Over Time")
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Volume (in Millions)")
    plt.xticks(rotation=45)
    st.pyplot(fig1)
    st.markdown(get_plot_download_link(fig1, "line_chart.png"), unsafe_allow_html=True)
    st.info("Interpretation: The line chart illustrates the steady month-on-month growth in the number of UPI transactions.")
    st.markdown("---")

    # 2. Bar Chart
    st.subheader("2. Number of Banks Participating in UPI")
    fig2, ax2 = plt.subplots(figsize=(10, 5))
    sns.barplot(data=plot_df, x='Month', y='Banks', palette="viridis", ax=ax2)
    ax2.set_title("Bank Participation Growth")
    ax2.set_xlabel("Month")
    ax2.set_ylabel("Number of Banks")
    plt.xticks(rotation=45)
    st.pyplot(fig2)
    st.markdown(get_plot_download_link(fig2, "bar_chart.png"), unsafe_allow_html=True)
    st.info("Interpretation: This bar chart demonstrates the expanding ecosystem of UPI, with an increasing number of banks going live on the platform.")
    st.markdown("---")

    col_hist, col_box = st.columns(2)
    
    with col_hist:
        # 3. Histogram
        st.subheader("3. Distribution of Volume")
        fig3, ax3 = plt.subplots(figsize=(6, 4))
        sns.histplot(df['Volume_Mn'], bins=5, kde=True, color='#48BB78', ax=ax3)
        ax3.set_title("Transaction Volume Distribution")
        st.pyplot(fig3)
        st.markdown(get_plot_download_link(fig3, "histogram.png"), unsafe_allow_html=True)
        st.info("Interpretation: Shows the frequency distribution of transaction volumes.")
        
    with col_box:
        # 4. Boxplot
        st.subheader("4. Distribution of Value")
        fig4, ax4 = plt.subplots(figsize=(6, 4))
        sns.boxplot(y=df['Value_Cr'], color='#ED8936', ax=ax4)
        ax4.set_title("Transaction Value Boxplot")
        st.pyplot(fig4)
        st.markdown(get_plot_download_link(fig4, "boxplot.png"), unsafe_allow_html=True)
        st.info("Interpretation: Visualizes the spread and identifies any potential outliers in transaction values.")
        
    st.markdown("---")
    
    # 5. Heatmap
    st.subheader("5. Correlation Heatmap")
    fig5, ax5 = plt.subplots(figsize=(8, 6))
    corr = df[['Banks', 'Volume_Mn', 'Value_Cr']].corr()
    sns.heatmap(corr, annot=True, cmap="YlGnBu", linewidths=.5, ax=ax5)
    ax5.set_title("Correlation between Variables")
    st.pyplot(fig5)
    st.markdown(get_plot_download_link(fig5, "heatmap.png"), unsafe_allow_html=True)
    st.info("Interpretation: The heatmap confirms a near-perfect positive correlation between the number of banks, transaction volume, and transaction value.")

# ==========================================
# 6. INSIGHTS & CONCLUSION PAGE
# ==========================================
elif page == "💡 Insights & Conclusion":
    st.title("💡 Insights & Conclusion")
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🔍 Major Findings")
    st.markdown("""
    * **Exponential Adoption:** UPI has seen massive adoption, acting as the backbone of digital payments in India.
    * **Ecosystem Expansion:** An increasing number of banking institutions are continually joining the network, making UPI universally accessible.
    * **Value vs Volume:** Both transaction volume and total monetary value scale proportionately, indicating that not only are more transactions happening, but high-value transactions are also becoming common.
    """)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📈 Growth Trends")
    st.markdown("""
    The consistent upward trajectory across all visualizations proves that digital payment literacy and trust are at an all-time high in the Indian market.
    """)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🇮🇳 Importance of Digital Payments")
    st.markdown("""
    * **Financial Inclusion:** Brings banking services to remote populations.
    * **Transparency:** Reduces the shadow economy by tracking money flow.
    * **Convenience:** Instant, 24/7 transfers without visiting a branch.
    """)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.success("### Conclusion\nThis project successfully demonstrates the monumental growth of the Digital India initiative through UPI data analysis. The Streamlit framework provided an excellent interactive environment to showcase these findings effectively.")
