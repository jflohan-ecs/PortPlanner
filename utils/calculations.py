import numpy as np
import pandas as pd
from typing import Dict, Any

class PortCalculations:
    """
    Port terminal infrastructure calculation engine.
    Implements professional algorithms for infrastructure sizing and capacity planning.
    """
    
    def __init__(self, parameters: Dict[str, Any]):
        self.params = parameters
        
    def calculate_all(self) -> Dict[str, float]:
        """
        Perform all infrastructure calculations and return comprehensive results.
        """
        results = {}
        
        # Calculate storage requirements
        storage_results = self._calculate_storage_requirements()
        results.update(storage_results)
        
        # Calculate building requirements
        building_results = self._calculate_building_requirements()
        results.update(building_results)
        
        # Calculate road infrastructure
        road_results = self._calculate_road_infrastructure()
        results.update(road_results)
        
        # Calculate operational metrics
        operational_results = self._calculate_operational_metrics()
        results.update(operational_results)
        
        # Calculate total terminal area
        results['total_terminal_area'] = self._calculate_total_terminal_area(results)
        
        return results
    
    def _calculate_storage_requirements(self) -> Dict[str, float]:
        """
        Calculate storage area requirements based on trade distribution and dwell times.
        """
        trade_dist = self.params['trade_distribution']
        storage_design = self.params['storage_design']
        operational = self.params['operational_factors']
        
        # Use mode values for base calculations
        import_ratio = trade_dist['import_split']['mode']
        export_ratio = 1 - import_ratio
        
        # Average dwell times (using mode values)
        car_dwell_import = trade_dist['car_dwell_import']['mode']
        car_dwell_export = trade_dist['car_dwell_export']['mode'] 
        hh_dwell_import = trade_dist['hh_dwell_import']['mode']
        hh_dwell_export = trade_dist['hh_dwell_export']['mode']
        
        # Storage densities (using average of min/max)
        car_import_density = (storage_design['storage_density_import_car']['min'] + 
                             storage_design['storage_density_import_car']['max']) / 2
        car_export_density = (storage_design['storage_density_export_car']['min'] + 
                             storage_design['storage_density_export_car']['max']) / 2
        hh_density = storage_design['hh_density']
        
        # Peak factor application
        peak_factor = storage_design['peak_factor']
        
        # Assume annual throughput of 100,000 units for base calculation
        # In practice, this would be an input parameter
        annual_throughput = 100000
        
        # Calculate annual flows
        car_import_annual = annual_throughput * import_ratio * 0.8  # 80% cars
        car_export_annual = annual_throughput * export_ratio * 0.8
        hh_import_annual = annual_throughput * import_ratio * 0.2   # 20% heavy haulers
        hh_export_annual = annual_throughput * export_ratio * 0.2
        
        # Calculate peak storage requirements (accounting for dwell time and peak factor)
        car_import_peak = (car_import_annual * car_dwell_import / 365) * peak_factor
        car_export_peak = (car_export_annual * car_dwell_export / 365) * peak_factor
        hh_import_peak = (hh_import_annual * hh_dwell_import / 365) * peak_factor
        hh_export_peak = (hh_export_annual * hh_dwell_export / 365) * peak_factor
        
        # Calculate storage areas
        car_import_area = car_import_peak / car_import_density
        car_export_area = car_export_peak / car_export_density
        hh_import_area = hh_import_peak / hh_density
        hh_export_area = hh_export_peak / hh_density
        
        # Multi-deck storage calculations
        md_area = operational['md_area']
        md_storeys = operational['md_number_storeys']
        md_reduction = operational['md_reduction_factor']
        md_circulation = operational['md_circulation']
        
        # Effective multi-deck area (accounting for circulation and efficiency)
        md_effective_area = md_area * (1 - md_circulation)
        md_capacity = md_effective_area * car_import_density * md_storeys * (1 - md_reduction)
        
        return {
            'car_import_storage': car_import_area,
            'car_export_storage': car_export_area,
            'hh_import_storage': hh_import_area,
            'hh_export_storage': hh_export_area,
            'car_import_capacity': car_import_peak,
            'car_export_capacity': car_export_peak,
            'hh_import_capacity': hh_import_peak,
            'hh_export_capacity': hh_export_peak,
            'md_effective_area': md_effective_area,
            'md_capacity': md_capacity,
            'total_storage_area': car_import_area + car_export_area + hh_import_area + hh_export_area + md_area,
            'avg_dwell_import': (car_dwell_import + hh_dwell_import) / 2,
            'avg_dwell_export': (car_dwell_export + hh_dwell_export) / 2,
            'total_capacity': car_import_peak + car_export_peak + hh_import_peak + hh_export_peak,
            'design_import_capacity': car_import_peak + hh_import_peak + md_capacity * 0.5,
            'design_export_capacity': car_export_peak + hh_export_peak + md_capacity * 0.5,
            'design_total_capacity': car_import_peak + car_export_peak + hh_import_peak + hh_export_peak + md_capacity
        }
    
    def _calculate_building_requirements(self) -> Dict[str, float]:
        """
        Calculate fixed building area requirements.
        """
        buildings = self.params['fixed_buildings']
        
        total_buildings = sum(buildings.values())
        
        return {
            'total_fixed_buildings': total_buildings,
            'building_breakdown': buildings
        }
    
    def _calculate_road_infrastructure(self) -> Dict[str, float]:
        """
        Calculate road and circulation infrastructure requirements.
        """
        road_params = self.params['road_lanes']
        
        # Calculate lane requirements
        lane_area_per_unit = road_params['lane_length'] * road_params['lane_width'] / 10000  # Convert to ha
        circulation_factor = 1 + road_params['circulation_allowance']
        
        # HGV bay calculations
        hgv_bay_area_ha = road_params['hgv_bay_area'] / 10000  # Convert to ha
        
        # Estimate total road area based on terminal size and circulation requirements
        # This is a simplified calculation - in practice would be more complex
        estimated_road_area = (
            lane_area_per_unit * road_params['lanes_per_bay_car'] * 50 +  # Base lane area
            hgv_bay_area_ha * 20 +  # HGV bays
            2.0  # Additional circulation roads
        ) * circulation_factor
        
        return {
            'total_road_area': estimated_road_area,
            'lane_area_per_unit': lane_area_per_unit,
            'circulation_efficiency': 1 / circulation_factor
        }
    
    def _calculate_operational_metrics(self) -> Dict[str, float]:
        """
        Calculate operational performance metrics.
        """
        road_params = self.params['road_lanes']
        storage_design = self.params['storage_design']
        
        # Peak throughput calculation
        working_hours_per_day = road_params['working_hours']
        working_days_per_week = road_params['working_days']
        cars_per_hgv = road_params['cars_per_hgv']
        peaking_factor = road_params['peaking_factor']
        turnaround_time = road_params['hgv_turnaround_time']
        
        # Calculate peak HGV throughput
        hgvs_per_hour = 1 / turnaround_time
        peak_hgv_throughput = hgvs_per_hour * cars_per_hgv * peaking_factor
        
        # Storage utilization factor
        peak_factor = storage_design['peak_factor']
        storage_utilization = 1 / peak_factor  # Inverse relationship
        
        return {
            'peak_hgv_throughput': peak_hgv_throughput,
            'storage_utilization': storage_utilization,
            'working_efficiency': working_hours_per_day / 24 * working_days_per_week / 7
        }
    
    def _calculate_total_terminal_area(self, results: Dict[str, float]) -> float:
        """
        Calculate total terminal area including all infrastructure and buffers.
        """
        storage_area = results['total_storage_area']
        buildings_area = results['total_fixed_buildings']
        roads_area = results['total_road_area']
        
        # Add 15% buffer for utilities, landscaping, and future expansion
        buffer_factor = 1.15
        
        total_area = (storage_area + buildings_area + roads_area) * buffer_factor
        
        return total_area
