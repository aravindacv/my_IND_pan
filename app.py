import streamlit as st
import pandas as pd
import numpy as np
from utils.pan_validator import clean_and_validate_data
from io import StringIO, BytesIO

# Page configuration
st.set_page_config(
    page_title="PAN Card Validator",
    page_icon="🇮🇳",
    layout="wide"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {color: #1a73e8; font-size: 2rem; font-weight: bold; text-align: center;}
    .success-box {background-color: #d4edda; color: #155724; padding: 15px; border-radius: 5px; margin-bottom: 20px;}
    .error-box {background-color: #f8d7da; color: #721c24; padding: 15px; border-radius: 5px; margin-bottom: 20px;}
    </style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<div class="main-header">INDIAN PAN Card Validation System</div>', unsafe_allow_html=True)
st.write("Upload your dataset and validate PAN cards against Indian regulatory standards")

# Sidebar for file upload
with st.sidebar:
    st.header("Upload Data")
    uploaded_file = st.file_uploader(
        "Choose CSV or Excel file",
        type=['csv', 'xls', 'xlsx'],
        help="Supported formats: CSV, XLS, XLSX"
    )

# Main content area
if uploaded_file is not None:
    try:
        # Read file based on extension
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(uploaded_file)
        else:
            st.error("Unsupported file format. Please upload CSV or Excel files.")
            st.stop()

        # Find potential PAN columns
        potential_pan_cols = [col for col in df.columns if 'pan' in col.lower()]
        
        if not potential_pan_cols:
            st.error("No PAN columns detected. Please ensure your file contains a column with 'PAN' in the name.")
            st.stop()

        # Column selection
        selected_column = st.selectbox(
            "Select PAN column",
            options=potential_pan_cols,
            index=0
        )

        # Process button
        if st.button("Validate PAN Cards", type="primary"):
            with st.spinner("Processing data..."):
                # Clean and validate data
                results_df = clean_and_validate_data(df, selected_column)
                
                # Calculate statistics
                total_records = len(results_df)
                valid_count = results_df['is_valid'].sum()
                invalid_count = total_records - valid_count
                
                # Display statistics
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Records", total_records)
                col2.metric("Valid PANs", valid_count)
                col3.metric("Invalid PANs", invalid_count)
                
                # Results tabs
                tab1, tab2 = st.tabs(["✅ Valid PANs", "❌ Invalid PANs"])
                
                with tab1:
                    valid_pans = results_df[results_df['is_valid']]
                    st.dataframe(valid_pans, use_container_width=True)
                    
                    # Download valid PANs
                    csv_buffer = StringIO()
                    valid_pans.to_csv(csv_buffer, index=False)
                    st.download_button(
                        label="Download Valid PANs",
                        data=csv_buffer.getvalue(),
                        file_name="valid_pans.csv",
                        mime="text/csv"
                    )
                
                with tab2:
                    invalid_pans = results_df[~results_df['is_valid']]
                    st.dataframe(invalid_pans, use_container_width=True)
                    
                    # Download invalid PANs
                    csv_buffer = StringIO()
                    invalid_pans.to_csv(csv_buffer, index=False)
                    st.download_button(
                        label="Download Invalid PANs",
                        data=csv_buffer.getvalue(),
                        file_name="invalid_pans.csv",
                        mime="text/csv"
                    )
                
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        st.exception(e)

# Sample data section
st.markdown("---")
st.subheader("📊 Sample Test Data")
st.write("Use these files to test the application:")
with st.expander("Sample Files"):
    st.download_button(
        label="Valid PANs (CSV)",
        data=open('sample_data/valid_pans.csv', 'rb').read(),
        file_name='valid_pans.csv',
        mime='text/csv'
    )
    st.download_button(
        label="Invalid PANs (Excel)",
        data=open('sample_data/invalid_pans.xlsx', 'rb').read(),
        file_name='invalid_pans.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

# Deployment instructions
st.markdown("---")
st.subheader("🚀 Deployment")
st.write("1. **Local Testing**:")
st.code("streamlit run app.py", language="bash")
st.write("2. **Cloud Deployment** (Streamlit Sharing):")
st.markdown("""
- Push code to GitHub/GitLab
- Go to [Streamlit Sharing](https://share.streamlit.io/)
- Connect your repository and deploy
""")

# Footer
st.markdown("---")
st.caption("Built with Streamlit • PAN Validation Tool v1.0")