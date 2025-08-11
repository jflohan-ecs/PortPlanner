import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import os
from utils.calculations import PortCalculations
from utils.validators import validate_parameters
from utils.export import export_results
from utils.llm_assistant import LLMAssistant
from utils.bq_generator import BQGenerator

def show_category_help(category_name, context=""):
    """Display LLM-generated help for a parameter category"""
    try:
        llm = LLMAssistant()
        with st.spinner(f"Getting detailed information about {category_name}..."):
            definition = llm.get_category_definition(category_name, context)
        st.info(definition)
    except Exception as e:
        st.error(f"Unable to load detailed information: {str(e)}")

def main():
    st.set_page_config(
        page_title="Port Terminal Infrastructure Analyzer",
        page_icon="🚢",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🚢 Port Terminal Infrastructure Analyzer")
    st.markdown("Analyze terminal parameters and calculate infrastructure requirements for port facilities.")
    
    # Initialize session state
    if 'parameters' not in st.session_state:
        st.session_state.parameters = {}
    if 'results' not in st.session_state:
        st.session_state.results = None
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    
    # Initialize page state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Parameter Input"
    
    # Navigation buttons
    if st.sidebar.button("📋 Parameter Input", use_container_width=True):
        st.session_state.current_page = "Parameter Input"
    
    if st.sidebar.button("📊 Results & Analysis", use_container_width=True):
        st.session_state.current_page = "Results & Analysis"
    
    if st.sidebar.button("📤 Export Results", use_container_width=True):
        st.session_state.current_page = "Export Results"
    
    page = st.session_state.current_page
    
    if page == "Parameter Input":
        parameter_input_page()
    elif page == "Results & Analysis":
        results_analysis_page()
    elif page == "Export Results":
        export_page()

def parameter_input_page():
    st.header("Terminal Parameters Input")
    
    # Create tabs for different parameter categories
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Vessel Operations",
        "Fixed Buildings", 
        "Road Lanes", 
        "Trade Distribution", 
        "Storage Design", 
        "Operational Factors"
    ])
    
    with tab1:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Vessel Operations & Capacity")
        with col_help:
            if st.button("ℹ️ Get Help", key="vessel_help", help="Get detailed explanation of vessel operations"):
                show_category_help("Vessel Operations", "automotive port terminal vessel specifications, capacity planning, and throughput calculations")
        
        st.write("**Primary Vessel Specifications**")
        col1, col2 = st.columns(2)
        
        with col1:
            vessel_capacity = st.number_input("Vessel Capacity (units)", min_value=100, value=6000, step=100, help="Total vehicle capacity per vessel")
            vessel_loa = st.number_input("Length Overall (m)", min_value=50, value=200, step=5, help="Vessel length overall")
            vessel_beam = st.number_input("Beam (m)", min_value=10, value=32, step=1, help="Vessel beam width")
            vessel_draft = st.number_input("Draft (m)", min_value=5.0, value=9.5, step=0.1, help="Vessel draft")
        
        with col2:
            discharge_rate_cars = st.number_input("Car Discharge Rate (units/hour)", min_value=50, value=300, step=10, help="Cars discharged per hour")
            discharge_rate_hh = st.number_input("HH Discharge Rate (units/hour)", min_value=10, value=80, step=5, help="Heavy haulers discharged per hour")
            loading_rate_cars = st.number_input("Car Loading Rate (units/hour)", min_value=50, value=250, step=10, help="Cars loaded per hour")
            loading_rate_hh = st.number_input("HH Loading Rate (units/hour)", min_value=10, value=70, step=5, help="Heavy haulers loaded per hour")
        
        st.write("**Annual Vessel Schedule**")
        col1, col2 = st.columns(2)
        
        with col1:
            annual_vessels = st.number_input("Annual Vessel Calls", min_value=12, value=52, step=1, help="Number of vessel calls per year")
            peak_vessels_per_month = st.number_input("Peak Vessels per Month", min_value=1, value=6, step=1, help="Maximum vessels in peak month")
            berth_occupancy_target = st.number_input("Berth Occupancy Target (%)", min_value=50, max_value=95, value=75, step=5, help="Target berth utilization") / 100
        
        with col2:
            turnaround_time = st.number_input("Target Turnaround Time (hours)", min_value=12, value=48, step=2, help="Target vessel turnaround time")
            simultaneous_vessels = st.number_input("Simultaneous Vessels", min_value=1, value=2, step=1, help="Number of vessels that can be handled simultaneously")
            cargo_mix_cars = st.number_input("Cargo Mix - Cars (%)", min_value=50, max_value=95, value=80, step=5, help="Percentage of cargo that is cars vs heavy haulers") / 100
        
        # Store vessel operations parameters
        st.session_state.parameters['vessel_operations'] = {
            'vessel_capacity': vessel_capacity,
            'vessel_loa': vessel_loa,
            'vessel_beam': vessel_beam,
            'vessel_draft': vessel_draft,
            'discharge_rate_cars': discharge_rate_cars,
            'discharge_rate_hh': discharge_rate_hh,
            'loading_rate_cars': loading_rate_cars,
            'loading_rate_hh': loading_rate_hh,
            'annual_vessels': annual_vessels,
            'peak_vessels_per_month': peak_vessels_per_month,
            'berth_occupancy_target': berth_occupancy_target,
            'turnaround_time': turnaround_time,
            'simultaneous_vessels': simultaneous_vessels,
            'cargo_mix_cars': cargo_mix_cars
        }
    
    with tab2:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Fixed Building Areas (ha)")
        with col_help:
            if st.button("ℹ️ Get Help", key="buildings_help", help="Get detailed explanation of fixed buildings"):
                show_category_help("Fixed Building Areas", "port terminal building requirements including VPC, CPC, administrative facilities, and operational buildings")
        col1, col2 = st.columns(2)
        
        with col1:
            vpc = st.number_input("VPC", min_value=0.0, value=1.5, step=0.1, help="Vehicle Processing Center")
            cpc = st.number_input("CPC", min_value=0.0, value=1.0, step=0.1, help="Container Processing Center")
            admin = st.number_input("Admin", min_value=0.0, value=1.0, step=0.1, help="Administrative buildings")
            stevedores = st.number_input("Stevedores", min_value=0.0, value=0.6, step=0.1, help="Stevedore facilities")
            washdown = st.number_input("Washdown", min_value=0.0, value=0.2, step=0.1, help="Vehicle washdown area")
        
        with col2:
            project_cargo = st.number_input("Project Cargo", min_value=0.0, value=0.5, step=0.1, help="Project cargo handling area")
            truck_park = st.number_input("Truck Park", min_value=0.0, value=1.0, step=0.1, help="Truck parking area")
            fumigation = st.number_input("Fumigation", min_value=0.0, value=0.3, step=0.1, help="Fumigation facilities")
            central_reception = st.number_input("Central Reception Area", min_value=0.0, value=0.2, step=0.1, help="Central reception area")
            gatehouse = st.number_input("Gatehouse", min_value=0.0, value=0.2, step=0.1, help="Gate facilities")
        
        # Store fixed buildings parameters
        st.session_state.parameters['fixed_buildings'] = {
            'vpc': vpc, 'cpc': cpc, 'admin': admin, 'stevedores': stevedores,
            'washdown': washdown, 'project_cargo': project_cargo, 'truck_park': truck_park,
            'fumigation': fumigation, 'central_reception': central_reception, 'gatehouse': gatehouse
        }
    
    with tab3:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Road Lanes Configuration")
        with col_help:
            if st.button("ℹ️ Get Help", key="roads_help", help="Get detailed explanation of road infrastructure"):
                show_category_help("Road Lanes Configuration", "terminal internal road network, HGV circulation, traffic management, and lane design for automotive terminals")
        col1, col2 = st.columns(2)
        
        with col1:
            hgv_turnaround_time = st.number_input("HGV Turnaround Time (hours)", min_value=0.1, value=2.0, step=0.1)
            working_days = st.number_input("Working Days", min_value=1, value=6, step=1)
            working_hours = st.number_input("Working Hours", min_value=1, value=24, step=1)
            peaking_factor = st.number_input("Peaking Factor", min_value=1.0, value=2.5, step=0.1)
        
        with col2:
            cars_per_hgv = st.number_input("Cars per HGV", min_value=1, value=8, step=1)
            hh_per_hgv = st.number_input("HH per HGV", min_value=1, value=2, step=1)
            hgv_bay_area = st.number_input("HGV Bay Area (m²)", min_value=50, value=100, step=10)
            car_dwell_time = st.number_input("Car Dwell (hours)", min_value=1, value=6, step=1)
        
        # Additional lane parameters
        lanes_per_bay_car = st.number_input("Lanes per Bay Car", min_value=1, value=2, step=1)
        lane_length = st.number_input("Lane Length (m)", min_value=10, value=40, step=5)
        lane_width = st.number_input("Lane Width (m)", min_value=2, value=3, step=1)
        circulation_allowance = st.number_input("Circulation Allowance (%)", min_value=0, value=35, step=5) / 100
        
        # Store road lanes parameters
        st.session_state.parameters['road_lanes'] = {
            'hgv_turnaround_time': hgv_turnaround_time, 'working_days': working_days,
            'working_hours': working_hours, 'peaking_factor': peaking_factor,
            'cars_per_hgv': cars_per_hgv, 'hh_per_hgv': hh_per_hgv,
            'hgv_bay_area': hgv_bay_area, 'car_dwell_time': car_dwell_time,
            'lanes_per_bay_car': lanes_per_bay_car, 'lane_length': lane_length,
            'lane_width': lane_width, 'circulation_allowance': circulation_allowance
        }
    
    with tab4:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Trade Distribution Parameters")
        with col_help:
            if st.button("ℹ️ Get Help", key="trade_help", help="Get detailed explanation of trade distribution"):
                show_category_help("Trade Distribution", "import/export split ratios, vehicle dwell times, and cargo flow patterns in automotive terminals")
        
        # Import/Export split
        st.write("**Import/Export Split**")
        col1, col2, col3 = st.columns(3)
        with col1:
            import_split_min = st.number_input("Import Split Min", min_value=0.0, max_value=1.0, value=0.65, step=0.01)
        with col2:
            import_split_mode = st.number_input("Import Split Mode", min_value=0.0, max_value=1.0, value=0.80, step=0.01)
        with col3:
            import_split_max = st.number_input("Import Split Max", min_value=0.0, max_value=1.0, value=0.80, step=0.01)
        
        # Dwell Time parameters
        st.write("**Dwell Time (days) - Car Import**")
        col1, col2, col3 = st.columns(3)
        with col1:
            car_dwell_import_min = st.number_input("Car Import Min", min_value=1, value=35, step=1)
        with col2:
            car_dwell_import_mode = st.number_input("Car Import Mode", min_value=1, value=38, step=1)
        with col3:
            car_dwell_import_max = st.number_input("Car Import Max", min_value=1, value=55, step=1)
        
        st.write("**Dwell Time (days) - Car Export**")
        col1, col2, col3 = st.columns(3)
        with col1:
            car_dwell_export_min = st.number_input("Car Export Min", min_value=1, value=10, step=1)
        with col2:
            car_dwell_export_mode = st.number_input("Car Export Mode", min_value=1, value=16, step=1)
        with col3:
            car_dwell_export_max = st.number_input("Car Export Max", min_value=1, value=22, step=1)
        
        st.write("**Dwell Time (days) - HH Import**")
        col1, col2, col3 = st.columns(3)
        with col1:
            hh_dwell_import_min = st.number_input("HH Import Min", min_value=1, value=10, step=1)
        with col2:
            hh_dwell_import_mode = st.number_input("HH Import Mode", min_value=1, value=15, step=1)
        with col3:
            hh_dwell_import_max = st.number_input("HH Import Max", min_value=1, value=20, step=1)
        
        st.write("**Dwell Time (days) - HH Export**")
        col1, col2, col3 = st.columns(3)
        with col1:
            hh_dwell_export_min = st.number_input("HH Export Min", min_value=1, value=7, step=1)
        with col2:
            hh_dwell_export_mode = st.number_input("HH Export Mode", min_value=1, value=12, step=1)
        with col3:
            hh_dwell_export_max = st.number_input("HH Export Max", min_value=1, value=20, step=1)
        
        # Store trade distribution parameters
        st.session_state.parameters['trade_distribution'] = {
            'import_split': {'min': import_split_min, 'mode': import_split_mode, 'max': import_split_max},
            'car_dwell_import': {'min': car_dwell_import_min, 'mode': car_dwell_import_mode, 'max': car_dwell_import_max},
            'car_dwell_export': {'min': car_dwell_export_min, 'mode': car_dwell_export_mode, 'max': car_dwell_export_max},
            'hh_dwell_import': {'min': hh_dwell_import_min, 'mode': hh_dwell_import_mode, 'max': hh_dwell_import_max},
            'hh_dwell_export': {'min': hh_dwell_export_min, 'mode': hh_dwell_export_mode, 'max': hh_dwell_export_max}
        }
    
    with tab5:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Storage Design Parameters")
        with col_help:
            if st.button("ℹ️ Get Help", key="storage_help", help="Get detailed explanation of storage design"):
                show_category_help("Storage Design", "vehicle storage density parameters, peak factors, and space utilization for automotive terminals")
        
        # Storage density
        st.write("**Storage Density (units per ha)**")
        col1, col2 = st.columns(2)
        with col1:
            storage_density_import_car_min = st.number_input("Import Car Min", min_value=100, value=450, step=10)
            storage_density_import_car_max = st.number_input("Import Car Max", min_value=100, value=530, step=10)
            hh_density = st.number_input("HH Density", min_value=100, value=250, step=10)
        
        with col2:
            storage_density_export_car_min = st.number_input("Export Car Min", min_value=100, value=530, step=10)
            storage_density_export_car_max = st.number_input("Export Car Max", min_value=100, value=610, step=10)
        
        # Peak factor
        peak_factor = st.number_input("Peak Factor", min_value=0.1, value=0.8, step=0.1)
        
        # Store storage design parameters
        st.session_state.parameters['storage_design'] = {
            'storage_density_import_car': {'min': storage_density_import_car_min, 'max': storage_density_import_car_max},
            'storage_density_export_car': {'min': storage_density_export_car_min, 'max': storage_density_export_car_max},
            'hh_density': hh_density,
            'peak_factor': peak_factor
        }
    
    with tab6:
        col_title, col_help = st.columns([4, 1])
        with col_title:
            st.subheader("Operational Factors")
        with col_help:
            if st.button("ℹ️ Get Help", key="operations_help", help="Get detailed explanation of operational factors"):
                show_category_help("Operational Factors", "multi-deck storage, operational efficiency factors, and terminal performance parameters")
        
        # Multi-deck parameters
        st.write("**Multi-deck Storage**")
        col1, col2 = st.columns(2)
        with col1:
            md_number_storeys = st.number_input("Number of Storeys", min_value=1, value=6, step=1)
            md_reduction_factor = st.number_input("Reduction Factor", min_value=0.1, value=0.1, step=0.1)
            md_area = st.number_input("MD Area (ha)", min_value=0.1, value=2.6, step=0.1)
        
        with col2:
            md_circulation = st.number_input("MD Circulation (%)", min_value=0, value=10, step=1) / 100
        
        # Store operational factors
        st.session_state.parameters['operational_factors'] = {
            'md_number_storeys': md_number_storeys,
            'md_reduction_factor': md_reduction_factor,
            'md_area': md_area,
            'md_circulation': md_circulation
        }
    
    # Validation and calculation trigger
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("Calculate Infrastructure Requirements", type="primary", use_container_width=True):
            # Validate parameters
            validation_result = validate_parameters(st.session_state.parameters)
            
            if validation_result['valid']:
                # Perform calculations
                calculator = PortCalculations(st.session_state.parameters)
                st.session_state.results = calculator.calculate_all()
                st.success("✅ Calculations completed successfully!")
                st.info("Navigate to 'Results & Analysis' to view the infrastructure requirements.")
            else:
                st.error("❌ Parameter validation failed:")
                for error in validation_result['errors']:
                    st.error(f"• {error}")

