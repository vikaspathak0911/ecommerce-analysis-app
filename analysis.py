import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.colors as colors
import streamlit as st

# Set default theme
px.defaults.template = "plotly_white"

# -----------------------
# Preprocessing Function
# -----------------------
def preprocess_data(df, mapping):
    """Convert dates and add new time-based columns."""
    df['Order Date'] = pd.to_datetime(df[mapping['Order Date']])
    df['Ship Date'] = pd.to_datetime(df[mapping['Ship Date']])
    
    df['Order Month'] = df['Order Date'].dt.month
    df['Order Year'] = df['Order Date'].dt.year
    df['Order Day of Week'] = df['Order Date'].dt.dayofweek
    return df

# -----------------------
# Analysis Functions
# -----------------------
def monthly_sales_analysis(df, mapping):
    sales_by_month = df.groupby('Order Month')[mapping['Sales']].sum().reset_index()
    fig = px.line(sales_by_month, x='Order Month', y=mapping['Sales'], title='Monthly Sales Analysis')
    return fig

def sales_by_category_analysis(df, mapping):
    sales_by_category = df.groupby(mapping['Category'])[mapping['Sales']].sum().reset_index()
    fig = px.pie(sales_by_category, values=mapping['Sales'], names=mapping['Category'],
                 hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
    return fig

def sales_by_subcategory_analysis(df, mapping):
    sales_by_subcategory = df.groupby(mapping['Sub-Category'])[mapping['Sales']].sum().reset_index()
    fig = px.bar(sales_by_subcategory, x=mapping['Sub-Category'], y=mapping['Sales'],
                 title='Sales Analysis by Sub-Category')
    return fig

def monthly_profit_analysis(df, mapping):
    profit_by_month = df.groupby('Order Month')[mapping['Profit']].sum().reset_index()
    fig = px.line(profit_by_month, x='Order Month', y=mapping['Profit'], title='Monthly Profit Analysis')
    return fig

def profit_by_category_analysis(df, mapping):
    profit_by_category = df.groupby(mapping['Category'])[mapping['Profit']].sum().reset_index()
    fig = px.pie(profit_by_category, values=mapping['Profit'], names=mapping['Category'],
                 hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
    return fig

def profit_by_subcategory_analysis(df, mapping):
    profit_by_subcategory = df.groupby(mapping['Sub-Category'])[mapping['Profit']].sum().reset_index()
    fig = px.bar(profit_by_subcategory, x=mapping['Sub-Category'], y=mapping['Profit'],
                 title='Profit Analysis by Sub-Category')
    return fig

def sales_profit_segment_analysis(df, mapping):
    sales_profit_by_segment = df.groupby(mapping['Segment']).agg({
        mapping['Sales']: 'sum',
        mapping['Profit']: 'sum'
    }).reset_index()

    color_palette = colors.qualitative.Pastel
    fig = go.Figure()
    fig.add_trace(go.Bar(x=sales_profit_by_segment[mapping['Segment']],
                         y=sales_profit_by_segment[mapping['Sales']],
                         name='Sales', marker_color=color_palette[0]))
    fig.add_trace(go.Bar(x=sales_profit_by_segment[mapping['Segment']],
                         y=sales_profit_by_segment[mapping['Profit']],
                         name='Profit', marker_color=color_palette[1]))
    fig.update_layout(title='Sales and Profit Analysis by Segment',
                      xaxis_title='Segment', yaxis_title='Amount')
    return fig

def sales_to_profit_ratio(df, mapping):
    sales_profit_by_segment = df.groupby(mapping['Segment']).agg({
        mapping['Sales']: 'sum',
        mapping['Profit']: 'sum'
    }).reset_index()
    sales_profit_by_segment['Sales_to_Profit_Ratio'] = (
        sales_profit_by_segment[mapping['Sales']] / sales_profit_by_segment[mapping['Profit']]
    )
    return sales_profit_by_segment[['Segment', 'Sales_to_Profit_Ratio']]

# -----------------------
# Streamlit App
# -----------------------
st.title("📊 E-Commerce Data Analysis Dashboard")

# Upload dataset
uploaded_file = st.file_uploader("Upload your dataset", type=["csv", "xlsx"])
if uploaded_file:
    # Load file
    if uploaded_file.name.endswith("csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.write("✅ File uploaded successfully!")
    st.write("Detected Columns:", df.columns.tolist())

    # Column Mapping
    st.subheader("📝 Map your dataset columns")
    order_date_col = st.selectbox("Select Order Date column", df.columns)
    ship_date_col = st.selectbox("Select Ship Date column", df.columns)
    sales_col = st.selectbox("Select Sales column", df.columns)
    profit_col = st.selectbox("Select Profit column", df.columns)
    category_col = st.selectbox("Select Category column", df.columns)
    subcategory_col = st.selectbox("Select Sub-Category column", df.columns)
    segment_col = st.selectbox("Select Segment column", df.columns)

    mapping = {
        "Order Date": order_date_col,
        "Ship Date": ship_date_col,
        "Sales": sales_col,
        "Profit": profit_col,
        "Category": category_col,
        "Sub-Category": subcategory_col,
        "Segment": segment_col
    }

    # Preprocess
    df = preprocess_data(df, mapping)

    # Select Analyses
    st.subheader("📌 Select Analyses to Run")
    analysis_options = [
        "Monthly Sales", "Sales by Category", "Sales by Sub-Category",
        "Monthly Profit", "Profit by Category", "Profit by Sub-Category",
        "Sales vs Profit by Segment", "Sales-to-Profit Ratio"
    ]
    selected_options = st.multiselect("Choose analyses:", analysis_options, default=[])

    if st.checkbox("Select All"):
        selected_options = analysis_options

    # Run analyses
    if "Monthly Sales" in selected_options:
        st.plotly_chart(monthly_sales_analysis(df, mapping))

    if "Sales by Category" in selected_options:
        st.plotly_chart(sales_by_category_analysis(df, mapping))

    if "Sales by Sub-Category" in selected_options:
        st.plotly_chart(sales_by_subcategory_analysis(df, mapping))

    if "Monthly Profit" in selected_options:
        st.plotly_chart(monthly_profit_analysis(df, mapping))

    if "Profit by Category" in selected_options:
        st.plotly_chart(profit_by_category_analysis(df, mapping))

    if "Profit by Sub-Category" in selected_options:
        st.plotly_chart(profit_by_subcategory_analysis(df, mapping))

    if "Sales vs Profit by Segment" in selected_options:
        st.plotly_chart(sales_profit_segment_analysis(df, mapping))

    if "Sales-to-Profit Ratio" in selected_options:
        st.write(sales_to_profit_ratio(df, mapping))
