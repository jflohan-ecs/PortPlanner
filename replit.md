# Overview

This is a Port Terminal Infrastructure Analyzer built with Streamlit - a comprehensive tool for analyzing and calculating infrastructure requirements for port facilities. The application allows users to input various terminal parameters across multiple categories (fixed buildings, road lanes, trade distribution, storage design, and operational factors) and generates detailed calculations for storage requirements, building needs, road infrastructure, and operational metrics. The system provides interactive visualizations using Plotly and supports exporting results in multiple formats.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit web application with multi-page navigation
- **UI Structure**: Tabbed interface for parameter input with distinct sections for different infrastructure categories
- **Visualization**: Plotly integration for interactive charts and graphs
- **State Management**: Streamlit session state for maintaining user inputs and calculation results across page navigation

## Backend Architecture
- **Calculation Engine**: Modular `PortCalculations` class that implements professional algorithms for infrastructure sizing and capacity planning
- **Processing Pipeline**: Sequential calculation flow covering storage requirements, building requirements, road infrastructure, operational metrics, and total terminal area
- **Data Flow**: Parameters → Validation → Calculations → Results → Visualization/Export

## Data Processing
- **Input Handling**: Structured parameter collection across five main categories (fixed buildings, road lanes, trade distribution, storage design, operational factors)
- **Validation System**: Comprehensive parameter validation with error checking, cross-validation, and warning systems
- **Calculation Methods**: Specialized algorithms for different infrastructure components with mode-based calculations and ratio analysis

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