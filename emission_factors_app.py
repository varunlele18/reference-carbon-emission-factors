import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
import json

# Page configuration
st.set_page_config(
    page_title="Emission Factors Repository",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'emission_factors' not in st.session_state:
    st.session_state.emission_factors = pd.DataFrame()
    
if 'initialized' not in st.session_state:
    # Sample data for demonstration
    sample_data = {
        'Factor_ID': ['EF001', 'EF002', 'EF003', 'EF004', 'EF005', 'EF006', 'EF007', 'EF008'],
        'Source': ['DEFRA', 'GHG Protocol', 'EPA', 'DEFRA', 'IEA', 'IPCC', 'DEFRA', 'GHG Protocol'],
        'Scope': ['Scope 1', 'Scope 2', 'Scope 3', 'Scope 1', 'Scope 2', 'Scope 1', 'Scope 3', 'Scope 3'],
        'Category': ['Stationary Combustion', 'Purchased Electricity', 'Business Travel', 'Mobile Combustion', 
                     'Purchased Electricity', 'Fugitive Emissions', 'Upstream Transportation', 'Employee Commuting'],
        'Subcategory': ['Natural Gas', 'Grid Electricity', 'Air Travel - Domestic', 'Petrol - Passenger Car',
                       'Grid Electricity - Renewables', 'Refrigerants - R-134a', 'Road Freight', 'Car - Average'],
        'Description': ['Natural gas combustion in boilers', 'Grid electricity consumption - national average',
                       'Domestic flight - economy class', 'Petrol consumption in passenger vehicles',
                       'Renewable electricity - wind/solar', 'R-134a refrigerant leakage',
                       'Road freight transport - average vehicle', 'Employee commuting by car - average'],
        'Emission_Factor': [0.18316, 0.233, 0.24587, 2.31, 0.045, 1430, 0.10312, 0.17166],
        'Unit': ['kg CO2e/kWh', 'kg CO2e/kWh', 'kg CO2e/km', 'kg CO2e/liter', 'kg CO2e/kWh', 
                'kg CO2e/kg', 'kg CO2e/tonne.km', 'kg CO2e/km'],
        'Geography': ['UK', 'Global', 'USA', 'UK', 'Global', 'Global', 'UK', 'UK'],
        'Year': [2024, 2023, 2024, 2024, 2023, 2023, 2024, 2024],
        'Data_Quality': ['High', 'High', 'Medium', 'High', 'High', 'High', 'Medium', 'Medium'],
        'Last_Updated': ['2024-01-15', '2023-12-01', '2024-02-10', '2024-01-15', '2023-11-20', 
                        '2023-10-05', '2024-01-15', '2024-01-15'],
        'Notes': ['Updated coefficients for 2024', 'Based on global average grid mix', 
                 'Includes radiative forcing', 'Average for UK passenger vehicles',
                 'Certified renewable sources only', 'GWP100 from AR5',
                 'HGV average load factor 50%', 'UK average commute distance']
    }
    st.session_state.emission_factors = pd.DataFrame(sample_data)
    st.session_state.initialized = True

# Helper functions
def add_emission_factor(data_dict):
    """Add a new emission factor to the repository"""
    new_row = pd.DataFrame([data_dict])
    st.session_state.emission_factors = pd.concat(
        [st.session_state.emission_factors, new_row], 
        ignore_index=True
    )

def export_to_csv(df):
    """Export dataframe to CSV"""
    return df.to_csv(index=False).encode('utf-8')

def export_to_excel(df):
    """Export dataframe to Excel"""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Emission Factors')
    return output.getvalue()

# Sidebar navigation
st.sidebar.title("🌍 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Browse Factors", "Add New Factor", "Bulk Upload", "Analytics", "About"]
)