def results_analysis_page():
    st.header("Infrastructure Requirements Analysis")
    
    if st.session_state.results is None:
        st.warning("⚠️ No results available. Please complete parameter input and calculations first.")
        return
    
    results = st.session_state.results
    
    # Summary metrics
    st.subheader("📊 Infrastructure Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Storage Area",
            f"{results['total_storage_area']:.1f} ha",
            help="Total area required for vehicle storage"
        )
    
    with col2:
        st.metric(
            "Fixed Buildings Area",
            f"{results['total_fixed_buildings']:.1f} ha",
            help="Total area for all fixed building infrastructure"
        )
    
    with col3:
        st.metric(
            "Road Infrastructure",
            f"{results['total_road_area']:.1f} ha",
            help="Total area for roads and circulation"
        )
    
    with col4:
        st.metric(
            "Total Terminal Area",
            f"{results['total_terminal_area']:.1f} ha",
            help="Complete terminal infrastructure requirement"
        )
    
    # Detailed breakdown
    st.subheader("🏗️ Detailed Infrastructure Breakdown")
    
    # Create tabs for different result categories
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Vessel Operations",
        "Storage Analysis",
        "Building Requirements", 
        "Traffic Analysis",
        "Visualizations"
    ])
    
    with tab1:
        st.write("**Vessel Operations Analysis**")
        
        # Display annual throughput based on vessel operations
        vessel_ops = st.session_state.parameters['vessel_operations']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Annual Throughput", f"{results['annual_throughput']:,} units", help="Total annual capacity based on vessel calls and capacity")
            st.metric("Vessel Capacity", f"{vessel_ops['vessel_capacity']:,} units", help="Individual vessel capacity")
            st.metric("Annual Vessel Calls", f"{vessel_ops['annual_vessels']}", help="Number of vessel calls per year")
            st.metric("Berth Utilization", f"{results['berth_utilization_actual']:.1%}", help="Actual berth utilization based on schedule")
        
        with col2:
            st.metric("Discharge Rate (Weighted)", f"{results['weighted_discharge_rate']:.0f} units/hour", help="Weighted average discharge rate")
            st.metric("Loading Rate (Weighted)", f"{results['weighted_loading_rate']:.0f} units/hour", help="Weighted average loading rate")
            st.metric("Total Cargo Handling Time", f"{results['total_cargo_handling_time']:.1f} hours", help="Time required for discharge and loading per vessel")
            
            # Berth capacity indicator
            if results['berth_capacity_sufficient']:
                st.success("✅ Berth capacity is sufficient")
            else:
                st.error("❌ Berth capacity may be insufficient")
        
        # Vessel operations breakdown
        st.write("**Annual Flow Breakdown**")
        flow_data = {
            'Flow Type': ['Car Import', 'Car Export', 'HH Import', 'HH Export'],
            'Annual Volume (units)': [
                results['car_import_annual'],
                results['car_export_annual'],
                results['hh_import_annual'],
                results['hh_export_annual']
            ],
            'Percentage': [
                f"{(results['car_import_annual']/results['annual_throughput']*100):.1f}%",
                f"{(results['car_export_annual']/results['annual_throughput']*100):.1f}%",
                f"{(results['hh_import_annual']/results['annual_throughput']*100):.1f}%",
                f"{(results['hh_export_annual']/results['annual_throughput']*100):.1f}%"
            ]
        }
        
        flow_df = pd.DataFrame(flow_data)
        st.dataframe(flow_df, use_container_width=True)
        
        # Vessel timing analysis
        fig_vessel_timing = px.bar(
            x=['Discharge Time', 'Loading Time', 'Target Turnaround'],
            y=[results['discharge_time_required'], results['loading_time_required'], vessel_ops['turnaround_time']],
            title="Vessel Timing Analysis (Hours)",
            labels={'x': 'Operation', 'y': 'Hours'},
            color=['Actual', 'Actual', 'Target']
        )
        st.plotly_chart(fig_vessel_timing, use_container_width=True)
    
    with tab2:
        st.write("**Storage Area Requirements**")
        
        storage_data = {
            'Storage Type': ['Car Import', 'Car Export', 'HH Import', 'HH Export', 'Multi-deck Storage'],
            'Area (ha)': [
                results['car_import_storage'],
                results['car_export_storage'], 
                results['hh_import_storage'],
                results['hh_export_storage'],
                results['md_effective_area']
            ],
            'Capacity (units)': [
                results['car_import_capacity'],
                results['car_export_capacity'],
                results['hh_import_capacity'], 
                results['hh_export_capacity'],
                results['md_capacity']
            ]
        }
        
        storage_df = pd.DataFrame(storage_data)
        st.dataframe(storage_df, use_container_width=True)
        
        # Storage utilization chart
        fig_storage = px.pie(
            storage_df, 
            values='Area (ha)', 
            names='Storage Type',
            title="Storage Area Distribution"
        )
        st.plotly_chart(fig_storage, use_container_width=True)
    
    with tab3:
        st.write("**Fixed Building Areas**")
        
        buildings = st.session_state.parameters['fixed_buildings']
        building_data = {
            'Building Type': list(buildings.keys()),
            'Area (ha)': list(buildings.values())
        }
        
        building_df = pd.DataFrame(building_data)
        building_df['Building Type'] = building_df['Building Type'].str.replace('_', ' ').str.title()
        st.dataframe(building_df, use_container_width=True)
        
        # Building area chart
        fig_buildings = px.bar(
            building_df,
            x='Building Type',
            y='Area (ha)',
            title="Fixed Building Area Requirements"
        )
        fig_buildings.update_layout(xaxis_tickangle=45)
        st.plotly_chart(fig_buildings, use_container_width=True)
    
    with tab4:
        st.write("**Traffic and Operational Analysis**")
        
        traffic_metrics = {
            'Metric': [
                'Peak HGV Throughput (units/hour)',
                'Average Dwell Time - Import (days)',
                'Average Dwell Time - Export (days)',
                'Storage Utilization Factor',
                'Circulation Efficiency (%)'
            ],
            'Value': [
                f"{results['peak_hgv_throughput']:.0f}",
                f"{results['avg_dwell_import']:.1f}",
                f"{results['avg_dwell_export']:.1f}",
                f"{results['storage_utilization']:.2f}",
                f"{results['circulation_efficiency']*100:.1f}%"
            ]
        }
        
        traffic_df = pd.DataFrame(traffic_metrics)
        st.dataframe(traffic_df, use_container_width=True, hide_index=True)
    
    with tab5:
        st.write("**Infrastructure Visualization**")
        
        # Terminal area breakdown chart
        area_breakdown = {
            'Component': ['Storage Areas', 'Fixed Buildings', 'Roads & Circulation', 'Reserve/Buffer'],
            'Area (ha)': [
                results['total_storage_area'],
                results['total_fixed_buildings'],
                results['total_road_area'],
                results['total_terminal_area'] * 0.1  # 10% buffer
            ]
        }
        
        area_df = pd.DataFrame(area_breakdown)
        
        fig_breakdown = px.treemap(
            area_df,
            values='Area (ha)',
            names='Component',
            title="Terminal Area Allocation"
        )
        st.plotly_chart(fig_breakdown, use_container_width=True)
        
        # Capacity vs Requirements chart
        capacity_data = {
            'Category': ['Import Storage', 'Export Storage', 'Total Capacity'],
            'Required (units)': [
                results['car_import_capacity'] + results['hh_import_capacity'],
                results['car_export_capacity'] + results['hh_export_capacity'],
                results['total_capacity']
            ],
            'Design Capacity (units)': [
                results['design_import_capacity'],
                results['design_export_capacity'], 
                results['design_total_capacity']
            ]
        }
        
        capacity_df = pd.DataFrame(capacity_data)
        
        fig_capacity = px.bar(
            capacity_df,
            x='Category',
            y=['Required (units)', 'Design Capacity (units)'],
            title="Storage Capacity Analysis",
            barmode='group'
        )
        st.plotly_chart(fig_capacity, use_container_width=True)

