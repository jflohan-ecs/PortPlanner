import pandas as pd
import io
from typing import Dict, Any

def export_results(parameters: Dict[str, Any], results: Dict[str, float], format: str = 'excel') -> bytes:
    """
    Export analysis results in specified format.
    
    Args:
        parameters: Input parameters used for analysis
        results: Calculated results
        format: Export format ('excel' or 'summary')
    
    Returns:
        Bytes data for download
    """
    
    if format == 'excel':
        return _export_to_excel(parameters, results)
    elif format == 'summary':
        return _export_summary_report(parameters, results)
    else:
        raise ValueError(f"Unsupported export format: {format}")

def _export_to_excel(parameters: Dict[str, Any], results: Dict[str, float]) -> bytes:
    """
    Export comprehensive results to Excel format.
    """
    
    # Create Excel writer object
    output = io.BytesIO()
    
    # Create temporary file approach for compatibility
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
        tmp_path = tmp_file.name
    
    with pd.ExcelWriter(tmp_path, engine='openpyxl') as writer:
        
        # Summary sheet
        summary_data = {
            'Infrastructure Component': [
                'Total Terminal Area',
                'Storage Area',
                'Fixed Buildings Area', 
                'Road Infrastructure Area',
                'Multi-deck Storage Area',
                'Total Storage Capacity',
                'Import Storage Capacity',
                'Export Storage Capacity',
                'Peak HGV Throughput',
                'Average Import Dwell Time',
                'Average Export Dwell Time',
                'Storage Utilization Factor'
            ],
            'Value': [
                f"{results['total_terminal_area']:.2f}",
                f"{results['total_storage_area']:.2f}",
                f"{results['total_fixed_buildings']:.2f}",
                f"{results['total_road_area']:.2f}",
                f"{results['md_effective_area']:.2f}",
                f"{results['total_capacity']:.0f}",
                f"{results['design_import_capacity']:.0f}",
                f"{results['design_export_capacity']:.0f}",
                f"{results['peak_hgv_throughput']:.0f}",
                f"{results['avg_dwell_import']:.1f}",
                f"{results['avg_dwell_export']:.1f}",
                f"{results['storage_utilization']:.3f}"
            ],
            'Unit': [
                'hectares',
                'hectares',
                'hectares',
                'hectares', 
                'hectares',
                'units',
                'units',
                'units',
                'units/hour',
                'days',
                'days',
                'ratio'
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Storage breakdown sheet
        storage_data = {
            'Storage Type': [
                'Car Import Storage',
                'Car Export Storage', 
                'HH Import Storage',
                'HH Export Storage',
                'Multi-deck Storage'
            ],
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
        storage_df.to_excel(writer, sheet_name='Storage Analysis', index=False)
        
        # Fixed buildings sheet
        buildings_data = []
        for building, area in parameters['fixed_buildings'].items():
            buildings_data.append({
                'Building Type': building.replace('_', ' ').title(),
                'Area (ha)': area
            })
        
        buildings_df = pd.DataFrame(buildings_data)
        buildings_df.to_excel(writer, sheet_name='Fixed Buildings', index=False)
        
        # Parameters sheet - Input parameters used
        params_data = []
        
        # Flatten parameters for export
        for category, params in parameters.items():
            if isinstance(params, dict):
                for param, value in params.items():
                    if isinstance(value, dict):
                        for sub_param, sub_value in value.items():
                            params_data.append({
                                'Category': category,
                                'Parameter': f"{param}.{sub_param}",
                                'Value': sub_value
                            })
                    else:
                        params_data.append({
                            'Category': category,
                            'Parameter': param,
                            'Value': value
                        })
        
        params_df = pd.DataFrame(params_data)
        params_df.to_excel(writer, sheet_name='Input Parameters', index=False)
        
        # Calculations sheet - Show key calculation steps
        calc_data = {
            'Calculation Step': [
                'Annual Throughput (assumed)',
                'Import Ratio (mode)',
                'Export Ratio',
                'Car Import Annual Flow',
                'Car Export Annual Flow', 
                'HH Import Annual Flow',
                'HH Export Annual Flow',
                'Peak Storage Factor',
                'Car Import Peak Storage',
                'Car Export Peak Storage',
                'HH Import Peak Storage',
                'HH Export Peak Storage'
            ],
            'Formula/Logic': [
                'Base assumption for calculations',
                'From trade distribution parameters',
                '1 - Import Ratio',
                'Annual × Import Ratio × 0.8',
                'Annual × Export Ratio × 0.8',
                'Annual × Import Ratio × 0.2',
                'Annual × Export Ratio × 0.2',
                'Peak Factor from storage design',
                '(Annual Flow × Dwell Days / 365) × Peak Factor',
                '(Annual Flow × Dwell Days / 365) × Peak Factor',
                '(Annual Flow × Dwell Days / 365) × Peak Factor',
                '(Annual Flow × Dwell Days / 365) × Peak Factor'
            ],
            'Value': [
                '100,000 units',
                f"{parameters['trade_distribution']['import_split']['mode']:.2f}",
                f"{1 - parameters['trade_distribution']['import_split']['mode']:.2f}",
                f"{100000 * parameters['trade_distribution']['import_split']['mode'] * 0.8:.0f} units",
                f"{100000 * (1 - parameters['trade_distribution']['import_split']['mode']) * 0.8:.0f} units",
                f"{100000 * parameters['trade_distribution']['import_split']['mode'] * 0.2:.0f} units", 
                f"{100000 * (1 - parameters['trade_distribution']['import_split']['mode']) * 0.2:.0f} units",
                f"{parameters['storage_design']['peak_factor']:.2f}",
                f"{results['car_import_capacity']:.0f} units",
                f"{results['car_export_capacity']:.0f} units",
                f"{results['hh_import_capacity']:.0f} units",
                f"{results['hh_export_capacity']:.0f} units"
            ]
        }
        
        calc_df = pd.DataFrame(calc_data)
        calc_df.to_excel(writer, sheet_name='Calculations', index=False)
    
    # Read the temporary file and return bytes
    with open(tmp_path, 'rb') as f:
        content = f.read()
    
    # Clean up temporary file
    os.unlink(tmp_path)
    
    return content

def _export_summary_report(parameters: Dict[str, Any], results: Dict[str, float]) -> bytes:
    """
    Export summary report in text format.
    """
    
    report = []
    report.append("PORT TERMINAL INFRASTRUCTURE ANALYSIS REPORT")
    report.append("=" * 50)
    report.append("")
    
    # Executive Summary
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 20)
    report.append(f"Total Terminal Area Required: {results['total_terminal_area']:.1f} hectares")
    report.append(f"Total Storage Capacity: {results['total_capacity']:.0f} units")
    report.append(f"Peak Processing Capacity: {results['peak_hgv_throughput']:.0f} units/hour")
    report.append("")
    
    # Infrastructure Breakdown
    report.append("INFRASTRUCTURE BREAKDOWN")
    report.append("-" * 25)
    report.append(f"Storage Areas: {results['total_storage_area']:.1f} ha")
    report.append(f"  - Car Import Storage: {results['car_import_storage']:.1f} ha")
    report.append(f"  - Car Export Storage: {results['car_export_storage']:.1f} ha")
    report.append(f"  - HH Import Storage: {results['hh_import_storage']:.1f} ha")
    report.append(f"  - HH Export Storage: {results['hh_export_storage']:.1f} ha")
    report.append(f"  - Multi-deck Storage: {results['md_effective_area']:.1f} ha")
    report.append("")
    
    report.append(f"Fixed Buildings: {results['total_fixed_buildings']:.1f} ha")
    for building, area in parameters['fixed_buildings'].items():
        report.append(f"  - {building.replace('_', ' ').title()}: {area:.1f} ha")
    report.append("")
    
    report.append(f"Road Infrastructure: {results['total_road_area']:.1f} ha")
    report.append("")
    
    # Capacity Analysis
    report.append("CAPACITY ANALYSIS")
    report.append("-" * 17)
    report.append(f"Import Storage Capacity: {results['design_import_capacity']:.0f} units")
    report.append(f"Export Storage Capacity: {results['design_export_capacity']:.0f} units")
    report.append(f"Multi-deck Storage Capacity: {results['md_capacity']:.0f} units")
    report.append("")
    
    # Operational Metrics
    report.append("OPERATIONAL METRICS")
    report.append("-" * 19)
    report.append(f"Average Import Dwell Time: {results['avg_dwell_import']:.1f} days")
    report.append(f"Average Export Dwell Time: {results['avg_dwell_export']:.1f} days")
    report.append(f"Storage Utilization Factor: {results['storage_utilization']:.2f}")
    report.append(f"Circulation Efficiency: {results['circulation_efficiency']:.2f}")
    report.append("")
    
    # Key Parameters Used
    report.append("KEY PARAMETERS USED")
    report.append("-" * 19)
    trade_dist = parameters['trade_distribution']
    storage_design = parameters['storage_design']
    
    report.append(f"Import/Export Split (mode): {trade_dist['import_split']['mode']:.2f}")
    report.append(f"Peak Factor: {storage_design['peak_factor']:.2f}")
    report.append(f"Car Import Dwell (mode): {trade_dist['car_dwell_import']['mode']} days")
    report.append(f"Car Export Dwell (mode): {trade_dist['car_dwell_export']['mode']} days")
    
    car_import_density_avg = (storage_design['storage_density_import_car']['min'] + 
                             storage_design['storage_density_import_car']['max']) / 2
    car_export_density_avg = (storage_design['storage_density_export_car']['min'] + 
                             storage_design['storage_density_export_car']['max']) / 2
    
    report.append(f"Car Import Density (avg): {car_import_density_avg:.0f} units/ha")
    report.append(f"Car Export Density (avg): {car_export_density_avg:.0f} units/ha")
    report.append(f"HH Density: {storage_design['hh_density']:.0f} units/ha")
    report.append("")
    
    # Disclaimer
    report.append("DISCLAIMER")
    report.append("-" * 10)
    report.append("This analysis is based on the input parameters provided and standard")
    report.append("industry calculations. Actual requirements may vary based on specific")
    report.append("operational conditions, regulatory requirements, and site constraints.")
    report.append("Professional engineering review is recommended before implementation.")
    
    return "\n".join(report).encode('utf-8')
