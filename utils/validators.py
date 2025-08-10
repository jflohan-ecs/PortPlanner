from typing import Dict, Any, List, Tuple

def validate_parameters(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Comprehensive validation of all port terminal parameters.
    Returns validation results with detailed error messages.
    """
    
    errors = []
    warnings = []
    
    # Check if all required parameter categories are present
    required_categories = [
        'vessel_operations', 'fixed_buildings', 'road_lanes', 'trade_distribution', 
        'storage_design', 'operational_factors'
    ]
    
    for category in required_categories:
        if category not in parameters:
            errors.append(f"Missing parameter category: {category}")
            continue
            
        # Validate each category
        if category == 'vessel_operations':
            errors.extend(_validate_vessel_operations(parameters[category]))
        elif category == 'fixed_buildings':
            errors.extend(_validate_fixed_buildings(parameters[category]))
        elif category == 'road_lanes':
            errors.extend(_validate_road_lanes(parameters[category]))
        elif category == 'trade_distribution':
            errors.extend(_validate_trade_distribution(parameters[category]))
        elif category == 'storage_design':
            errors.extend(_validate_storage_design(parameters[category]))
        elif category == 'operational_factors':
            errors.extend(_validate_operational_factors(parameters[category]))
    
    # Cross-validation checks
    if len(errors) == 0:  # Only do cross-validation if individual validations pass
        cross_errors = _validate_cross_parameters(parameters)
        errors.extend(cross_errors)
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }

def _validate_vessel_operations(vessel_ops: Dict[str, Any]) -> List[str]:
    """Validate vessel operations parameters."""
    errors = []
    
    # Required parameters with their validation rules
    validations = {
        'vessel_capacity': (100, 15000, "Vessel capacity must be between 100 and 15,000 units"),
        'vessel_loa': (50, 400, "Vessel length overall must be between 50 and 400 meters"),
        'vessel_beam': (10, 60, "Vessel beam must be between 10 and 60 meters"),
        'vessel_draft': (5.0, 15.0, "Vessel draft must be between 5.0 and 15.0 meters"),
        'discharge_rate_cars': (50, 1000, "Car discharge rate must be between 50 and 1,000 units/hour"),
        'discharge_rate_hh': (10, 200, "HH discharge rate must be between 10 and 200 units/hour"),
        'loading_rate_cars': (50, 1000, "Car loading rate must be between 50 and 1,000 units/hour"),
        'loading_rate_hh': (10, 200, "HH loading rate must be between 10 and 200 units/hour"),
        'annual_vessels': (12, 500, "Annual vessels must be between 12 and 500 calls per year"),
        'peak_vessels_per_month': (1, 50, "Peak vessels per month must be between 1 and 50"),
        'berth_occupancy_target': (0.3, 0.95, "Berth occupancy target must be between 30% and 95%"),
        'turnaround_time': (12, 120, "Turnaround time must be between 12 and 120 hours"),
        'simultaneous_vessels': (1, 10, "Simultaneous vessels must be between 1 and 10"),
        'cargo_mix_cars': (0.5, 0.95, "Cargo mix cars must be between 50% and 95%")
    }
    
    for param, (min_val, max_val, error_msg) in validations.items():
        if param not in vessel_ops:
            errors.append(f"Missing vessel operations parameter: {param}")
        elif not (min_val <= vessel_ops[param] <= max_val):
            errors.append(error_msg)
    
    # Additional cross-validation for vessel operations
    if 'discharge_rate_cars' in vessel_ops and 'loading_rate_cars' in vessel_ops:
        if vessel_ops['loading_rate_cars'] > vessel_ops['discharge_rate_cars'] * 1.2:
            errors.append("Loading rate significantly higher than discharge rate - please verify")
    
    if 'vessel_capacity' in vessel_ops and 'discharge_rate_cars' in vessel_ops:
        discharge_time = vessel_ops['vessel_capacity'] / vessel_ops['discharge_rate_cars']
        if discharge_time > 48:  # More than 48 hours to discharge
            errors.append("Discharge time exceeds 48 hours - consider increasing discharge rate")
    
    return errors

def _validate_fixed_buildings(buildings: Dict[str, float]) -> List[str]:
    """Validate fixed building parameters."""
    errors = []
    
    required_buildings = [
        'vpc', 'cpc', 'admin', 'stevedores', 'washdown',
        'project_cargo', 'truck_park', 'fumigation', 
        'central_reception', 'gatehouse'
    ]
    
    for building in required_buildings:
        if building not in buildings:
            errors.append(f"Missing fixed building parameter: {building}")
        elif buildings[building] < 0:
            errors.append(f"Fixed building area cannot be negative: {building}")
        elif buildings[building] > 50:  # Reasonable upper limit
            errors.append(f"Fixed building area seems too large (>{50}ha): {building}")
    
    # Check total building area is reasonable
    if buildings and sum(buildings.values()) > 100:
        errors.append("Total fixed building area exceeds reasonable limit (100ha)")
    
    return errors

def _validate_road_lanes(road_params: Dict[str, Any]) -> List[str]:
    """Validate road lane parameters."""
    errors = []
    
    # Required parameters with their validation rules
    validations = {
        'hgv_turnaround_time': (0.1, 24, "HGV turnaround time must be between 0.1 and 24 hours"),
        'working_days': (1, 7, "Working days must be between 1 and 7"),
        'working_hours': (1, 24, "Working hours must be between 1 and 24"),
        'peaking_factor': (1.0, 10.0, "Peaking factor must be between 1.0 and 10.0"),
        'cars_per_hgv': (1, 50, "Cars per HGV must be between 1 and 50"),
        'hh_per_hgv': (1, 10, "HH per HGV must be between 1 and 10"),
        'hgv_bay_area': (50, 1000, "HGV bay area must be between 50 and 1000 m²"),
        'car_dwell_time': (1, 48, "Car dwell time must be between 1 and 48 hours"),
        'lanes_per_bay_car': (1, 10, "Lanes per bay car must be between 1 and 10"),
        'lane_length': (10, 100, "Lane length must be between 10 and 100 meters"),
        'lane_width': (2, 10, "Lane width must be between 2 and 10 meters"),
        'circulation_allowance': (0, 1, "Circulation allowance must be between 0 and 100%")
    }
    
    for param, (min_val, max_val, error_msg) in validations.items():
        if param not in road_params:
            errors.append(f"Missing road parameter: {param}")
        elif not (min_val <= road_params[param] <= max_val):
            errors.append(error_msg)
    
    return errors

def _validate_trade_distribution(trade_params: Dict[str, Any]) -> List[str]:
    """Validate trade distribution parameters."""
    errors = []
    
    # Validate import/export split
    if 'import_split' in trade_params:
        split = trade_params['import_split']
        for key in ['min', 'mode', 'max']:
            if key not in split:
                errors.append(f"Missing import split parameter: {key}")
            elif not (0 <= split[key] <= 1):
                errors.append(f"Import split {key} must be between 0 and 1")
        
        # Check logical ordering
        if all(key in split for key in ['min', 'mode', 'max']):
            if not (split['min'] <= split['mode'] <= split['max']):
                errors.append("Import split values must satisfy: min ≤ mode ≤ max")
    
    # Validate dwell times
    dwell_categories = ['car_dwell_import', 'car_dwell_export', 'hh_dwell_import', 'hh_dwell_export']
    
    for category in dwell_categories:
        if category in trade_params:
            dwell = trade_params[category]
            for key in ['min', 'mode', 'max']:
                if key not in dwell:
                    errors.append(f"Missing dwell time parameter: {category}.{key}")
                elif not (1 <= dwell[key] <= 365):
                    errors.append(f"Dwell time {category}.{key} must be between 1 and 365 days")
            
            # Check logical ordering
            if all(key in dwell for key in ['min', 'mode', 'max']):
                if not (dwell['min'] <= dwell['mode'] <= dwell['max']):
                    errors.append(f"Dwell time values for {category} must satisfy: min ≤ mode ≤ max")
    
    return errors

def _validate_storage_design(storage_params: Dict[str, Any]) -> List[str]:
    """Validate storage design parameters."""
    errors = []
    
    # Validate storage densities
    if 'storage_density_import_car' in storage_params:
        import_car = storage_params['storage_density_import_car']
        for key in ['min', 'max']:
            if key not in import_car:
                errors.append(f"Missing import car density parameter: {key}")
            elif not (100 <= import_car[key] <= 2000):
                errors.append(f"Import car density {key} must be between 100 and 2000 units/ha")
        
        if 'min' in import_car and 'max' in import_car:
            if import_car['min'] > import_car['max']:
                errors.append("Import car density min cannot exceed max")
    
    if 'storage_density_export_car' in storage_params:
        export_car = storage_params['storage_density_export_car']
        for key in ['min', 'max']:
            if key not in export_car:
                errors.append(f"Missing export car density parameter: {key}")
            elif not (100 <= export_car[key] <= 2000):
                errors.append(f"Export car density {key} must be between 100 and 2000 units/ha")
        
        if 'min' in export_car and 'max' in export_car:
            if export_car['min'] > export_car['max']:
                errors.append("Export car density min cannot exceed max")
    
    # Validate HH density
    if 'hh_density' in storage_params:
        if not (50 <= storage_params['hh_density'] <= 1000):
            errors.append("HH density must be between 50 and 1000 units/ha")
    
    # Validate peak factor
    if 'peak_factor' in storage_params:
        if not (0.1 <= storage_params['peak_factor'] <= 2.0):
            errors.append("Peak factor must be between 0.1 and 2.0")
    
    return errors

def _validate_operational_factors(operational_params: Dict[str, Any]) -> List[str]:
    """Validate operational factors."""
    errors = []
    
    validations = {
        'md_number_storeys': (1, 20, "Number of storeys must be between 1 and 20"),
        'md_reduction_factor': (0, 1, "Reduction factor must be between 0 and 1"),
        'md_area': (0.1, 50, "MD area must be between 0.1 and 50 ha"),
        'md_circulation': (0, 0.5, "MD circulation must be between 0 and 50%")
    }
    
    for param, (min_val, max_val, error_msg) in validations.items():
        if param not in operational_params:
            errors.append(f"Missing operational parameter: {param}")
        elif not (min_val <= operational_params[param] <= max_val):
            errors.append(error_msg)
    
    return errors

def _validate_cross_parameters(parameters: Dict[str, Any]) -> List[str]:
    """Perform cross-parameter validation checks."""
    errors = []
    
    # Example cross-validations
    try:
        # Check if total infrastructure is reasonable
        total_buildings = sum(parameters['fixed_buildings'].values())
        md_area = parameters['operational_factors']['md_area']
        
        if total_buildings + md_area > 200:  # Reasonable upper limit
            errors.append("Total infrastructure area seems excessive (>200ha)")
        
        # Check dwell time consistency
        trade_dist = parameters['trade_distribution']
        car_import_mode = trade_dist['car_dwell_import']['mode']
        car_export_mode = trade_dist['car_dwell_export']['mode']
        
        if car_export_mode > car_import_mode * 2:
            errors.append("Export dwell time significantly higher than import - please verify")
        
        # Check storage density consistency
        storage = parameters['storage_design']
        import_avg = (storage['storage_density_import_car']['min'] + 
                     storage['storage_density_import_car']['max']) / 2
        export_avg = (storage['storage_density_export_car']['min'] + 
                     storage['storage_density_export_car']['max']) / 2
        
        if abs(import_avg - export_avg) > 200:
            errors.append("Large difference between import and export storage densities - please verify")
    
    except KeyError as e:
        errors.append(f"Cross-validation failed due to missing parameter: {e}")
    
    return errors
