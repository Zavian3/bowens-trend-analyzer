# Trends Analysis Dashboard for Mr. Bowens

A comprehensive Streamlit web interface for managing and analyzing trends data from Supabase.

## Features

### Core Functionality (V1)

1. **Rich Table Display**
   - Overview of all trends in table format
   - Clickable rows with detailed side panels
   - Real-time data from Supabase

2. **Advanced Filtering System**
   - Filter by Sector/Department
   - Filter by Impact Level
   - Filter by Time Horizon
   - Filter by Status (approved, pending, rejected)

3. **Trend Detail Side Panel**
   - Complete trend information display
   - Impact barometer visualization
   - Source and confidence information
   - Review and approval workflow

4. **Skill Gap Visualizer**
   - Interactive radar chart (spider web)
   - Blue line: Current curriculum skills
   - Red line: Skills demanded by trend
   - Visual gap identification

5. **Data Transparency**
   - Visible reasoning behind each trend
   - Source grounding for information validation
   - Review notes and history

6. **Human-in-the-loop Validation**
   - Approve/reject trends
   - Add review notes
   - Track reviewer information
   - Update kernpunten status

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit application:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Navigation

The dashboard has four main pages accessible from the sidebar:

### 1. Trends Overview
- View all trends in a filterable table
- Select individual trends for detailed analysis
- Review and approve/reject trends
- View skill gap visualizations
- Update trend status with notes

### 2. Kernpunten
- View all kernpunten records
- Filter by sector
- View detailed information for each kernpunt
- Update trends creation status
- View MBO levels and metadata

### 3. Departments
- View all departments
- See branch information
- Check active/inactive status
- View department details

### 4. Analytics
- Overview metrics and statistics
- Distribution charts for trends
- Department-wise analysis
- Status and impact distributions

## Key Features Explained

### Filtering
Use the filter dropdowns at the top of the Trends Overview page to narrow down trends by:
- Department/Sector
- Impact Level (High, Medium, Low)
- Time Horizon (Short-term, Medium-term, Long-term)
- Status (Approved, Pending, Rejected)

### Trend Review Process
1. Select a trend from the dropdown
2. Review all details including impact, sources, and consequences
3. View the skill gap radar chart if available
4. Enter your name as reviewer
5. Select the appropriate status
6. Add review notes
7. Click "Update Trend Status"

### Skill Gap Visualizer
The radar chart shows:
- **Blue Line**: Current skills in the curriculum
- **Red Line**: Skills required by the trend
- **Gap**: The space between lines shows what needs to be addressed

### Data Refresh
Click the "Refresh Data" button in the sidebar to reload all data from Supabase.

## Database Structure

The application connects to three Supabase tables:

1. **trends** - Contains trend analysis data
2. **kernpunten** - Contains core points by department
3. **departments** - Contains department information

## Security Note

The Supabase credentials are embedded in the application. For production use, consider using environment variables or a secure configuration file.

## Support

For issues or questions, please contact the development team.

