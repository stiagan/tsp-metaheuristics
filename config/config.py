import json
from enum import Enum
from pathlib import Path

BASE_SEED = 23

INSTANCES_DIR = Path('config/instances')
ALGORITHMS_DIR = Path('config/algorithms')

class AlgorithmType(Enum):
    ACO = "ACO"
    SA = "SA"

ALGORITHM_REQUIRED_FIELDS = {
    AlgorithmType.ACO: ['num_ants', 'alpha', 'beta', 'rho', 'max_iterations', 'local_search', 'local_search_policy'],
    AlgorithmType.SA: ['initial_temperature', 'cooling_rate', 'iters_per_temp', 'min_temperature', 'local_search'],
}

def load_instance(filepath):
    """
    Load TSP instance from JSON file.
    Returns dict with keys: name, dimension, metric, coordinates
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    validate_instance(data)
    return data

def load_algorithm_params(filepath):
    """
    Load algorithm parameters from JSON file.
    Returns dict with algorithm-specific parameters.
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    validate_algorithm_params(data)
    return data

def validate_instance(data):
    """Check if instance JSON has required fields and valid structure."""
    required = ['name', 'dimension', 'metric', 'coordinates']
    
    for field in required:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    
    if data['metric'] != 'euclidean_2d':
        raise ValueError(f"Unsupported metric: {data['metric']}")
    
    if len(data['coordinates']) != data['dimension']:
        raise ValueError(
            f"Coordinate count ({len(data['coordinates'])}) "
            f"does not match dimension ({data['dimension']})"
        )
    
    for i, coord in enumerate(data['coordinates']):
        if not isinstance(coord, list) or len(coord) != 2:
            raise ValueError(f"Invalid coordinate format at index {i}")

def validate_algorithm_params(data):
    """Check if algorithm JSON has required fields and validate optional fields."""
    if 'algorithm' not in data:
        raise ValueError("Missing 'algorithm' field")
    
    algo_str = data['algorithm']
    
    try:
        algo_type = AlgorithmType(algo_str)
    except ValueError:
        valid_types = [t.value for t in AlgorithmType]
        raise ValueError(f"Unknown algorithm type: {algo_str}. Valid types: {valid_types}")
    
    # Check required fields
    required = ALGORITHM_REQUIRED_FIELDS[algo_type]
    for field in required:
        if field not in data:
            raise ValueError(f"{algo_type.value} missing required field: {field}")
    
    # Validate optional fields
    if algo_type == AlgorithmType.ACO:
        if 'local_search_policy' in data:
            valid_policies = ['all_ants', 'iteration_best', 'global_best']
            if data['local_search_policy'] not in valid_policies:
                raise ValueError(
                    f"Invalid local_search_policy for ACO: {data['local_search_policy']}. "
                    f"Valid options: {valid_policies}"
                )
    
    # Validate local_search is boolean for both algorithms
    if 'local_search' in data and not isinstance(data['local_search'], bool):
        raise ValueError(f"{algo_type.value}: local_search must be boolean (true/false)")
