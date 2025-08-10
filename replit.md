# Overview

This is a Port Terminal Infrastructure Analyzer built with Streamlit - a comprehensive tool for analyzing and calculating infrastructure requirements for automotive port terminals. The application uses vessel operations as the primary driver for infrastructure sizing, allowing users to input vessel specifications, discharge rates, annual schedules, and cargo mix to calculate accurate throughput-based infrastructure requirements. The system covers vessel operations, fixed buildings, road lanes, trade distribution, storage design, and operational factors, generating detailed calculations for storage requirements, building needs, road infrastructure, and operational metrics with interactive visualizations and export capabilities.

## Recent Updates (August 2025)
- **LLM Integration**: Added OpenAI GPT-4o integration for detailed category definitions and technical explanations
- **Bill of Quantities (BQ) Export**: Implemented comprehensive BQ generation matching industry standards with sections for BERTH, CAPEX, LAND SIDE, and MARINE SIDE infrastructure
- **Enhanced User Interface**: Added contextual help buttons with LLM-powered explanations for each parameter category
- **Professional Export Formats**: Multiple export options including traditional Excel reports, AI-generated Bill of Quantities, and summary reports

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit web application with multi-page navigation
- **UI Structure**: Tabbed interface for parameter input starting with vessel operations as the primary driver, followed by infrastructure categories
- **Visualization**: Plotly integration for interactive charts and graphs including vessel timing analysis, storage distribution, and capacity analysis
- **State Management**: Streamlit session state for maintaining user inputs and calculation results across page navigation

## Backend Architecture
- **Calculation Engine**: Modular `PortCalculations` class that implements vessel-driven algorithms for infrastructure sizing and capacity planning
- **LLM Integration**: `LLMAssistant` class for OpenAI GPT-4o integration providing category definitions, technical explanations, and BQ item generation
- **BQ Generation**: `BQGenerator` class for creating professional Bill of Quantities reports with industry-standard formatting
- **Processing Pipeline**: Vessel operations-driven calculation flow covering annual throughput determination, storage requirements, building requirements, road infrastructure, operational metrics, and total terminal area
- **Data Flow**: Vessel Operations → Annual Throughput → Infrastructure Sizing → Validation → Calculations → Results → Visualization/Export → BQ Generation

## Data Processing
- **Input Handling**: Structured parameter collection across six main categories starting with vessel operations (vessel specs, discharge rates, schedules), followed by infrastructure categories (fixed buildings, road lanes, trade distribution, storage design, operational factors)
- **Validation System**: Comprehensive parameter validation with error checking, cross-validation, and warning systems including vessel operations validation for discharge rates, berth utilization, and turnaround times
- **Calculation Methods**: Vessel-driven algorithms that calculate annual throughput from vessel capacity and schedule, then size infrastructure based on actual operational requirements rather than assumed values

## Export and Reporting
- **Export Formats**: Multiple export options including Excel and summary reports
- **Data Structure**: Organized output with infrastructure components, capacities, and operational metrics
- **Report Generation**: Comprehensive Excel exports with multiple sheets for different analysis aspects

# External Dependencies

## Core Libraries
- **Streamlit**: Web application framework for the user interface
- **Pandas**: Data manipulation and analysis for handling parameter datasets and results
- **NumPy**: Numerical computing for mathematical calculations and array operations
- **Plotly**: Interactive visualization library for charts and graphs (both graph_objects and express modules)

## File Processing
- **OpenPyXL**: Excel file generation and manipulation for export functionality
- **IO**: Built-in Python module for handling byte streams in export operations

## Data Analysis
- **Typing**: Type hints for better code structure and validation
- **Standard Python Libraries**: Core Python functionality for mathematical operations and data processing