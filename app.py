import streamlit as st
import pandas as pd
from supabase import create_client, Client
import plotly.graph_objects as go
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="Trends Analysis Dashboard - Mr. Bowens",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #333;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
    }
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 0.5rem;
        font-weight: bold;
        display: inline-block;
    }
    .status-approved {
        background-color: #d4edda;
        color: #155724;
    }
    .status-pending {
        background-color: #fff3cd;
        color: #856404;
    }
    .status-rejected {
        background-color: #f8d7da;
        color: #721c24;
    }
    .status-draft {
        background-color: #e2e3e5;
        color: #383d41;
    }
    .status-ready_to_publish {
        background-color: #d1ecf1;
        color: #0c5460;
    }
    .status-needs_revision {
        background-color: #fff3cd;
        color: #856404;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stDataFrame {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Supabase client
@st.cache_resource
def init_supabase():
    url = "https://lwwzqvmfklognxrqrdan.supabase.co"
    key = "sb_secret_HVgfnL_lVORmzukAaAOTSA_o3nxqIdh"
    
    # Create client without proxy options to avoid compatibility issues
    try:
        from supabase.client import ClientOptions
        options = ClientOptions(
            schema="public",
            auto_refresh_token=True,
            persist_session=True,
        )
        return create_client(url, key, options=options)
    except:
        # Fallback to simple client creation
        return create_client(url, key)

supabase: Client = init_supabase()

# Session state initialization
if 'selected_trend' not in st.session_state:
    st.session_state.selected_trend = None
if 'selected_kernpunt' not in st.session_state:
    st.session_state.selected_kernpunt = None
if 'refresh_trigger' not in st.session_state:
    st.session_state.refresh_trigger = 0

# Data fetching functions
@st.cache_data(ttl=60)
def fetch_departments(_refresh_trigger):
    response = supabase.table("departments").select("*").execute()
    return pd.DataFrame(response.data)

@st.cache_data(ttl=60)
def fetch_kernpunten(_refresh_trigger):
    response = supabase.table("kernpunten").select("*").execute()
    return pd.DataFrame(response.data)

@st.cache_data(ttl=60)
def fetch_trends(_refresh_trigger):
    response = supabase.table("trends").select("*").execute()
    return pd.DataFrame(response.data)

def refresh_data():
    st.session_state.refresh_trigger += 1
    st.cache_data.clear()

# Update functions
def update_trend_status(trend_id, status, reviewed_by, notes=""):
    try:
        data = {
            "status": status,
            "reviewed_by": reviewed_by,
            "reviewed_at": datetime.now().isoformat(),
            "review_notes": notes
        }
        supabase.table("trends").update(data).eq("id", trend_id).execute()
        st.success(f"Trend status updated to {status}")
        refresh_data()
    except Exception as e:
        st.error(f"Error updating trend: {str(e)}")

def update_kernpunt_trends_status(kernpunt_id, trends_created):
    try:
        data = {
            "trends_created": trends_created,
            "updated_at": datetime.now().isoformat()
        }
        supabase.table("kernpunten").update(data).eq("id", kernpunt_id).execute()
        st.success("Kernpunt status updated")
        refresh_data()
    except Exception as e:
        st.error(f"Error updating kernpunt: {str(e)}")

# Visualization functions
def create_impact_radar_chart(impact_breakdown):
    if not impact_breakdown:
        return None
    
    try:
        if isinstance(impact_breakdown, str):
            impact_data = json.loads(impact_breakdown)
        else:
            impact_data = impact_breakdown
        
        categories = list(impact_data.keys())
        current_values = [impact_data[cat].get('current', 0) for cat in categories]
        required_values = [impact_data[cat].get('required', 0) for cat in categories]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=current_values,
            theta=categories,
            fill='toself',
            name='Current Skills',
            line_color='blue'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=required_values,
            theta=categories,
            fill='toself',
            name='Required Skills',
            line_color='red'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )),
            showlegend=True,
            title="Skill Gap Analysis"
        )
        
        return fig
    except:
        return None

