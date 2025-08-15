import streamlit as st
import os
import pandas as pd
import numpy as np
from datetime import datetime
from PIL import Image
import json
import hashlib
import plotly.express as px
import plotly.graph_objects as go
from face.extract_id_face import extract_face
from face.infer_match import extract_features, cosine_similarity

# Page configuration
st.set_page_config(
    page_title="Enhanced Face Verification System",
    page_icon="🔐",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        border-left: 5px solid #667eea;
        margin: 1rem 0;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.15);
    }
    .metric-card h3 {
        color: #495057;
        font-size: 1rem;
        margin-bottom: 0.5rem;
        font-weight: 600;
    }
    .metric-card h2 {
        color: #667eea;
        font-size: 2.5rem;
        margin: 0;
        font-weight: 700;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    .result-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 2rem 0;
    }
    .match-yes { color: #00ff88; font-weight: bold; font-size: 1.5em; }
    .match-no { color: #ff4757; font-weight: bold; font-size: 1.5em; }
    </style>
""", unsafe_allow_html=True)

# Constants
HISTORY_FILE = "verification_history.csv"
UPLOAD_FOLDER = "static"
CONFIG_FILE = "config.json"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

# Configuration management
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {
        "threshold": 0.4,
        "max_file_size": 10,
        "allowed_extensions": ["jpg", "jpeg", "png"],
        "auto_save": True,
        "debug_mode": False
    }

def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

# User management
def load_users():
    if os.path.exists("users.json"):
        with open("users.json", 'r') as f:
            return json.load(f)
    return {
        "admin": {
            "password": hashlib.sha256("admin123".encode()).hexdigest(),
            "role": "admin",
            "email": "admin@example.com"
        }
    }

def save_users(users):
    with open("users.json", 'w') as f:
        json.dump(users, f, indent=2)

def verify_user(username, password):
    users = load_users()
    if username in users:
        if users[username]["password"] == hashlib.sha256(password.encode()).hexdigest():
            return True, users[username]
    return False, None

# Data management
def save_history(name, email, similarity, match, selfie_path, id_card_path, id_face_path, confidence=None):
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_row = {
        "Name": name,
        "Email": email,
        "Date": date_str,
        "Similarity": f"{similarity:.4f}",
        "Match": match,
        "Confidence": confidence or "N/A",
        "Selfie": selfie_path,
        "ID Card": id_card_path,
        "ID Face": id_face_path
    }
    
    if os.path.exists(HISTORY_FILE):
        df = pd.read_csv(HISTORY_FILE)
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([new_row])
    df.to_csv(HISTORY_FILE, index=False)

def load_history():
    if os.path.exists(HISTORY_FILE):
        return pd.read_csv(HISTORY_FILE)
    else:
        return pd.DataFrame(columns=["Name", "Email", "Date", "Similarity", "Match", "Confidence", "Selfie", "ID Card", "ID Face"])

# Analytics functions
def generate_analytics(df):
    if df.empty:
        return None
    
    try:
        # Convert similarity to numeric, handling any non-numeric values
        df['Similarity_Numeric'] = pd.to_numeric(df['Similarity'], errors='coerce')
        
        total_verifications = len(df)
        successful_matches = len(df[df['Match'] == 'YES'])
        success_rate = (successful_matches / total_verifications) * 100 if total_verifications > 0 else 0
        
        avg_similarity = df['Similarity_Numeric'].mean()
        median_similarity = df['Similarity_Numeric'].median()
        
        # Handle date conversion safely
        try:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
            df['Hour'] = df['Date'].dt.hour
            df['Day'] = df['Date'].dt.day_name()
            
            hourly_dist = df['Hour'].value_counts().sort_index()
            daily_dist = df['Day'].value_counts()
        except:
            # If date conversion fails, create empty distributions
            hourly_dist = pd.Series(dtype='int64')
            daily_dist = pd.Series(dtype='int64')
        
        return {
            'total_verifications': total_verifications,
            'successful_matches': successful_matches,
            'success_rate': success_rate,
            'avg_similarity': avg_similarity if not pd.isna(avg_similarity) else 0.0,
            'median_similarity': median_similarity if not pd.isna(median_similarity) else 0.0,
            'hourly_distribution': hourly_dist,
            'daily_distribution': daily_dist
        }
    except Exception as e:
        st.error(f"Error generating analytics: {str(e)}")
        return None

# Main application
def main():
    config = load_config()
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem;">
            <h2>🔐 Face Verification</h2>
            <p>Enhanced Identity Verification System</p>
        </div>
        """, unsafe_allow_html=True)
        
        if not st.session_state.authenticated:
            tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
            
            with tab1:
                st.markdown("### Login")
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                
                if st.button("Login", key="login_btn"):
                    is_valid, user_info = verify_user(username, password)
                    if is_valid:
                        st.session_state.authenticated = True
                        st.session_state.current_user = user_info
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials!")
                
                st.markdown("**Default:** admin / admin123")
            
            with tab2:
                st.markdown("### Create New Account")
                new_username = st.text_input("New Username", key="signup_username")
                new_password = st.text_input("New Password", type="password", key="signup_password")
                confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")
                new_email = st.text_input("Email", key="signup_email")
                new_role = st.selectbox("Role", ["user", "admin"], key="signup_role")
                
                if st.button("Create Account", key="signup_btn"):
                    if new_password != confirm_password:
                        st.error("Passwords do not match!")
                    elif len(new_password) < 6:
                        st.error("Password must be at least 6 characters long!")
                    elif not new_username or not new_password or not new_email:
                        st.error("All fields are required!")
                    else:
                        # Create new user
                        users = load_users()
                        if new_username in users:
                            st.error("Username already exists!")
                        else:
                            users[new_username] = {
                                "username": new_username,
                                "password": hashlib.sha256(new_password.encode()).hexdigest(),
                                "role": new_role,
                                "email": new_email,
                                "created_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
                            }
                            save_users(users)
                            st.success(f"Account created successfully! You can now login as {new_username}")
                            st.rerun()
        else:
            st.success(f"Welcome, {st.session_state.current_user['role'].title()}!")
            
            menu = st.selectbox(
                "Navigation",
                ["🏠 Dashboard", "🔍 Verification", "📊 Analytics", "⚙️ Settings", "📋 History"]
            )
            
            if st.button("Logout"):
                st.session_state.authenticated = False
                st.session_state.current_user = None
                st.rerun()
    
    if not st.session_state.authenticated:
        st.markdown("""
        <div class="main-header">
            <h1>🔐 Enhanced Face Verification System</h1>
            <p>Please login to access the system</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Main content based on selection
    if menu == "🏠 Dashboard":
        show_dashboard()
    elif menu == "🔍 Verification":
        show_verification()
    elif menu == "📊 Analytics":
        show_analytics()
    elif menu == "⚙️ Settings":
        show_settings(config)
    elif menu == "📋 History":
        show_history()

def show_dashboard():
    st.markdown("""
    <div class="main-header">
        <h1>🏠 System Dashboard</h1>
        <p>Overview of your face verification system</p>
    </div>
    """, unsafe_allow_html=True)
    
    df = load_history()
    analytics = generate_analytics(df)
    
    if analytics:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Verifications</h3>
                <h2>{analytics['total_verifications']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Success Rate</h3>
                <h2>{analytics['success_rate']:.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Avg Similarity</h3>
                <h2>{analytics['avg_similarity']:.3f}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            try:
                # Safely calculate today's count
                df_copy = df.copy()
                df_copy['Date'] = pd.to_datetime(df_copy['Date'], errors='coerce')
                today_str = datetime.now().strftime('%Y-%m-%d')
                today_count = len(df_copy[df_copy['Date'].dt.strftime('%Y-%m-%d') == today_str])
            except:
                today_count = 0
            
            st.markdown(f"""
            <div class="metric-card">
                <h3>Today's Verifications</h3>
                <h2>{today_count}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        # Recent activity
        st.subheader("📈 Recent Activity")
        if not df.empty:
            recent_df = df.tail(5)
            st.dataframe(recent_df[["Name", "Email", "Date", "Similarity", "Match"]], use_container_width=True)
        
        # Quick charts
        col1, col2 = st.columns(2)
        
        with col1:
            if not df.empty and 'Similarity_Numeric' in df.columns:
                try:
                    # Filter out NaN values for the histogram
                    valid_data = df[df['Similarity_Numeric'].notna()]
                    if not valid_data.empty:
                        fig = px.histogram(
                            valid_data, 
                            x='Similarity_Numeric', 
                            nbins=20, 
                            title="Similarity Distribution",
                            labels={'Similarity_Numeric': 'Similarity Score'}
                        )
                        fig.update_layout(
                            xaxis_title="Similarity Score",
                            yaxis_title="Frequency",
                            showlegend=False
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No valid similarity data for chart")
                except Exception as e:
                    st.error(f"Error creating similarity chart: {str(e)}")
        
        with col2:
            if not df.empty:
                try:
                    df_copy = df.copy()
                    df_copy['Date'] = pd.to_datetime(df_copy['Date'], errors='coerce')
                    valid_dates = df_copy[df_copy['Date'].notna()]
                    if not valid_dates.empty:
                        daily_counts = valid_dates.groupby(valid_dates['Date'].dt.date).size()
                        fig = px.line(
                            x=daily_counts.index, 
                            y=daily_counts.values, 
                            title="Daily Verification Count",
                            labels={'x': 'Date', 'y': 'Count'}
                        )
                        fig.update_layout(
                            xaxis_title="Date",
                            yaxis_title="Verification Count",
                            showlegend=False
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No valid date data for chart")
                except Exception as e:
                    st.error(f"Error creating daily count chart: {str(e)}")
    else:
        st.info("No verification data available yet. Start by performing some verifications!")

def show_verification():
    st.markdown("""
    <div class="main-header">
        <h1>🔍 Face Verification</h1>
        <p>Verify identity using selfie and ID card</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("verification_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name", placeholder="Enter your full name")
            email = st.text_input("Email Address", placeholder="Enter your email")
        
        with col2:
            id_type = st.selectbox("ID Type", ["Driver's License", "Passport", "National ID", "Other"])
            purpose = st.selectbox("Verification Purpose", ["Account Creation", "Identity Verification", "Access Control", "Other"])
        
        st.markdown("### 📸 Image Upload")
        
        tab1, tab2 = st.tabs(["📁 Upload Images", "📷 Capture with Camera"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                selfie = st.file_uploader("Selfie Image", type=["jpg", "jpeg", "png"])
            with col2:
                id_card = st.file_uploader("ID Card Image", type=["jpg", "jpeg", "png"])
        
        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                selfie_cam = st.camera_input("Capture Selfie")
            with col2:
                id_card_cam = st.camera_input("Capture ID Card")
        
        submitted = st.form_submit_button("🔍 Start Verification", type="primary")
        
        if submitted:
            if not name or not email:
                st.error("Please provide both name and email!")
                return
            
            if not (selfie or selfie_cam) or not (id_card or id_card_cam):
                st.error("Please provide both selfie and ID card images!")
                return
            
            with st.spinner("Processing verification..."):
                process_verification(name, email, id_type, purpose, selfie, selfie_cam, id_card, id_card_cam)

def process_verification(name, email, id_type, purpose, selfie, selfie_cam, id_card, id_card_cam):
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    selfie_path = os.path.join(UPLOAD_FOLDER, f"{name}_selfie_{timestamp}.jpg")
    id_card_path = os.path.join(UPLOAD_FOLDER, f"{name}_idcard_{timestamp}.jpg")
    id_face_path = os.path.join(UPLOAD_FOLDER, f"{name}_idface_{timestamp}.jpg")
    
    try:
        # Save images
        if selfie:
            with open(selfie_path, "wb") as f:
                f.write(selfie.getbuffer())
        elif selfie_cam:
            img = Image.open(selfie_cam)
            img.save(selfie_path)
        
        if id_card:
            with open(id_card_path, "wb") as f:
                f.write(id_card.getbuffer())
        elif id_card_cam:
            img = Image.open(id_card_cam)
            img.save(id_card_path)
        
        # Show preview
        st.subheader("📸 Image Preview")
        cols = st.columns(3)
        with cols[0]:
            st.image(selfie_path, caption="Selfie", width=200)
        with cols[1]:
            st.image(id_card_path, caption="ID Card", width=200)
        
        # Extract face
        with st.spinner("Extracting face from ID card..."):
            ok = extract_face(id_card_path, id_face_path)
        
        with cols[2]:
            if ok:
                st.image(id_face_path, caption="Extracted Face", width=200)
            else:
                st.error("❌ Face not detected in ID card")
                return
        
        # Process verification
        with st.spinner("Analyzing facial features..."):
            feat_selfie = extract_features(selfie_path)
            feat_id = extract_features(id_face_path)
            similarity = cosine_similarity([feat_selfie], [feat_id])[0][0]
        
        config = load_config()
        threshold = config.get("threshold", 0.4)
        match = "YES" if similarity >= threshold else "NO"
        
        # Calculate confidence
        if similarity >= 0.8:
            confidence = "Very High"
        elif similarity >= 0.6:
            confidence = "High"
        elif similarity >= 0.4:
            confidence = "Medium"
        else:
            confidence = "Low"
        
        # Display results
        st.markdown(f"""
        <div class="result-box">
            <h2>🔍 Verification Results</h2>
            <div style="font-size: 1.2em; margin: 1rem 0;">
                <strong>Cosine Similarity:</strong> {similarity:.4f}<br>
                <strong>Confidence Level:</strong> {confidence}<br>
                <strong>Match Result:</strong> <span class="match-{'yes' if match=='YES' else 'no'}">{match}</span>
            </div>
            <p style="margin-top: 1rem; opacity: 0.9;">
                Threshold: {threshold} | ID Type: {id_type} | Purpose: {purpose}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Save to history
        save_history(name, email, similarity, match, selfie_path, id_card_path, id_face_path, confidence)
        
        if match == "YES":
            st.success("✅ Identity verification successful!")
        else:
            st.warning("⚠️ Identity verification failed.")
        
        # Download results
        st.subheader("📥 Download Results")
        results_data = {
            "Name": name,
            "Email": email,
            "ID Type": id_type,
            "Purpose": purpose,
            "Verification Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Similarity Score": f"{similarity:.4f}",
            "Match Result": match,
            "Confidence Level": confidence
        }
        
        results_df = pd.DataFrame([results_data])
        csv = results_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Results (CSV)",
            data=csv,
            file_name=f"verification_result_{name}_{timestamp}.csv",
            mime="text/csv"
        )
        
    except Exception as e:
        st.error(f"❌ Error during verification: {str(e)}")

def show_analytics():
    st.markdown("""
    <div class="main-header">
        <h1>📊 Analytics Dashboard</h1>
        <p>Detailed insights and performance metrics</p>
    </div>
    """, unsafe_allow_html=True)
    
    df = load_history()
    if df.empty:
        st.info("No data available for analytics. Perform some verifications first!")
        return
    
    analytics = generate_analytics(df)
    
    # Time-based analysis
    st.subheader("⏰ Time-based Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        if not analytics['hourly_distribution'].empty:
            try:
                fig = px.bar(
                    x=analytics['hourly_distribution'].index,
                    y=analytics['hourly_distribution'].values,
                    title="Verifications by Hour of Day",
                    labels={'x': 'Hour', 'y': 'Count'}
                )
                fig.update_layout(
                    xaxis_title="Hour of Day",
                    yaxis_title="Verification Count",
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error creating hourly chart: {str(e)}")
        else:
            st.info("No hourly data available")
    
    with col2:
        if not analytics['daily_distribution'].empty:
            try:
                fig = px.bar(
                    x=analytics['daily_distribution'].index,
                    y=analytics['daily_distribution'].values,
                    title="Verifications by Day of Week",
                    labels={'x': 'Day', 'y': 'Count'}
                )
                fig.update_layout(
                    xaxis_title="Day of Week",
                    yaxis_title="Verification Count",
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error creating daily chart: {str(e)}")
        else:
            st.info("No daily data available")
    
    # Performance metrics
    st.subheader("📊 Performance Metrics")
    metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
    
    with metrics_col1:
        st.metric("Total Verifications", analytics['total_verifications'])
        st.metric("Success Rate", f"{analytics['success_rate']:.1f}%")
    
    with metrics_col2:
        st.metric("Average Similarity", f"{analytics['avg_similarity']:.3f}")
        st.metric("Median Similarity", f"{analytics['median_similarity']:.3f}")
    
    with metrics_col3:
        try:
            peak_hour = analytics['hourly_distribution'].idxmax() if not analytics['hourly_distribution'].empty else "N/A"
            peak_day = analytics['daily_distribution'].idxmax() if not analytics['daily_distribution'].empty else "N/A"
            st.metric("Peak Hour", peak_hour)
            st.metric("Peak Day", peak_day)
        except:
            st.metric("Peak Hour", "N/A")
            st.metric("Peak Day", "N/A")

def show_settings(config):
    st.markdown("""
    <div class="main-header">
        <h1>⚙️ System Settings</h1>
        <p>Configure system parameters and preferences</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("settings_form"):
        st.subheader("🔧 Verification Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            threshold = st.slider("Similarity Threshold", 0.1, 1.0, config.get("threshold", 0.4), 0.05)
            max_file_size = st.number_input("Max File Size (MB)", 1, 50, config.get("max_file_size", 10))
        
        with col2:
            auto_save = st.checkbox("Auto-save Results", config.get("auto_save", True))
            debug_mode = st.checkbox("Debug Mode", config.get("debug_mode", False))
        
        st.subheader("📁 File Settings")
        allowed_extensions = st.multiselect(
            "Allowed File Extensions",
            ["jpg", "jpeg", "png", "bmp", "tiff"],
            default=config.get("allowed_extensions", ["jpg", "jpeg", "png"])
        )
        
        submitted = st.form_submit_button("💾 Save Settings")
        
        if submitted:
            new_config = {
                "threshold": threshold,
                "max_file_size": max_file_size,
                "allowed_extensions": allowed_extensions,
                "auto_save": auto_save,
                "debug_mode": debug_mode
            }
            save_config(new_config)
            st.success("Settings saved successfully!")

def show_history():
    st.markdown("""
    <div class="main-header">
        <h1>📋 Verification History</h1>
        <p>Complete record of all verifications</p>
    </div>
    """, unsafe_allow_html=True)
    
    df = load_history()
    
    if df.empty:
        st.info("No verification history available yet.")
        return
    
    # Filters
    st.subheader("🔍 Filter Results")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        name_filter = st.text_input("Filter by Name", placeholder="Enter name to filter")
    
    with col2:
        match_filter = st.selectbox("Filter by Match Result", ["All", "YES", "NO"])
    
    with col3:
        date_filter = st.date_input("Filter by Date", value=datetime.now())
    
    # Apply filters
    filtered_df = df.copy()
    
    if name_filter:
        filtered_df = filtered_df[filtered_df['Name'].str.contains(name_filter, case=False, na=False)]
    
    if match_filter != "All":
        filtered_df = filtered_df[filtered_df['Match'] == match_filter]
    
    if date_filter:
        filtered_df = filtered_df[filtered_df['Date'].str.startswith(date_filter.strftime('%Y-%m-%d'))]
    
    # Display results
    st.subheader(f"📊 Filtered Results ({len(filtered_df)} records)")
    
    if not filtered_df.empty:
        st.dataframe(filtered_df, use_container_width=True)
        
        # Export options
        st.subheader("📥 Export Data")
        col1, col2 = st.columns(2)
        
        with col1:
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"verification_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            json_data = filtered_df.to_json(orient='records', indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name=f"verification_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    else:
        st.warning("No results match the selected filters.")

if __name__ == "__main__":
    main()
