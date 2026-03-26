import sys
import time
import json
import random
import hashlib
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from multiprocessing import Pool, cpu_count
from typing import List, Dict, Tuple, Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from experiments import calculate_statistics, generate_all_plots
from solver import TSPInstance, AntColonyOptimization, SimulatedAnnealing, nearest_neighbour_tour
from config import load_instance, load_algorithm_params, AlgorithmType, ALGORITHMS_DIR, INSTANCES_DIR, BASE_SEED

def run_single_run_worker(args: Tuple) -> Tuple:
    """
    Worker for single run.
    """
    instance_file, algorithm_file, run_idx, results_dir = args
    
    instance_path = INSTANCES_DIR / instance_file
    algorithm_path = ALGORITHMS_DIR / algorithm_file
    
    instance_data = load_instance(instance_path)
    instance = TSPInstance.from_json(instance_data)
    
    algo_params = load_algorithm_params(algorithm_path)
    algo_type = AlgorithmType(algo_params['algorithm'])
    config_name = Path(algorithm_file).stem
    
    seed = make_seed(BASE_SEED, instance.name, algo_type.value, run_idx)
    random.seed(seed)
    np.random.seed(seed)
    
    run_start = time.time()
    
    if algo_type == AlgorithmType.ACO:
        solver = AntColonyOptimization(instance, algo_params)
    elif algo_type == AlgorithmType.SA:
        solver = SimulatedAnnealing(instance, algo_params)
    else:
        raise ValueError(f"Unknown algorithm type: {algo_type.value}")
    
    tour, length, stats = solver.solve()
    run_time = time.time() - run_start
    
    result_file = results_dir / f"{instance.name}_{algo_type.value}_{config_name}_run{run_idx+1}.json"
    with open(result_file, 'w') as f:
        json.dump({
            'instance': instance.name,
            'algorithm': algo_type.value,
            'config': config_name,
            'run': run_idx + 1,
            'seed': seed,
            'tour': tour,
            'length': length,
            'stats': stats
        }, f, indent=2)
    
    return (instance.name, instance_data['dimension'], algo_type.value, config_name, length, run_time)

def make_seed(base_seed: int, instance_name: str, algorithm: str, run_idx: int) -> int:
    """Generate deterministic seed from parameters using SHA256."""
    key = f"{base_seed}:{instance_name}:{algorithm}:{run_idx}"
    digest = hashlib.sha256(key.encode()).hexdigest()
    return int(digest[:8], 16)

def get_timestamp():
    """Generate timestamp string for run identification."""
    return datetime.now().strftime('%Y%m%d_%H%M%S')

def setup_results_directory(timestamp: str) -> Path:
    """Create timestamped results directory."""
    results_dir = Path('results') / timestamp
    results_dir.mkdir(parents=True, exist_ok=True)
    return results_dir

def resolve_instance_path(filename: str) -> Path:
    """Resolve instance filename to full path."""
    if not filename.endswith('.json'):
        filename += '.json'
    
    path = INSTANCES_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Instance file not found: {path}")
    
    return path

def resolve_algorithm_path(filename: str) -> Path:
    """Resolve algorithm filename to full path."""
    if not filename.endswith('.json'):
        filename += '.json'
    
    path = ALGORITHMS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Algorithm file not found: {path}")
    
    return path

def run_single_experiment(instance_file: str, algorithm_file: str, num_runs: int, 
                         results_dir: Path, parallel: bool = False) -> Dict:
    """
    Run single instance + algorithm combination.
    """
    instance_path = resolve_instance_path(instance_file)
    algorithm_path = resolve_algorithm_path(algorithm_file)
    
    instance_file = instance_path.name
    algorithm_file = algorithm_path.name
    
    tasks = [
        (instance_file, algorithm_file, run_idx, results_dir)
        for run_idx in range(num_runs)
    ]
    
    if parallel and num_runs > 1:
        with Pool(processes=min(num_runs, cpu_count())) as pool:
            results = pool.map(run_single_run_worker, tasks)
    else:
        results = [run_single_run_worker(task) for task in tasks]
    
    inst_name, dimension, algo, config, _, _ = results[0]
    lengths = [r[4] for r in results]
    times = [r[5] for r in results]
    
    summary = {
        'instance': inst_name,
        'dimension': dimension,
        'algorithm': algo,
        'config': config,
        'num_runs': num_runs,
        'best_length': min(lengths),
        'avg_length': sum(lengths) / len(lengths),
        'worst_length': max(lengths),
        'total_time': sum(times),
        'avg_time_per_run': sum(times) / num_runs
    }
    
    print(f"\nRunning {algo} ({config}) on {inst_name} ({num_runs} runs)...")
    print(f"  Best: {min(lengths):.2f}")
    print(f"  Avg:  {sum(lengths) / len(lengths):.2f}")
    print(f"  Times: {', '.join(f'{t:.2f}s' for t in times)}")
    
    return summary

