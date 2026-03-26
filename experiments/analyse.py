import sys
import json
from pathlib import Path
from typing import Dict, List
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).parent.parent))

def group_by_instance(results: List[Dict]) -> Dict[str, List[Dict]]:
    """Group results by instance name."""
    grouped = defaultdict(list)
    
    for result in results:
        instance = result['instance']
        grouped[instance].append(result)
    
    return dict(grouped)

def group_by_algorithm(results: List[Dict]) -> Dict[str, List[Dict]]:
    """Group results by algorithm."""
    grouped = defaultdict(list)
    
    for result in results:
        algorithm = result['algorithm']
        grouped[algorithm].append(result)
    
    return dict(grouped)

def calculate_improvement_over_baseline(results: List[Dict]) -> Dict[str, Dict]:
    """Calculate improvement of each algorithm over NN baseline."""
    grouped = group_by_instance(results)
    improvements = {}
    
    for instance, instance_results in grouped.items():
        baseline = None
        algos = {}
        
        for result in instance_results:
            if result['algorithm'] == 'NN':
                baseline = result['length']
            else:
                algos[result['algorithm']] = result['best_length']
        
        if baseline and algos:
            improvements[instance] = {}
            for algo, length in algos.items():
                improvement_pct = ((baseline - length) / baseline) * 100
                improvements[instance][algo] = {
                    'baseline': baseline,
                    'best': length,
                    'improvement_pct': improvement_pct
                }
    
    return improvements

def calculate_algorithm_statistics(results: List[Dict]) -> Dict[str, Dict]:
    """Calculate statistics for each algorithm."""
    grouped = group_by_algorithm(results)
    stats = {}
    
    for algorithm, algo_results in grouped.items():
        if algorithm == 'NN':
            continue
        
        best_lengths = [r['best_length'] for r in algo_results]
        avg_lengths = [r['avg_length'] for r in algo_results]
        times = [r['avg_time_per_run'] for r in algo_results]
        
        stats[algorithm] = {
            'num_instances': len(algo_results),
            'avg_best_length': sum(best_lengths) / len(best_lengths),
            'avg_avg_length': sum(avg_lengths) / len(avg_lengths),
            'avg_time': sum(times) / len(times)
        }
    
    return stats

def calculate_algorithm_comparison(algo_stats: Dict[str, Dict]) -> Dict:
    """Compare ACO vs SA directly."""
    comparison = {}
    
    if 'ACO' in algo_stats and 'SA' in algo_stats:
        aco = algo_stats['ACO']
        sa = algo_stats['SA']
        
        if aco['avg_best_length'] < sa['avg_best_length']:
            winner = 'ACO'
            diff_pct = ((sa['avg_best_length'] - aco['avg_best_length']) / sa['avg_best_length']) * 100
        else:
            winner = 'SA'
            diff_pct = ((aco['avg_best_length'] - sa['avg_best_length']) / aco['avg_best_length']) * 100
        
        comparison = {
            'winner': winner,
            'difference_pct': diff_pct,
            'aco_avg_best': aco['avg_best_length'],
            'sa_avg_best': sa['avg_best_length'],
            'aco_avg_time': aco['avg_time'],
            'sa_avg_time': sa['avg_time']
        }
    
    return comparison

def calculate_statistics(results: List[Dict]) -> Dict:
    """
    Calculate all statistics from experiment results.
    This is the main function to be imported by run.py.
    """
    improvements = calculate_improvement_over_baseline(results)
    algo_stats = calculate_algorithm_statistics(results)
    comparison = calculate_algorithm_comparison(algo_stats)
    
    return {
        'algorithm_stats': algo_stats,
        'improvements': improvements,
        'comparison': comparison
    }

def load_summary(results_dir: Path) -> Dict:
    """Load summary.json from results directory."""
    summary_file = results_dir / 'summary.json'
    
    if not summary_file.exists():
        raise FileNotFoundError(f"No summary.json found in {results_dir}")
    
    with open(summary_file, 'r') as f:
        return json.load(f)

def find_latest_results() -> Path:
    """Find the most recent results directory."""
    results_base = Path('results')
    
    if not results_base.exists():
        raise FileNotFoundError("No results directory found")
    
    timestamp_dirs = [d for d in results_base.iterdir() if d.is_dir()]
    
    if not timestamp_dirs:
        raise FileNotFoundError("No experiment results found in results/")
    
    latest = max(timestamp_dirs, key=lambda p: p.name)
    return latest