def display_impact_barometer(impact_score, impact_label):
    if impact_score:
        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("Impact Score", f"{impact_score}/10")
        with col2:
            progress = impact_score / 10
            st.progress(progress)
            st.write(f"**{impact_label or 'N/A'}**")

# Sidebar navigation
st.sidebar.markdown("## Navigation")
page = st.sidebar.radio(
    "Select View",
    ["Trends Overview", "Kernpunten", "Departments", "Analytics"]
)

st.sidebar.markdown("---")
if st.sidebar.button("Refresh Data"):
    refresh_data()
    st.sidebar.success("Data refreshed!")

# Main header
st.markdown('<div class="main-header">Trends Analysis Dashboard</div>', unsafe_allow_html=True)

# TRENDS OVERVIEW PAGE
if page == "Trends Overview":
    st.markdown("### Trends Overview")
    
    # Fetch data
    df_trends = fetch_trends(st.session_state.refresh_trigger)
    df_departments = fetch_departments(st.session_state.refresh_trigger)
    
    if not df_trends.empty:
        # Filters
        st.markdown("#### Filters")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            sectors = ["All"] + sorted(df_trends['department_name'].dropna().unique().tolist())
            selected_sector = st.selectbox("Sector", sectors)
        
        with col2:
            impact_levels = ["All"] + sorted(df_trends['impact_label'].dropna().unique().tolist())
            selected_impact = st.selectbox("Impact Level", impact_levels)
        
        with col3:
            horizons = ["All"] + sorted(df_trends['time_horizon'].dropna().unique().tolist())
            selected_horizon = st.selectbox("Time Horizon", horizons)
        
        with col4:
            statuses = ["All"] + sorted(df_trends['status'].dropna().unique().tolist())
            selected_status = st.selectbox("Status", statuses)
        
        # Apply filters
        filtered_df = df_trends.copy()
        if selected_sector != "All":
            filtered_df = filtered_df[filtered_df['department_name'] == selected_sector]
        if selected_impact != "All":
            filtered_df = filtered_df[filtered_df['impact_label'] == selected_impact]
        if selected_horizon != "All":
            filtered_df = filtered_df[filtered_df['time_horizon'] == selected_horizon]
        if selected_status != "All":
            filtered_df = filtered_df[filtered_df['status'] == selected_status]
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Trends", len(filtered_df))
        with col2:
            approved_count = len(filtered_df[filtered_df['status'] == 'approved']) if 'status' in filtered_df.columns else 0
            st.metric("Approved", approved_count)
        with col3:
            pending_count = len(filtered_df[filtered_df['status'].isna() | (filtered_df['status'] == 'pending')])
            st.metric("Pending Review", pending_count)
        with col4:
            avg_impact = filtered_df['impact_score'].mean() if 'impact_score' in filtered_df.columns else 0
            st.metric("Avg Impact Score", f"{avg_impact:.1f}")
        
        st.markdown("---")
        
        # Main table
        st.markdown("#### Trends Table")
        
        # Prepare display columns
        display_columns = ['title', 'department_name', 'impact_score', 'impact_label', 
                          'time_horizon', 'status', 'created_at']
        available_columns = [col for col in display_columns if col in filtered_df.columns]
        
        if available_columns:
            display_df = filtered_df[available_columns].copy()
            
            # Format datetime
            if 'created_at' in display_df.columns:
                display_df['created_at'] = pd.to_datetime(display_df['created_at']).dt.strftime('%Y-%m-%d')
            
            # Display table with row selection
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "title": st.column_config.TextColumn("Title", width="large"),
                    "department_name": st.column_config.TextColumn("Department", width="medium"),
                    "impact_score": st.column_config.NumberColumn("Impact", format="%.1f"),
                    "impact_label": st.column_config.TextColumn("Impact Level"),
                    "time_horizon": st.column_config.TextColumn("Horizon"),
                    "status": st.column_config.TextColumn("Status"),
                    "created_at": st.column_config.TextColumn("Created")
                }
            )
            
            # Row selection for detail view
            st.markdown("---")
            st.markdown("#### Trend Details")
            
            trend_titles = filtered_df['title'].tolist() if 'title' in filtered_df.columns else []
            selected_trend_title = st.selectbox(
                "Select a trend to view details",
                ["Select a trend..."] + trend_titles
            )
            
            if selected_trend_title != "Select a trend...":
                trend_data = filtered_df[filtered_df['title'] == selected_trend_title].iloc[0]
                
                # Detail panel
                with st.container():
                    st.markdown("##### Trend Detail View")
                    
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f"**Title:** {trend_data.get('title', 'N/A')}")
                        st.markdown(f"**Department:** {trend_data.get('department_name', 'N/A')}")
                        st.markdown(f"**Scope:** {trend_data.get('scope', 'N/A')}")
                        st.markdown(f"**Time Horizon:** {trend_data.get('time_horizon', 'N/A')}")
                        
                        if trend_data.get('werkvloer_voorbeeld'):
                            st.markdown("**Workplace Example:**")
                            st.info(trend_data['werkvloer_voorbeeld'])
                        
                        if trend_data.get('gevolgen_werk'):
                            st.markdown("**Work Consequences:**")
                            st.info(trend_data['gevolgen_werk'])
                        
                        if trend_data.get('gevolgen_skills'):
                            st.markdown("**Skills Consequences:**")
                            st.info(trend_data['gevolgen_skills'])
                        
                        if trend_data.get('bronnen'):
                            st.markdown("**Sources:**")
                            bronnen = trend_data['bronnen']
                            
                            # Parse sources if they're in JSON format
                            if isinstance(bronnen, str):
                                try:
                                    bronnen = json.loads(bronnen)
                                except:
                                    st.text(bronnen)
                                    bronnen = None
                            
                            # Display sources in a formatted way
                            if isinstance(bronnen, list) and len(bronnen) > 0:
                                for idx, source in enumerate(bronnen, 1):
                                    if isinstance(source, dict):
                                        with st.container():
                                            st.markdown(f"**Source {idx}**")
                                            col_a, col_b = st.columns([3, 1])
                                            with col_a:
                                                if source.get('url'):
                                                    st.markdown(f"🔗 [{source.get('organisatie', 'Link')}]({source['url']})")
                                                else:
                                                    st.markdown(f"📄 {source.get('organisatie', 'N/A')}")
                                            with col_b:
                                                reliability = source.get('betrouwbaarheid', 'N/A')
                                                if reliability == 'Hoog':
                                                    st.success(f"✓ {reliability}", icon="✅")
                                                elif reliability == 'Middel':
                                                    st.warning(f"⚠ {reliability}", icon="⚠️")
                                                elif reliability == 'Laag':
                                                    st.error(f"✗ {reliability}", icon="❌")
                                                else:
                                                    st.info(reliability)
                                            
                                            if source.get('jaartal'):
                                                st.caption(f"Year: {source['jaartal']}")
                                            
                                            if idx < len(bronnen):
                                                st.markdown("---")
                                    else:
                                        st.text(f"{idx}. {source}")
                            elif bronnen:
                                st.text(str(bronnen))
                    
                    with col2:
                        display_impact_barometer(
                            trend_data.get('impact_score'),
                            trend_data.get('impact_label')
                        )
                        
                        st.markdown("**Current Status:**")
                        status = trend_data.get('status', 'draft')
                        status_class = f"status-{status}" if status else "status-draft"
                        # Format status for display
                        status_display = status.replace('_', ' ').title() if status else "Draft"
                        st.markdown(
                            f'<span class="status-badge {status_class}">{status_display}</span>',
                            unsafe_allow_html=True
                        )
                        
                        if trend_data.get('reviewed_by'):
                            st.markdown(f"**Reviewed by:** {trend_data['reviewed_by']}")
                            if trend_data.get('reviewed_at'):
                                st.markdown(f"**Reviewed at:** {trend_data['reviewed_at']}")
                        
                        if trend_data.get('review_notes'):
                            st.markdown("**Review Notes:**")
                            st.text(trend_data['review_notes'])
                    
                    # Skill Gap Visualizer
                    if trend_data.get('impact_breakdown'):
                        st.markdown("##### Skill Gap Visualizer")
                        fig = create_impact_radar_chart(trend_data['impact_breakdown'])
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)
                    
                    # Additional information
                    with st.expander("Additional Information"):
                        if trend_data.get('cijfers'):
                            st.markdown("**Data/Numbers:**")
                            st.text(trend_data['cijfers'])
                        
                        if trend_data.get('regionale_vertaling'):
                            st.markdown("**Regional Translation:**")
                            st.text(trend_data['regionale_vertaling'])
                        
                        if trend_data.get('llo_kansen'):
                            st.markdown("**LLO Opportunities:**")
                            st.text(trend_data['llo_kansen'])
                    
                    # Approval section
                    st.markdown("---")
                    st.markdown("##### Review & Approval")
                    
                    # Show current status prominently
                    current_status = trend_data.get('status', 'draft')
                    current_display = current_status.replace('_', ' ').title() if current_status else "Draft"
                    st.info(f"Current Status: **{current_display}**")
                    
                    # Status workflow guide
                    with st.expander("ℹ️ Status Workflow Guide"):
                        st.markdown("""
                        **Status Workflow:**
                        1. **Draft** → Initial state, trend is being worked on
                        2. **Ready to Publish** → Trend is complete and ready for review
                        3. **Pending** → Under review by reviewer
                        4. **Approved** → Trend is approved and can be published
                        5. **Needs Revision** → Trend needs changes before approval
                        6. **Rejected** → Trend is rejected (requires notes)
                        """)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        reviewer_name = st.text_input("Reviewer Name", key=f"reviewer_{trend_data['id']}")
                    
                    with col2:
                        # Define available status transitions
                        all_statuses = ["draft", "ready_to_publish", "pending", "approved", "rejected", "needs_revision"]
                        
                        # Set default index based on current status
                        default_index = 0
                        if current_status in all_statuses:
                            default_index = all_statuses.index(current_status)
                        
                        new_status = st.selectbox(
                            "Update Status To",
                            all_statuses,
                            index=default_index,
                            key=f"status_{trend_data['id']}"
                        )
                    
                    review_notes = st.text_area("Review Notes (optional)", key=f"notes_{trend_data['id']}")
                    
                    col_btn1, col_btn2 = st.columns([1, 4])
                    with col_btn1:
                        if st.button("Update Status", key=f"update_{trend_data['id']}", type="primary"):
                            if reviewer_name:
                                update_trend_status(
                                    trend_data['id'],
                                    new_status,
                                    reviewer_name,
                                    review_notes
                                )
                            else:
                                st.warning("Please enter reviewer name")
                    
                    # Quick action buttons
                    st.markdown("**Quick Actions:**")
                    col_q1, col_q2, col_q3, col_q4 = st.columns(4)
                    
                    with col_q1:
                        if st.button("Mark as Ready", key=f"ready_{trend_data['id']}"):
                            if reviewer_name:
                                update_trend_status(trend_data['id'], "ready_to_publish", reviewer_name, "Marked as ready to publish")
                            else:
                                st.warning("Enter reviewer name first")
                    
                    with col_q2:
                        if st.button("Approve", key=f"approve_{trend_data['id']}"):
                            if reviewer_name:
                                update_trend_status(trend_data['id'], "approved", reviewer_name, review_notes or "Approved")
                            else:
                                st.warning("Enter reviewer name first")
                    
                    with col_q3:
                        if st.button("Needs Revision", key=f"revision_{trend_data['id']}"):
                            if reviewer_name:
                                update_trend_status(trend_data['id'], "needs_revision", reviewer_name, review_notes or "Needs revision")
                            else:
                                st.warning("Enter reviewer name first")
                    
                    with col_q4:
                        if st.button("Reject", key=f"reject_{trend_data['id']}"):
                            if reviewer_name and review_notes:
                                update_trend_status(trend_data['id'], "rejected", reviewer_name, review_notes)
                            else:
                                st.warning("Enter reviewer name and notes for rejection")
        else:
            st.info("No trends available")
    else:
        st.info("No trends data available. The table might be empty.")