# Main content
if page == "Dashboard":
    st.markdown('<p class="main-header">Emission Factors Repository</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Central repository for sustainability emission factors across all scopes</p>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Factors", len(st.session_state.emission_factors))
    
    with col2:
        sources = st.session_state.emission_factors['Source'].nunique() if not st.session_state.emission_factors.empty else 0
        st.metric("Data Sources", sources)
    
    with col3:
        scopes = st.session_state.emission_factors['Scope'].nunique() if not st.session_state.emission_factors.empty else 0
        st.metric("Scopes Covered", scopes)
    
    with col4:
        categories = st.session_state.emission_factors['Category'].nunique() if not st.session_state.emission_factors.empty else 0
        st.metric("Categories", categories)
    
    if not st.session_state.emission_factors.empty:
        st.markdown("---")
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Factors by Scope")
            scope_counts = st.session_state.emission_factors['Scope'].value_counts()
            fig = px.pie(values=scope_counts.values, names=scope_counts.index, 
                        color_discrete_sequence=px.colors.qualitative.Set3)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("📚 Factors by Source")
            source_counts = st.session_state.emission_factors['Source'].value_counts()
            fig = px.bar(x=source_counts.index, y=source_counts.values,
                        labels={'x': 'Source', 'y': 'Count'},
                        color_discrete_sequence=['#1f77b4'])
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.subheader("🔍 Recent Additions")
        recent_df = st.session_state.emission_factors.sort_values('Last_Updated', ascending=False).head(5)
        st.dataframe(recent_df[['Factor_ID', 'Source', 'Scope', 'Category', 'Subcategory', 'Last_Updated']], 
                    use_container_width=True)

elif page == "Browse Factors":
    st.markdown('<p class="main-header">Browse Emission Factors</p>', unsafe_allow_html=True)
    
    if st.session_state.emission_factors.empty:
        st.info("No emission factors found. Add some factors to get started!")
    else:
        # Search and filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("🔍 Search", placeholder="Search by keyword...")
        
        with col2:
            scope_filter = st.multiselect("Filter by Scope", 
                                         options=st.session_state.emission_factors['Scope'].unique(),
                                         default=None)
        
        with col3:
            source_filter = st.multiselect("Filter by Source",
                                          options=st.session_state.emission_factors['Source'].unique(),
                                          default=None)
        
        # Apply filters
        filtered_df = st.session_state.emission_factors.copy()
        
        if search_term:
            mask = filtered_df.apply(lambda row: row.astype(str).str.contains(search_term, case=False).any(), axis=1)
            filtered_df = filtered_df[mask]
        
        if scope_filter:
            filtered_df = filtered_df[filtered_df['Scope'].isin(scope_filter)]
        
        if source_filter:
            filtered_df = filtered_df[filtered_df['Source'].isin(source_filter)]
        
        st.markdown(f"**Showing {len(filtered_df)} of {len(st.session_state.emission_factors)} factors**")
        
        # Display data
        st.dataframe(filtered_df, use_container_width=True, height=400)
        
        # Export options
        st.markdown("---")
        st.subheader("📥 Export Data")
        col1, col2 = st.columns(2)
        
        with col1:
            csv_data = export_to_csv(filtered_df)
            st.download_button(
                label="Download as CSV",
                data=csv_data,
                file_name=f"emission_factors_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
        with col2:
            excel_data = export_to_excel(filtered_df)
            st.download_button(
                label="Download as Excel",
                data=excel_data,
                file_name=f"emission_factors_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

elif page == "Add New Factor":
    st.markdown('<p class="main-header">Add New Emission Factor</p>', unsafe_allow_html=True)
    
    with st.form("add_factor_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            factor_id = st.text_input("Factor ID*", placeholder="e.g., EF009")
            source = st.selectbox("Source*", ["DEFRA", "GHG Protocol", "EPA", "IEA", "IPCC", "Custom"])
            scope = st.selectbox("Scope*", ["Scope 1", "Scope 2", "Scope 3"])
            category = st.text_input("Category*", placeholder="e.g., Stationary Combustion")
            subcategory = st.text_input("Subcategory", placeholder="e.g., Natural Gas")
            description = st.text_area("Description*")
        
        with col2:
            emission_factor = st.number_input("Emission Factor*", min_value=0.0, format="%.5f")
            unit = st.text_input("Unit*", placeholder="e.g., kg CO2e/kWh")
            geography = st.text_input("Geography*", placeholder="e.g., UK, Global")
            year = st.number_input("Year*", min_value=2000, max_value=2030, value=2024)
            data_quality = st.selectbox("Data Quality", ["High", "Medium", "Low"])
            notes = st.text_area("Notes")
        
        submitted = st.form_submit_button("Add Emission Factor")
        
        if submitted:
            if not all([factor_id, source, scope, category, description, emission_factor, unit, geography]):
                st.error("Please fill in all required fields marked with *")
            else:
                new_factor = {
                    'Factor_ID': factor_id,
                    'Source': source,
                    'Scope': scope,
                    'Category': category,
                    'Subcategory': subcategory,
                    'Description': description,
                    'Emission_Factor': emission_factor,
                    'Unit': unit,
                    'Geography': geography,
                    'Year': year,
                    'Data_Quality': data_quality,
                    'Last_Updated': datetime.now().strftime('%Y-%m-%d'),
                    'Notes': notes
                }
                add_emission_factor(new_factor)
                st.success(f"✅ Emission factor {factor_id} added successfully!")
                st.balloons()

elif page == "Bulk Upload":
    st.markdown('<p class="main-header">Bulk Upload Emission Factors</p>', unsafe_allow_html=True)
    
    st.info("Upload a CSV or Excel file with emission factors. The file should contain the following columns: " +
            "Factor_ID, Source, Scope, Category, Subcategory, Description, Emission_Factor, Unit, Geography, Year, Data_Quality, Notes")
    
    # Download template
    template_data = {
        'Factor_ID': [''],
        'Source': [''],
        'Scope': [''],
        'Category': [''],
        'Subcategory': [''],
        'Description': [''],
        'Emission_Factor': [''],
        'Unit': [''],
        'Geography': [''],
        'Year': [''],
        'Data_Quality': [''],
        'Notes': ['']
    }
    template_df = pd.DataFrame(template_data)
    template_csv = export_to_csv(template_df)
    
    st.download_button(
        label="📥 Download CSV Template",
        data=template_csv,
        file_name="emission_factors_template.csv",
        mime="text/csv"
    )
    
    st.markdown("---")
    
    uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx'])
    
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                upload_df = pd.read_csv(uploaded_file)
            else:
                upload_df = pd.read_excel(uploaded_file)
            
            st.success(f"✅ File uploaded successfully! Found {len(upload_df)} rows.")
            st.dataframe(upload_df.head(), use_container_width=True)
            
            if st.button("Import Data"):
                upload_df['Last_Updated'] = datetime.now().strftime('%Y-%m-%d')
                st.session_state.emission_factors = pd.concat(
                    [st.session_state.emission_factors, upload_df],
                    ignore_index=True
                )
                st.success(f"✅ Successfully imported {len(upload_df)} emission factors!")
                st.balloons()
        
        except Exception as e:
            st.error(f"Error reading file: {str(e)}")

elif page == "Analytics":
    st.markdown('<p class="main-header">Analytics & Insights</p>', unsafe_allow_html=True)
    
    if st.session_state.emission_factors.empty:
        st.info("No data available for analytics. Please add emission factors first.")
    else:
        # Category distribution
        st.subheader("📊 Category Distribution")
        category_counts = st.session_state.emission_factors['Category'].value_counts()
        fig = px.bar(x=category_counts.values, y=category_counts.index, orientation='h',
                    labels={'x': 'Count', 'y': 'Category'},
                    color_discrete_sequence=['#2ecc71'])
        st.plotly_chart(fig, use_container_width=True)
        
        # Year trends
        st.subheader("📈 Emission Factors by Year")
        year_counts = st.session_state.emission_factors['Year'].value_counts().sort_index()
        fig = px.line(x=year_counts.index, y=year_counts.values,
                     labels={'x': 'Year', 'y': 'Number of Factors'},
                     markers=True)
        st.plotly_chart(fig, use_container_width=True)
        
        # Data quality distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Data Quality Distribution")
            quality_counts = st.session_state.emission_factors['Data_Quality'].value_counts()
            fig = px.pie(values=quality_counts.values, names=quality_counts.index,
                        color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🌍 Geographic Coverage")
            geo_counts = st.session_state.emission_factors['Geography'].value_counts().head(10)
            fig = px.bar(x=geo_counts.index, y=geo_counts.values,
                        labels={'x': 'Geography', 'y': 'Count'},
                        color_discrete_sequence=['#e74c3c'])
            st.plotly_chart(fig, use_container_width=True)

else:  # About page
    st.markdown('<p class="main-header">About This Application</p>', unsafe_allow_html=True)
    
    st.markdown("""
    ## 🌍 Emission Factors Repository
    
    This application serves as a **central repository for sustainability emission factors** used in greenhouse gas (GHG) 
    accounting and carbon footprint calculations.
    
    ### 📋 Features
    
    - **Comprehensive Coverage**: Store emission factors from multiple authoritative sources (DEFRA, GHG Protocol, EPA, IEA, IPCC)
    - **All Scopes Supported**: Covers Scope 1, 2, and 3 emissions across various categories
    - **Easy Search & Filter**: Quickly find the emission factors you need
    - **Bulk Operations**: Upload multiple factors at once via CSV/Excel
    - **Analytics**: Gain insights into your emission factor database
    - **Export Capabilities**: Download data in CSV or Excel format
    
    ### 🎯 Scope Coverage
    
    - **Scope 1**: Direct emissions from owned or controlled sources
    - **Scope 2**: Indirect emissions from purchased energy
    - **Scope 3**: All other indirect emissions in the value chain
    
    ### 📚 Data Sources
    
    - **DEFRA**: UK Government emission factors
    - **GHG Protocol**: Global standard for emissions accounting
    - **EPA**: US Environmental Protection Agency
    - **IEA**: International Energy Agency
    - **IPCC**: Intergovernmental Panel on Climate Change
    - **Custom**: Organization-specific factors
    
    ### 🔧 Technical Details
    
    - Built with Streamlit
    - Data stored in session state (CSV export/import supported)
    - Suitable for deployment on Streamlit Community Cloud
    
    ### 📞 Support
    
    For questions or suggestions, please provide feedback through your organization's channels.
    
    ---
    
    **Version**: 1.0.0  
    **Last Updated**: January 2025
    """)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Quick Stats")
st.sidebar.metric("Database Size", f"{len(st.session_state.emission_factors)} factors")
st.sidebar.markdown(f"**Last Update**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
