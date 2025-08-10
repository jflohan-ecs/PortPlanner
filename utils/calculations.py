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
        Calculate storage area requirements based on vessel operations and trade distribution.
        """
        vessel_ops = self.params['vessel_operations']
        trade_dist = self.params['trade_distribution']
        storage_design = self.params['storage_design']
        operational = self.params['operational_factors']
        
        # Calculate annual throughput based on vessel operations
        annual_throughput = vessel_ops['annual_vessels'] * vessel_ops['vessel_capacity']
        
        # Use mode values for base calculations
        import_ratio = trade_dist['import_split']['mode']
        export_ratio = 1 - import_ratio
        
        # Cargo mix from vessel operations
        cargo_mix_cars = vessel_ops['cargo_mix_cars']
        cargo_mix_hh = 1 - cargo_mix_cars
        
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
        
        # Calculate annual flows based on vessel operations and cargo mix
        car_import_annual = annual_throughput * import_ratio * cargo_mix_cars
        car_export_annual = annual_throughput * export_ratio * cargo_mix_cars
        hh_import_annual = annual_throughput * import_ratio * cargo_mix_hh
        hh_export_annual = annual_throughput * export_ratio * cargo_mix_hh
        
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
            'design_total_capacity': car_import_peak + car_export_peak + hh_import_peak + hh_export_peak + md_capacity,
            'annual_throughput': annual_throughput,
            'car_import_annual': car_import_annual,
            'car_export_annual': car_export_annual,
            'hh_import_annual': hh_import_annual,
            'hh_export_annual': hh_export_annual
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
        Calculate operational performance metrics including vessel operations.
        """
        vessel_ops = self.params['vessel_operations']
        road_params = self.params['road_lanes']
        storage_design = self.params['storage_design']
        
        # Vessel-based throughput calculations
        discharge_rate_cars = vessel_ops['discharge_rate_cars']
        discharge_rate_hh = vessel_ops['discharge_rate_hh']
        loading_rate_cars = vessel_ops['loading_rate_cars']
        loading_rate_hh = vessel_ops['loading_rate_hh']
        cargo_mix_cars = vessel_ops['cargo_mix_cars']
        
        # Calculate weighted discharge and loading rates
        weighted_discharge_rate = (discharge_rate_cars * cargo_mix_cars + 
                                 discharge_rate_hh * (1 - cargo_mix_cars))
        weighted_loading_rate = (loading_rate_cars * cargo_mix_cars + 
                               loading_rate_hh * (1 - cargo_mix_cars))
        
        # Vessel turnaround calculations
        vessel_capacity = vessel_ops['vessel_capacity']
        target_turnaround = vessel_ops['turnaround_time']
        
        # Calculate required discharge/loading time based on capacity
        discharge_time_required = vessel_capacity / weighted_discharge_rate
        loading_time_required = vessel_capacity / weighted_loading_rate
        total_cargo_handling_time = discharge_time_required + loading_time_required
        
        # Peak throughput calculation (traditional method for comparison)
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
        
        # Berth utilization calculations
        annual_vessels = vessel_ops['annual_vessels']
        berth_occupancy_target = vessel_ops['berth_occupancy_target']
        simultaneous_vessels = vessel_ops['simultaneous_vessels']
        
        # Calculate required berth capacity
        total_vessel_time_hours = annual_vessels * target_turnaround
        available_berth_hours = 365 * 24 * simultaneous_vessels * berth_occupancy_target
        berth_utilization_actual = total_vessel_time_hours / (365 * 24 * simultaneous_vessels)
        
        return {
            'peak_hgv_throughput': peak_hgv_throughput,
            'storage_utilization': storage_utilization,
            'working_efficiency': working_hours_per_day / 24 * working_days_per_week / 7,
            'weighted_discharge_rate': weighted_discharge_rate,
            'weighted_loading_rate': weighted_loading_rate,
            'discharge_time_required': discharge_time_required,
            'loading_time_required': loading_time_required,
            'total_cargo_handling_time': total_cargo_handling_time,
            'berth_utilization_actual': berth_utilization_actual,
            'berth_capacity_sufficient': berth_utilization_actual <= berth_occupancy_target,
            'annual_capacity': annual_vessels * vessel_capacity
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