# KERNPUNTEN PAGE
elif page == "Kernpunten":
    st.markdown("### Kernpunten Overview")
    
    df_kernpunten = fetch_kernpunten(st.session_state.refresh_trigger)
    
    if not df_kernpunten.empty:
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Kernpunten", len(df_kernpunten))
        with col2:
            trends_created_count = df_kernpunten['trends_created'].sum() if 'trends_created' in df_kernpunten.columns else 0
            st.metric("Trends Created", int(trends_created_count))
        with col3:
            total_points = df_kernpunten['total_kernpunten'].sum() if 'total_kernpunten' in df_kernpunten.columns else 0
            st.metric("Total Points", int(total_points))
        
        st.markdown("---")
        
        # Filters
        if 'sector' in df_kernpunten.columns:
            sectors = ["All"] + sorted(df_kernpunten['sector'].dropna().unique().tolist())
            selected_sector = st.selectbox("Filter by Sector", sectors)
            
            if selected_sector != "All":
                df_kernpunten = df_kernpunten[df_kernpunten['sector'] == selected_sector]
        
        # Display table
        display_columns = ['department_name', 'sector', 'total_kernpunten', 'trends_created', 'created_at']
        available_columns = [col for col in display_columns if col in df_kernpunten.columns]
        
        if available_columns:
            display_df = df_kernpunten[available_columns].copy()
            
            if 'created_at' in display_df.columns:
                display_df['created_at'] = pd.to_datetime(display_df['created_at']).dt.strftime('%Y-%m-%d')
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
            
            # Detail view
            st.markdown("---")
            st.markdown("#### Kernpunt Details")
            
            dept_names = df_kernpunten['department_name'].tolist() if 'department_name' in df_kernpunten.columns else []
            selected_dept = st.selectbox("Select a kernpunt to view details", ["Select..."] + dept_names)
            
            if selected_dept != "Select...":
                kernpunt_data = df_kernpunten[df_kernpunten['department_name'] == selected_dept].iloc[0]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Department:** {kernpunt_data.get('department_name', 'N/A')}")
                    st.markdown(f"**Sector:** {kernpunt_data.get('sector', 'N/A')}")
                    st.markdown(f"**Total Kernpunten:** {kernpunt_data.get('total_kernpunten', 0)}")
                    
                    if kernpunt_data.get('mbo_levels'):
                        st.markdown("**MBO Levels:**")
                        levels = kernpunt_data['mbo_levels']
                        if isinstance(levels, list):
                            st.write(", ".join(levels))
                        else:
                            st.write(levels)
                    
                    if kernpunt_data.get('kernpunten'):
                        st.markdown("**Kernpunten List:**")
                        kernpunten_list = kernpunt_data['kernpunten']
                        if isinstance(kernpunten_list, list):
                            for i, kp in enumerate(kernpunten_list, 1):
                                st.write(f"{i}. {kp}")
                        else:
                            st.write(kernpunten_list)
                    
                    if kernpunt_data.get('metadata'):
                        with st.expander("View Metadata"):
                            st.json(kernpunt_data['metadata'])
                
                with col2:
                    st.markdown("**Trends Status:**")
                    trends_status = kernpunt_data.get('trends_created', False)
                    status_text = "Created" if trends_status else "Not Created"
                    status_class = "status-approved" if trends_status else "status-pending"
                    st.markdown(
                        f'<span class="status-badge {status_class}">{status_text}</span>',
                        unsafe_allow_html=True
                    )
                    
                    st.markdown("---")
                    st.markdown("**Update Trends Status:**")
                    
                    new_trends_status = st.checkbox(
                        "Trends Created",
                        value=trends_status,
                        key=f"trends_{kernpunt_data['id']}"
                    )
                    
                    if st.button("Update Status", key=f"update_kp_{kernpunt_data['id']}"):
                        update_kernpunt_trends_status(kernpunt_data['id'], new_trends_status)
    else:
        st.info("No kernpunten data available")