def export_page():
    st.header("Export Analysis Results")
    
    if st.session_state.results is None:
        st.warning("⚠️ No results available to export. Please complete calculations first.")
        return
    
    st.write("Export your infrastructure analysis results in various formats:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export to Excel", type="primary", use_container_width=True):
            excel_data = export_results(st.session_state.parameters, st.session_state.results, format='excel')
            st.download_button(
                label="Download Excel Report",
                data=excel_data,
                file_name=f"port_infrastructure_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    with col2:
        if st.button("📋 Export Bill of Quantities", type="primary", use_container_width=True):
            try:
                bq_generator = BQGenerator()
                with st.spinner("Generating Bill of Quantities with LLM assistance..."):
                    bq_df = bq_generator.generate_bq_from_results(st.session_state.results)
                    bq_excel = bq_generator.export_to_excel(bq_df)
                
                st.download_button(
                    label="Download BQ Report",
                    data=bq_excel.getvalue(),
                    file_name=f"port_infrastructure_BQ_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                
                # Show BQ preview
                st.subheader("📋 Bill of Quantities Preview")
                st.dataframe(bq_df.head(10), use_container_width=True)
                
            except Exception as e:
                st.error(f"Error generating Bill of Quantities: {str(e)}")
    
    with col3:
        if st.button("📄 Export Summary Report", type="secondary", use_container_width=True):
            summary_data = export_results(st.session_state.parameters, st.session_state.results, format='summary')
            st.download_button(
                label="Download Summary Report",
                data=summary_data,
                file_name=f"port_summary_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    # Download complete application
    st.subheader("📦 Download Complete Application")
    
    if os.path.exists("port_infrastructure_analyzer.zip"):
        with open("port_infrastructure_analyzer.zip", "rb") as zip_file:
            st.download_button(
                label="🔽 Download Complete App (ZIP)",
                data=zip_file.read(),
                file_name="port_infrastructure_analyzer.zip",
                mime="application/zip",
                type="primary",
                use_container_width=True
            )
    
    # Preview of export data
    st.subheader("📋 Export Preview")
    
    if st.session_state.results:
        # Create preview dataframe
        preview_data = {
            'Parameter Category': [
                'Total Terminal Area',
                'Storage Area', 
                'Fixed Buildings',
                'Road Infrastructure',
                'Total Capacity',
                'Peak Throughput'
            ],
            'Value': [
                f"{st.session_state.results['total_terminal_area']:.1f} ha",
                f"{st.session_state.results['total_storage_area']:.1f} ha",
                f"{st.session_state.results['total_fixed_buildings']:.1f} ha", 
                f"{st.session_state.results['total_road_area']:.1f} ha",
                f"{st.session_state.results['total_capacity']:.0f} units",
                f"{st.session_state.results['peak_hgv_throughput']:.0f} units/hour"
            ],
            'Description': [
                'Complete terminal infrastructure requirement',
                'Vehicle storage areas (cars + heavy haulers)',
                'Administrative and operational buildings',
                'Internal roads and circulation areas',
                'Total vehicle storage capacity',
                'Maximum hourly processing capacity'
            ]
        }
        
        preview_df = pd.DataFrame(preview_data)
        st.dataframe(preview_df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