def run_baseline(instance_file: str, results_dir: Path) -> Dict:
    """Run nearest neighbour baseline for comparison."""
    instance_path = resolve_instance_path(instance_file)
    instance_data = load_instance(instance_path)
    instance = TSPInstance.from_json(instance_data)
    
    tour = nearest_neighbour_tour(instance)
    length = instance.tour_length(tour)
    
    result_file = results_dir / f"{instance.name}_NN_baseline.json"
    
    output = {
        'instance': instance.name,
        'algorithm': 'NN',
        'tour': tour,
        'length': length
    }
    
    with open(result_file, 'w') as f:
        json.dump(output, f, indent=2)
    
    return {
        'instance': instance.name,
        'dimension': instance_data['dimension'],
        'algorithm': 'NN',
        'length': length
    }

def run_batch_experiments(num_runs: int, results_dir: Path, 
                         filter_instances: str = None, 
                         filter_algorithms: str = None,
                         filter_size: int = None,
                         parallel: bool = True) -> List[Dict]:
    """
    Run all combinations of instances and algorithms.
    Uses multiprocessing to parallelise each experiment.
    """
    instance_files = sorted(INSTANCES_DIR.glob('*.json'))
    instance_files = [f.name for f in instance_files if not f.name.endswith('.example')]
    
    algorithm_files = sorted(ALGORITHMS_DIR.glob('*.json'))
    algorithm_files = [f.name for f in algorithm_files if not f.name.endswith('.example')]
    
    if filter_instances:
        instance_files = [f for f in instance_files if filter_instances in f]
    
    if filter_algorithms:
        algorithm_files = [f for f in algorithm_files if filter_algorithms.lower() in f.lower()]
    
    if filter_size:
        filtered = []
        for f in instance_files:
            data = load_instance(INSTANCES_DIR / f)
            if data['dimension'] == filter_size:
                filtered.append(f)
        instance_files = filtered
    
    total_experiments = len(instance_files) * len(algorithm_files)
    total_runs = total_experiments * num_runs

    print(f"\nBatch mode:")
    print(f"  Instances: {len(instance_files)}")
    print(f"  Algorithms: {len(algorithm_files)}")
    print(f"  Runs per combo: {num_runs}")
    print(f"  Total experiments: {total_experiments}")
    print(f"  Total runs: {total_runs}")
    
    if parallel:
        print(f"  Parallelisation: Enabled ({cpu_count()} CPUs)")
    else:
        print("  Parallelisation: Disabled")
    
    summaries = []
    
    for instance_file in instance_files:
        baseline_summary = run_baseline(instance_file, results_dir)
        summaries.append(baseline_summary)
    
    # Create individual run tasks (finest granularity)
    tasks = [
        (instance_file, algorithm_file, run_idx, results_dir)
        for instance_file in instance_files
        for algorithm_file in algorithm_files
        for run_idx in range(num_runs)
    ]
    
    start_time = time.time()
    
    if parallel:
        print(f"\nExecuting {len(tasks)} tasks across {cpu_count()} cores...")
        with Pool(processes=cpu_count()) as pool:
            results = pool.map(run_single_run_worker, tasks)
        
        # Aggregate results by (instance, algo, config)
        grouped = defaultdict(lambda: {
            'dimension': None,
            'lengths': [],
            'times': []
        })
        
        for inst_name, dimension, algo, config, length, run_time in results:
            key = (inst_name, algo, config)
            grouped[key]['dimension'] = dimension
            grouped[key]['lengths'].append(length)
            grouped[key]['times'].append(run_time)
        
        # Create summaries
        for (inst_name, algo, config), data in sorted(grouped.items()):
            lengths = data['lengths']
            times = data['times']
            
            summary = {
                'instance': inst_name,
                'dimension': data['dimension'],
                'algorithm': algo,
                'config': config,
                'num_runs': len(lengths),
                'best_length': min(lengths),
                'avg_length': sum(lengths) / len(lengths),
                'worst_length': max(lengths),
                'total_time': sum(times),
                'avg_time_per_run': sum(times) / len(times)
            }
            summaries.append(summary)
            print(f"{algo:3s} ({config:12s}) on {inst_name:30s}: Best={min(lengths):7.2f}, Avg={sum(lengths)/len(lengths):7.2f}")
    else:
        # Sequential execution
        grouped = defaultdict(lambda: {
            'dimension': None,
            'lengths': [],
            'times': []
        })
        
        for task in tasks:
            inst_name, dimension, algo, config, length, run_time = run_single_run_worker(task)
            key = (inst_name, algo, config)
            grouped[key]['dimension'] = dimension
            grouped[key]['lengths'].append(length)
            grouped[key]['times'].append(run_time)
        
        for (inst_name, algo, config), data in sorted(grouped.items()):
            lengths = data['lengths']
            times = data['times']
            
            summary = {
                'instance': inst_name,
                'dimension': data['dimension'],
                'algorithm': algo,
                'config': config,
                'num_runs': len(lengths),
                'best_length': min(lengths),
                'avg_length': sum(lengths) / len(lengths),
                'worst_length': max(lengths),
                'total_time': sum(times),
                'avg_time_per_run': sum(times) / len(times)
            }
            summaries.append(summary)
            print(f"\n{algo} ({config}) on {inst_name}:")
            print(f"  Best: {min(lengths):.2f}")
            print(f"  Avg:  {sum(lengths) / len(lengths):.2f}")
    
    elapsed = time.time() - start_time
    print(f"\nTotal wall time: {elapsed:.1f}s ({elapsed/60:.1f} min)")
    
    return summaries

