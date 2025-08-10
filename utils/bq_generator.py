import pandas as pd
from typing import Dict, List, Any
from .llm_assistant import LLMAssistant
import io

class BQGenerator:
    def __init__(self):
        self.llm = LLMAssistant()
        self.bq_structure = {
            "BERTH": {
                "Site Preparation and Demolitions": ["Clearance, Strip, Demolitions", "HH Plant / Land", "Terminal Buildings, Warehouse"],
                "Rear Abutment and Banksheet": ["Cost Plan, Option 3, Berth 6 &", "Landside, MONOPILE"],
                "Quayside Crane/Rock": [""],
                "Dredging": [""],
                "Utilities": [""],
                "Method Related Charges": [""],
                "Dredging": [""],
                "Preliminaries": ["Inflation Adjusted to 2025 based on Q3 VIKING", "Cost Plan, Option 3, Berth 6 &"],
                "Marine Service Operations": ["Landside, MONOPILE"],
                "Approach Jetty": [""],
                "Dolphin": [""],
                "Marine Piling - Attendant Plant & Equip": [""],
                "Approach Ferry / Pier / Bridge & Pontoons": [""],
                "Additional Marine Related Attendant Charges": [""]
            },
            "CAPEX": {
                "ABP Costs": ["Project Management, Governance", "Devex & Capex Allowance", "Devex & Capex Allowance"],
                "Professional Fees": ["Inc Above", "Inc Above"],
                "Legal and Admin Fees": ["Inc Above", "Inc Above"],
                "Risk Allowance": ["Inc Below", ""],
                "Contingency": ["Inc Below", ""]
            },
            "LAND SIDE": {
                "Site Preparation and Demolitions": ["Terminal Buildings, Warehouse", "Fence height/type assumptions"],
                "Rear Abutment and Banksheet": [""],
                "Structures and Buildings": ["Based on standard industrial building types"],
                "Utilities and Services": ["Service corridors assumed"],
                "Security and Fencing": [""],
                "Secondary Options": [""],
                "Plant Maintenance / Environmental Works": [""]
            },
            "MARINE SIDE": {
                "Dredging": [""],
                "Capital Dredging": ["Berth 6 & Only"],
                "Berth 6": [""],
                "Site Preparation and Demolitions": ["Inflation Adjusted to 2025 based on Q3 VIKING"],
                "Rear Abutment and Banksheet": ["Cost Plan, Option 3, Berth 6 &"],
                "Quayside Crane/Rock": ["Landside, MONOPILE"],
                "Crane Rail and Dolphins": [""],
                "Ship To Shore Platform": [""],
                "Pile Caps / Dolphins Monopile": [""],
                "Linkspan Between Dolphins": [""],
                "Finger Pier": [""],
                "Approach Jetty Position": [""],
                "Linkspan Bridge": [""]
            }
        }
    
    def generate_bq_from_results(self, results: Dict[str, Any]) -> pd.DataFrame:
        """Generate a comprehensive Bill of Quantities from calculation results"""
        bq_items = []
        
        # Generate items for each major infrastructure component
        for category, data in results.items():
            if isinstance(data, dict) and any(isinstance(v, (int, float)) for v in data.values()):
                llm_items = self.llm.generate_bq_items(category, data)
                bq_items.extend(llm_items)
        
        # Convert to DataFrame
        if not bq_items:
            # Create basic structure if LLM fails
            bq_items = self._create_fallback_bq(results)
        
        df = pd.DataFrame(bq_items)
        
        # Ensure all required columns exist
        required_columns = [
            'Section', 'Cost Category', 'Sub-Category', 'Unit', 
            'Quantity (est £/unit)', 'Total Cost (£)', 'Comments/Assumptions',
            'LP (%)', 'MP (%)', 'HP (%)', 'LP (£)', 'MP (£)', 'HP (£)'
        ]
        
        for col in required_columns:
            if col not in df.columns:
                if col in ['LP (%)', 'MP (%)', 'HP (%)']:
                    df[col] = '-20%' if 'LP' in col else '0%' if 'MP' in col else '+40%'
                elif col in ['LP (£)', 'MP (£)', 'HP (£)']:
                    df[col] = 0.0
                elif col == 'Total Cost (£)':
                    df[col] = 0.0
                else:
                    df[col] = ''
        
        # Reorder columns to match BQ format
        df_reordered = df.reindex(columns=required_columns, fill_value='')
        
        return df_reordered
    
    def _create_fallback_bq(self, results: Dict[str, Any]) -> List[Dict]:
        """Create basic BQ structure if LLM generation fails"""
        items = []
        
        # Extract key infrastructure components from results
        if 'storage' in results:
            storage = results['storage']
            items.append({
                'Section': 'LAND SIDE',
                'Cost Category': 'Storage Areas',
                'Sub-Category': 'Car Storage Area',
                'Unit': 'm²',
                'Quantity (est £/unit)': f"{storage.get('car_storage_area', 0):.2f}",
                'Total Cost (£)': 0,
                'Comments/Assumptions': 'Based on vessel-driven throughput analysis',
                'LP (%)': '-20%',
                'MP (%)': '0%',
                'HP (%)': '+40%',
                'LP (£)': 0,
                'MP (£)': 0,
                'HP (£)': 0
            })
        
        if 'buildings' in results:
            buildings = results['buildings']
            items.append({
                'Section': 'LAND SIDE',
                'Cost Category': 'Structures and Buildings',
                'Sub-Category': 'Terminal Buildings',
                'Unit': 'm²',
                'Quantity (est £/unit)': f"{buildings.get('total_building_area', 0):.2f}",
                'Total Cost (£)': 0,
                'Comments/Assumptions': 'Terminal facilities based on throughput',
                'LP (%)': '-20%',
                'MP (%)': '0%',
                'HP (%)': '+40%',
                'LP (£)': 0,
                'MP (£)': 0,
                'HP (£)': 0
            })
        
        if 'road_infrastructure' in results:
            road = results['road_infrastructure']
            items.append({
                'Section': 'LAND SIDE',
                'Cost Category': 'Road Infrastructure',
                'Sub-Category': 'Internal Road Network',
                'Unit': 'm²',
                'Quantity (est £/unit)': f"{road.get('total_road_area', 0):.2f}",
                'Total Cost (£)': 0,
                'Comments/Assumptions': 'Based on HGV movements and circulation',
                'LP (%)': '-20%',
                'MP (%)': '0%',
                'HP (%)': '+40%',
                'LP (£)': 0,
                'MP (£)': 0,
                'HP (£)': 0
            })
        
        return items
    
    def export_to_excel(self, bq_df: pd.DataFrame, filename: str = "Port_Infrastructure_BQ.xlsx") -> io.BytesIO:
        """Export BQ to Excel format matching the provided template"""
        output = io.BytesIO()
        
        # Type ignore for BytesIO compatibility with ExcelWriter
        with pd.ExcelWriter(output, engine='openpyxl') as writer:  # type: ignore
            # Main BQ sheet
            bq_df.to_excel(writer, sheet_name='Bill of Quantities', index=False)
            
            # Summary sheet with totals
            summary_data = {
                'Category': bq_df['Section'].unique(),
                'Total Quantity': [bq_df[bq_df['Section'] == cat]['Total Cost (£)'].sum() 
                                 for cat in bq_df['Section'].unique()],
                'LP Total': [bq_df[bq_df['Section'] == cat]['LP (£)'].sum() 
                           for cat in bq_df['Section'].unique()],
                'MP Total': [bq_df[bq_df['Section'] == cat]['MP (£)'].sum() 
                           for cat in bq_df['Section'].unique()],
                'HP Total': [bq_df[bq_df['Section'] == cat]['HP (£)'].sum() 
                           for cat in bq_df['Section'].unique()]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Format the Excel file
            workbook = writer.book
            worksheet = writer.sheets['Bill of Quantities']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        return output