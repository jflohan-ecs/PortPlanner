import json
import os
from openai import OpenAI
from typing import Dict, List, Any

class LLMAssistant:
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        self.client = OpenAI(api_key=self.api_key)
    
    def get_category_definition(self, category_name: str, context: str = "") -> str:
        """Get detailed definition for a port infrastructure category"""
        prompt = f"""
        As a port infrastructure expert, provide a detailed definition and explanation for the following category in automotive port terminal infrastructure:
        
        Category: {category_name}
        Context: {context}
        
        Please provide:
        1. Clear definition of what this category includes
        2. Key components and sub-elements
        3. Typical specifications or considerations
        4. How it relates to overall port operations
        
        Keep the response concise but comprehensive, suitable for engineers and planners.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # the newest OpenAI model is "gpt-4o" which was released May 13, 2024. do not change this unless explicitly requested by the user
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            content = response.choices[0].message.content
            return content.strip() if content else "No response generated"
        except Exception as e:
            return f"Unable to generate definition: {str(e)}"
    
    def generate_bq_items(self, infrastructure_type: str, calculated_values: Dict) -> List[Dict]:
        """Generate Bill of Quantities items for a specific infrastructure type"""
        prompt = f"""
        As a port infrastructure quantity surveyor, generate detailed Bill of Quantities (BQ) items for:
        
        Infrastructure Type: {infrastructure_type}
        Calculated Values: {json.dumps(calculated_values, indent=2)}
        
        Generate BQ items in the following format for each component:
        {{
            "section": "Section name (e.g., BERTH, CAPEX, LAND SIDE)",
            "cost_category": "Main category",
            "sub_category": "Specific item description",
            "unit": "Unit of measurement (e.g., m², m³, nr, sum)",
            "quantity": "Calculated quantity with 2 decimal places",
            "comments": "Brief technical specification or assumption"
        }}
        
        Focus on:
        - Marine infrastructure (berths, dolphins, platforms)
        - Land infrastructure (pavements, buildings, utilities)
        - Equipment and systems
        - Professional services
        
        Return only valid JSON array of items.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # the newest OpenAI model is "gpt-4o" which was released May 13, 2024. do not change this unless explicitly requested by the user
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=1500,
                temperature=0.2
            )
            
            content = response.choices[0].message.content
            if content:
                result = json.loads(content)
            else:
                result = {"items": []}
            return result.get("items", [])
        except Exception as e:
            # Fallback basic items if LLM fails
            return [{
                "section": "GENERAL",
                "cost_category": infrastructure_type,
                "sub_category": "Infrastructure provision",
                "unit": "sum",
                "quantity": "1.00",
                "comments": f"LLM generation failed: {str(e)}"
            }]
    
    def explain_calculation_method(self, calculation_type: str, parameters: Dict) -> str:
        """Explain how a specific calculation is performed"""
        prompt = f"""
        Explain the calculation methodology for {calculation_type} in port terminal infrastructure analysis.
        
        Parameters used: {json.dumps(parameters, indent=2)}
        
        Provide a clear, technical explanation of:
        1. The calculation approach
        2. Key assumptions
        3. Industry standards or references used
        4. How the parameters influence the result
        
        Keep it concise but technically accurate.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # the newest OpenAI model is "gpt-4o" which was released May 13, 2024. do not change this unless explicitly requested by the user
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.3
            )
            content = response.choices[0].message.content
            return content.strip() if content else "No explanation generated"
        except Exception as e:
            return f"Unable to generate explanation: {str(e)}"