def save_summary(summaries: List[Dict], timestamp: str, results_dir: Path, enable_visuals: bool = True):
    """Save summary of all experiments with analysis and optional visualisations."""
    analysis = calculate_statistics(summaries)
    
    summary_data = {
        'timestamp': timestamp,
        'base_seed': BASE_SEED,
        'total_experiments': len(summaries),
        'results': summaries,
        'analysis': analysis
    }
    
    summary_file = results_dir / 'summary.json'
    with open(summary_file, 'w') as f:
        json.dump(summary_data, f, indent=2)
    
    print(f"\nSummary saved to: {summary_file}")
    
    if enable_visuals:
        print("Generating visualisations...")
        generate_all_plots(summary_data, results_dir)
        print(f"All plots saved to: {results_dir}")

def main():
    parser = argparse.ArgumentParser(description='Run TSP experiments with ACO and SA algorithms')
    parser.add_argument('--batch', action='store_true', help='Run all instance-algorithm combinations')
    parser.add_argument('--instance', type=str, help='Instance filename (from config/instances/)')
    parser.add_argument('--algorithm', type=str, help='Algorithm filename (from config/algorithms/)')
    parser.add_argument('--runs', type=int, default=5, help='Number of runs per experiment')
    parser.add_argument('--filter-instances', type=str, help='Filter instances by name substring (batch mode)')
    parser.add_argument('--filter-algorithms', type=str, help='Filter algorithms by name (batch mode)')
    parser.add_argument('--filter-size', type=int, help='Filter instances by dimension (batch mode)')
    parser.add_argument('--no-parallel', action='store_true', help='Disable multiprocessing')
    parser.add_argument('--disable-visuals', action='store_true', help='Disable plot generation')
    args = parser.parse_args()
    
    if not args.batch and (not args.instance or not args.algorithm):
        parser.error('Either --batch or both --instance and --algorithm required')
    
    timestamp = get_timestamp()
    results_dir = setup_results_directory(timestamp)
    
    print(f"Results will be saved to: {results_dir}")
    print(f"Using BASE_SEED: {BASE_SEED}")
    
    parallel = not args.no_parallel
    summaries = []
    
    if args.batch:
        summaries = run_batch_experiments(
            args.runs,
            results_dir,
            args.filter_instances,
            args.filter_algorithms,
            args.filter_size,
            parallel
        )
    else:
        baseline_summary = run_baseline(args.instance, results_dir)
        summaries.append(baseline_summary)
        
        summary = run_single_experiment(
            args.instance,
            args.algorithm,
            args.runs,
            results_dir,
            parallel
        )
        summaries.append(summary)
    
    save_summary(summaries, timestamp, results_dir, enable_visuals=not args.disable_visuals)
    
    print("\n" + "=" * 50)
    print("Experiments completed successfully!")
    print("=" * 50)

if __name__ == '__main__':
    main()
