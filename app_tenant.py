# -*- coding: utf-8 -*-
"""
Tenant Rent Prediction Web App (Cloud-ready, joblib only)
Author: GODSON
"""

import streamlit as st
import pandas as pd
import os
import joblib
from datetime import datetime

# -------------------------------
def load_model():
    """Load the ML model (joblib only)."""
    MODEL_FILE = os.path.join(os.path.dirname(__file__), "tenant_model.joblib")
    if not os.path.exists(MODEL_FILE):
        st.error("❌ Model file not found. Please upload tenant_model.joblib.")
        st.stop()
    return joblib.load(MODEL_FILE)

def load_history():
    """Load existing history CSV or create empty DataFrame."""
    HISTORY_FILE = os.path.join(os.path.dirname(__file__), "tenant_history.csv")
    if os.path.exists(HISTORY_FILE):
        history_df = pd.read_csv(HISTORY_FILE)
    else:
        history_df = pd.DataFrame(columns=[
            'BHK','Size','Bathroom','Furnishing Status','Tenant Preferred',
            'City','Point of Contact','Area Locality','Posted On','Area Type','Floor','Predicted Rent'
        ])
    return history_df, HISTORY_FILE

# -------------------------------
def main():
    # Page config
    st.set_page_config(page_title="Tenant Rent Prediction", page_icon="🏠", layout="wide")

    # Add custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .prediction-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin: 20px 0;
    }
    .metric-card {
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        border-left: 4px solid #2E86C1;
        margin: 10px 0;
    }
    .sidebar-header {
        background: linear-gradient(135deg, #2E86C1 0%, #7D3C98 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Load model and history
    model = load_model()
    history_df, HISTORY_FILE = load_history()

    # App title (same name, enhanced styling)
    st.markdown('<h1 class="main-header">🏡 Tenant Rent Prediction System</h1>', unsafe_allow_html=True)
    st.markdown(
        """
        <p style="text-align:center; color:#7D3C98; font-size:18px; margin-bottom:30px;">
        Enter tenant & property details to predict monthly rent and manage records.
        </p>
        """, unsafe_allow_html=True
    )
    st.markdown("---")

    # Sidebar inputs with enhanced design
    st.sidebar.markdown('<div class="sidebar-header">🔧 Tenant & Property Details</div>', unsafe_allow_html=True)
    
    # Group inputs in columns for better layout
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        BHK = st.number_input("BHK", min_value=1, max_value=10, value=2, help="Number of bedrooms, hall, kitchen")
        Size = st.number_input("Size (sq.ft)", min_value=100, max_value=10000, value=950, step=50)
        Bathroom = st.number_input("Bathrooms", min_value=1, max_value=10, value=2)
        
    with col2:
        Furnishing_Status = st.selectbox("Furnishing Status", ["Unfurnished", "Semi-Furnished", "Furnished"])
        Tenant_Preferred = st.selectbox("Tenant Preferred", ["Bachelors", "Family", "Bachelors/Family"])
        Point_of_Contact = st.selectbox("Point of Contact", ["Contact Owner", "Contact Agent", "Contact Builder"])
    
    City = st.sidebar.text_input("City", placeholder="Enter city name")
    Area_Locality = st.sidebar.text_input("Area Locality", placeholder="Enter locality/area")
    Area_Type = st.sidebar.selectbox("Area Type", ["Super Area", "Carpet Area", "Built Area"])
    Floor = st.sidebar.text_input("Floor (e.g. '5 out of 10')", "5 out of 10", placeholder="Floor number out of total floors")
    Posted_On = st.sidebar.date_input("Posted On", datetime.now())

    # Enhanced predict button
    if st.sidebar.button(" Predict Rent", use_container_width=True, type="primary"):
        if not City.strip() or not Area_Locality.strip():
            st.sidebar.warning(" Please enter both City and Area Locality")
        else:
            # Prepare input
            input_data = pd.DataFrame({
                'BHK':[BHK],
                'Size':[Size],
                'Bathroom':[Bathroom],
                'Furnishing Status':[Furnishing_Status],
                'Tenant Preferred':[Tenant_Preferred],
                'City':[City],
                'Point of Contact':[Point_of_Contact],
                'Area Locality':[Area_Locality],
                'Posted On':[str(Posted_On)],
                'Area Type':[Area_Type],
                'Floor':[Floor]
            })

            predicted_rent = model.predict(input_data)[0]

            # Save to history
            input_data['Predicted Rent'] = predicted_rent
            history_df = pd.concat([history_df, input_data], ignore_index=True)
            history_df.to_csv(HISTORY_FILE, index=False)

            # Enhanced prediction display
            st.markdown(
                f"""
                <div class="prediction-card">
                    <h2 style="color:white; margin:0; font-size:2.5rem;">₹ {predicted_rent:,.2f}</h2>
                    <p style="color:white; margin:0; opacity:0.9; font-size:1.2rem;">Predicted Monthly Rent</p>
                </div>
                """, unsafe_allow_html=True
            )

            # Additional metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h4> Price per Sq.ft</h4>
                    <h3>{predicted_rent/Size:,.2f}</h3>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h4> Price per BHK</h4>
                    <h3> {predicted_rent/BHK:,.2f}</h3>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                status = "Reasonable" if predicted_rent <= 90000 else "High"
                color = "#28a745" if predicted_rent <= 90000 else "#dc3545"
                st.markdown(f"""
                <div class="metric-card">
                    <h4> Rent Status</h4>
                    <h3 style="color:{color};">{status}</h3>
                </div>
                """, unsafe_allow_html=True)

            # Recommendation message
            if predicted_rent > 90000:
                st.error(" **High rent**: Tenant may struggle to pay on time. Consider negotiation.")
            else:
                st.success(" **Reasonable rent**: Tenant likely to pay on time. Good for quick occupancy.")

    # Quick Stats Section
    if not history_df.empty:
        st.markdown("---")
        st.subheader(" Quick Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Predictions", len(history_df))
        with col2:
            avg_rent = history_df['Predicted Rent'].mean()
            st.metric("Average Rent", f" {avg_rent:,.0f}")
        with col3:
            max_rent = history_df['Predicted Rent'].max()
            st.metric("Highest Rent", f" {max_rent:,.0f}")
        with col4:
            min_rent = history_df['Predicted Rent'].min()
            st.metric("Lowest Rent", f" {min_rent:,.0f}")

    # Enhanced Old predictions section
    st.markdown("---")
    st.subheader(" Prediction History")
    
    if not history_df.empty:
        # Add sorting options
        col1, col2 = st.columns([3, 1])
        
        with col2:
            sort_by = st.selectbox("Sort by", 
                                 ['Predicted Rent', 'BHK', 'Size', 'Posted On'],
                                 key="sort_select")
            ascending = st.checkbox("Ascending order", value=False)
        
        # Sort the dataframe
        sorted_df = history_df.sort_values(by=sort_by, ascending=ascending)
        
        # Display with better formatting
        st.dataframe(
            sorted_df.style.format({
                'Predicted Rent': ' {:,.2f}',
                'Size': '{:,} sq.ft'
            }).background_gradient(subset=['Predicted Rent'], cmap='Blues'),
            use_container_width=True,
            height=400
        )
        
        # Enhanced delete functionality
        st.markdown("Delete Records")
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            delete_index = st.number_input("Row index to delete", 
                                         min_value=0, 
                                         max_value=len(history_df)-1, 
                                         step=1,
                                         help="Enter the row number to delete")
        
        with col2:
            if st.button("Delete Row", type="secondary"):
                if 0 <= delete_index < len(history_df):
                    history_df.drop(index=delete_index, inplace=True)
                    history_df.reset_index(drop=True, inplace=True)
                    history_df.to_csv(HISTORY_FILE, index=False)
                    st.success(f" Row {delete_index} deleted successfully!")
                    st.rerun()
                else:
                    st.error("Invalid row index!")
        
        with col3:
            # Export functionality
            if st.button("Export to CSV"):
                csv = history_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"rent_predictions_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    key="download_csv"
                )
    else:
        st.info(" No prediction history yet. Make your first prediction to see it here!")

# -------------------------------
if __name__ == "__main__":
    main()