# DEPARTMENTS PAGE
elif page == "Departments":
    st.markdown("### Departments Overview")
    
    df_departments = fetch_departments(st.session_state.refresh_trigger)
    
    if not df_departments.empty:
        # Metrics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Departments", len(df_departments))
        with col2:
            active_count = df_departments['is_active'].sum() if 'is_active' in df_departments.columns else 0
            st.metric("Active Departments", int(active_count))
        
        st.markdown("---")
        
        # Display table
        display_columns = ['name', 'branche_jongeren', 'branche_volwassenen', 'branche_org', 'oo_fonds', 'is_active']
        available_columns = [col for col in display_columns if col in df_departments.columns]
        
        if available_columns:
            st.dataframe(
                df_departments[available_columns],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": st.column_config.TextColumn("Department Name", width="large"),
                    "is_active": st.column_config.CheckboxColumn("Active")
                }
            )
            
            # Detail view
            st.markdown("---")
            st.markdown("#### Department Details")
            
            dept_names = df_departments['name'].tolist() if 'name' in df_departments.columns else []
            selected_dept = st.selectbox("Select a department", ["Select..."] + dept_names)
            
            if selected_dept != "Select...":
                dept_data = df_departments[df_departments['name'] == selected_dept].iloc[0]
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**Name:** {dept_data.get('name', 'N/A')}")
                    st.markdown(f"**Description:** {dept_data.get('description', 'N/A')}")
                    st.markdown(f"**Branche Jongeren:** {dept_data.get('branche_jongeren', 'N/A')}")
                    st.markdown(f"**Branche Volwassenen:** {dept_data.get('branche_volwassenen', 'N/A')}")
                
                with col2:
                    st.markdown(f"**Branche Org:** {dept_data.get('branche_org', 'N/A')}")
                    st.markdown(f"**OO Fonds:** {dept_data.get('oo_fonds', 'N/A')}")
                    is_active = dept_data.get('is_active', False)
                    status_class = "status-approved" if is_active else "status-pending"
                    status_text = "Active" if is_active else "Inactive"
                    st.markdown(
                        f'**Status:** <span class="status-badge {status_class}">{status_text}</span>',
                        unsafe_allow_html=True
                    )
    else:
        st.info("No departments data available")

# ANALYTICS PAGE
elif page == "Analytics":
    st.markdown("### Analytics Dashboard")
    
    df_trends = fetch_trends(st.session_state.refresh_trigger)
    df_kernpunten = fetch_kernpunten(st.session_state.refresh_trigger)
    df_departments = fetch_departments(st.session_state.refresh_trigger)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Trends", len(df_trends))
    with col2:
        st.metric("Total Kernpunten", len(df_kernpunten))
    with col3:
        st.metric("Total Departments", len(df_departments))
    with col4:
        if not df_trends.empty and 'impact_score' in df_trends.columns:
            avg_impact = df_trends['impact_score'].mean()
            st.metric("Avg Impact", f"{avg_impact:.2f}")
        else:
            st.metric("Avg Impact", "N/A")
    
    st.markdown("---")
    
    # Charts
    if not df_trends.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Trends by Department")
            if 'department_name' in df_trends.columns:
                dept_counts = df_trends['department_name'].value_counts()
                st.bar_chart(dept_counts)
        
        with col2:
            st.markdown("#### Trends by Status")
            if 'status' in df_trends.columns:
                status_counts = df_trends['status'].fillna('pending').value_counts()
                st.bar_chart(status_counts)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Impact Distribution")
            if 'impact_label' in df_trends.columns:
                impact_counts = df_trends['impact_label'].value_counts()
                st.bar_chart(impact_counts)
        
        with col2:
            st.markdown("#### Time Horizon Distribution")
            if 'time_horizon' in df_trends.columns:
                horizon_counts = df_trends['time_horizon'].value_counts()
                st.bar_chart(horizon_counts)

# Footer
st.markdown("---")
st.markdown("**Trends Analysis Dashboard** | Data powered by Supabase")

