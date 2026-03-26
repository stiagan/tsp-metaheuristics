import sys
from pathlib import Path

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
matplotlib.use('Agg')

sys.path.insert(0, str(Path(__file__).parent.parent))

COLORS = {
    'NN': '#808080',
    'ACO': '#1f77b4',
    'SA': '#ff7f0e'
}

def plot_algorithm_comparison(analysis: dict, results_dir: Path):
    """Bar chart comparing ACO vs SA average best tour length."""
    algo_stats = analysis.get('algorithm_stats', {})
    
    if not algo_stats:
        print("No algorithm stats available for comparison")
        return
    
    algorithms = sorted(algo_stats.keys())
    avg_best = [algo_stats[algo]['avg_best_length'] for algo in algorithms]
    colors = [COLORS.get(algo, '#666666') for algo in algorithms]
    
    plt.figure(figsize=(8, 6))
    plt.bar(algorithms, avg_best, color=colors)
    plt.xlabel('Algorithm')
    plt.ylabel('Average Best Tour Length')
    plt.title('Algorithm Performance Comparison')
    plt.grid(axis='y', alpha=0.3)
    
    for i, (algo, val) in enumerate(zip(algorithms, avg_best)):
        plt.text(i, val + 50, f'{val:.1f}', ha='center', va='bottom')
    
    output_file = results_dir / 'plot_algorithm_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_scalability(results: list, results_dir: Path):
    """Line chart showing how tour length scales with instance size and type."""
    data_by_algo_type = {}
    
    for result in results:
        algo = result['algorithm']
        if algo == 'NN':
            continue
        
        # Determine instance type
        instance_type = 'clustered' if 'clustered' in result['instance'] else 'uniform'
        key = f"{algo}_{instance_type}"
        
        if key not in data_by_algo_type:
            data_by_algo_type[key] = {'dimensions': [], 'lengths': []}
        
        data_by_algo_type[key]['dimensions'].append(result['dimension'])
        data_by_algo_type[key]['lengths'].append(result['best_length'])
    
    if not data_by_algo_type:
        print("No scalability data available")
        return
    
    plt.figure(figsize=(12, 6))
    
    # Plot each algo-type combination
    for key in sorted(data_by_algo_type.keys()):
        algo, inst_type = key.rsplit('_', 1)
        data = data_by_algo_type[key]
        sorted_pairs = sorted(zip(data['dimensions'], data['lengths']))
        dims, lengths = zip(*sorted_pairs)
        
        linestyle = '--' if inst_type == 'clustered' else '-'
        label = f"{algo} ({inst_type})"
        
        plt.plot(dims, lengths, marker='o', label=label, linewidth=2, 
                linestyle=linestyle, color=COLORS.get(algo, '#666666'))
    
    plt.xlabel('Number of Cities')
    plt.ylabel('Best Tour Length')
    plt.title('Algorithm Scalability: Uniform vs Clustered Instances')
    plt.legend()
    plt.grid(alpha=0.3)
    
    output_file = results_dir / 'plot_scalability.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_runtime_comparison(analysis: dict, results_dir: Path):
    """Bar chart comparing average runtime."""
    algo_stats = analysis.get('algorithm_stats', {})
    
    if not algo_stats:
        print("No runtime data available")
        return
    
    algorithms = sorted(algo_stats.keys())
    avg_times = [algo_stats[algo]['avg_time'] for algo in algorithms]
    colors = [COLORS.get(algo, '#666666') for algo in algorithms]
    
    plt.figure(figsize=(8, 6))
    plt.bar(algorithms, avg_times, color=colors)
    plt.xlabel('Algorithm')
    plt.ylabel('Average Time per Run (seconds)')
    plt.title('Runtime Comparison')
    plt.grid(axis='y', alpha=0.3)
    
    for i, (algo, val) in enumerate(zip(algorithms, avg_times)):
        plt.text(i, val + 0.05, f'{val:.2f}s', ha='center', va='bottom')
    
    output_file = results_dir / 'plot_runtime_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_improvements(analysis: dict, results_dir: Path):
    """Bar chart showing improvement percentage over baseline for each instance."""
    improvements = analysis.get('improvements', {})
    
    if not improvements:
        print("No improvement data available")
        return
    
    instances = sorted(improvements.keys())
    
    if not instances:
        return
    
    algorithms = set()
    for inst_data in improvements.values():
        algorithms.update(inst_data.keys())
    
    algorithms = sorted(algorithms)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = range(len(instances))
    width = 0.35
    
    for i, algo in enumerate(algorithms):
        improvement_pcts = []
        for instance in instances:
            if algo in improvements[instance]:
                improvement_pcts.append(improvements[instance][algo]['improvement_pct'])
            else:
                improvement_pcts.append(0)
        
        offset = width * (i - len(algorithms) / 2 + 0.5)
        ax.bar([xi + offset for xi in x], improvement_pcts, width, 
               label=algo, color=COLORS.get(algo, '#666666'))
    
    ax.set_xlabel('Instance')
    ax.set_ylabel('Improvement over Baseline (%)')
    ax.set_title('Algorithm Improvement over Nearest Neighbour Baseline')
    ax.set_xticks(x)
    ax.set_xticklabels([inst.replace('tsp_', '').replace('_uniform', '') for inst in instances], rotation=45, ha='right')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    output_file = results_dir / 'plot_improvements.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_quality_time_tradeoff(results: list, results_dir: Path):
    """Scatter plot showing quality vs time trade-off."""
    data_by_algo = {}
    
    for result in results:
        algo = result['algorithm']
        if algo == 'NN' or 'avg_time_per_run' not in result:
            continue
        
        if algo not in data_by_algo:
            data_by_algo[algo] = {'times': [], 'lengths': []}
        
        data_by_algo[algo]['times'].append(result['avg_time_per_run'])
        data_by_algo[algo]['lengths'].append(result['best_length'])
    
    if not data_by_algo:
        print("No quality-time data available")
        return
    
    plt.figure(figsize=(10, 6))
    
    for algo in sorted(data_by_algo.keys()):
        data = data_by_algo[algo]
        plt.scatter(data['times'], data['lengths'], 
                   label=algo, s=100, alpha=0.6,
                   color=COLORS.get(algo, '#666666'))
    
    plt.xlabel('Average Time per Run (seconds)')
    plt.ylabel('Best Tour Length')
    plt.title('Quality vs Time Trade-off')
    plt.legend()
    plt.grid(alpha=0.3)
    
    output_file = results_dir / 'plot_quality_time_tradeoff.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_with_baseline(results: list, results_dir: Path):
    """Line chart comparing algorithms with NN baseline included."""
    data_by_algo = {}
    
    for result in results:
        algo = result['algorithm']
        
        if algo not in data_by_algo:
            data_by_algo[algo] = {'dimensions': [], 'lengths': []}
        
        if algo == 'NN':
            data_by_algo[algo]['dimensions'].append(result.get('dimension', 0))
            data_by_algo[algo]['lengths'].append(result['length'])
        else:
            data_by_algo[algo]['dimensions'].append(result['dimension'])
            data_by_algo[algo]['lengths'].append(result['best_length'])
    
    if not data_by_algo:
        print("No baseline comparison data available")
        return
    
    plt.figure(figsize=(10, 6))
    
    for algo in ['NN', 'ACO', 'SA']:
        if algo not in data_by_algo:
            continue
        
        data = data_by_algo[algo]
        sorted_pairs = sorted(zip(data['dimensions'], data['lengths']))
        dims, lengths = zip(*sorted_pairs)
        
        linestyle = '--' if algo == 'NN' else '-'
        plt.plot(dims, lengths, marker='o', label=algo, 
                linewidth=2, linestyle=linestyle,
                color=COLORS.get(algo, '#666666'))
    
    plt.xlabel('Number of Cities')
    plt.ylabel('Tour Length')
    plt.title('Algorithm Comparison with Baseline')
    plt.legend()
    plt.grid(alpha=0.3)
    
    output_file = results_dir / 'plot_with_baseline.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file}")

def plot_convergence(results: list, results_dir: Path):
    """Plot convergence curves in adaptive NxM grid comparing all configs and instance types."""
    import json
    
    # Organize data: {(config_name, instance_type): (algo, [histories], instances_set)}
    convergence_data = {}
    
    # Load convergence history from individual run files
    for result in results:
        algo = result['algorithm']
        if algo == 'NN':
            continue
        
        instance = result['instance']
        config = result.get('config', algo)  # Use config name from summary
        num_runs = result.get('num_runs', 0)
        
        if num_runs == 0:
            continue
        
        # Determine instance type
        instance_type = 'Clustered' if 'clustered' in instance else 'Uniform'
        key = (config, instance_type)
        
        if key not in convergence_data:
            convergence_data[key] = (algo, [], set())
        
        # Track unique instances
        convergence_data[key][2].add(instance)
        
        # Load all runs for this instance+config
        for run_idx in range(1, num_runs + 1):
            run_file = results_dir / f"{instance}_{algo}_{config}_run{run_idx}.json"
            
            if not run_file.exists():
                continue
            
            with open(run_file, 'r') as f:
                run_data = json.load(f)
            
            if 'stats' in run_data and 'convergence_history' in run_data['stats']:
                convergence_data[key][1].append(run_data['stats']['convergence_history'])
    
    if not convergence_data:
        print("No convergence data available")
        return
    
    # Determine adaptive grid size
    configs = sorted(set(k[0] for k in convergence_data.keys()))
    instance_types = sorted(set(k[1] for k in convergence_data.keys()))
    
    if not configs or not instance_types:
        print("Insufficient data for convergence comparison grid")
        return
    
    num_rows = len(instance_types)
    num_cols = len(configs)
    
    # Create adaptive subplot grid
    fig, axes = plt.subplots(num_rows, num_cols,
                             figsize=(5 * num_cols, 4 * num_rows),
                             squeeze=False)
    
    for i, inst_type in enumerate(instance_types):
        for j, config in enumerate(configs):
            ax = axes[i][j]
            key = (config, inst_type)
            
            if key not in convergence_data:
                ax.text(0.5, 0.5, 'No data', ha='center', va='center')
                ax.set_title(f'{config}\n{inst_type}', fontsize=10, fontweight='bold')
                continue
            
            algo, histories, instances_set = convergence_data[key]
            num_instances = len(instances_set)
            
            if not histories:
                ax.text(0.5, 0.5, 'No data', ha='center', va='center')
                ax.set_title(f'{config}\n{inst_type}', fontsize=10, fontweight='bold')
                continue
            
            # Plot individual runs (light)
            for history in histories:
                iterations = range(len(history))
                ax.plot(iterations, history, alpha=0.3, linewidth=1,
                       color=COLORS.get(algo, '#666666'))
            
            # Plot average (bold)
            max_len = max(len(h) for h in histories)
            avg_history = []
            for idx in range(max_len):
                values = [h[idx] for h in histories if idx < len(h)]
                avg_history.append(sum(values) / len(values))
            
            # Create legend label with instance count
            if num_instances > 1:
                legend_label = f'Avg ({len(histories)} runs, {num_instances} instances)'
            else:
                legend_label = f'Avg ({len(histories)} runs)'
            
            ax.plot(range(len(avg_history)), avg_history,
                   linewidth=2.5, color=COLORS.get(algo, '#666666'),
                   label=legend_label)
            
            # Labels and formatting
            if i == num_rows - 1:  # Only bottom row
                ax.set_xlabel('Iteration' if algo == 'ACO' else 'Temp. Step', fontsize=9)
            if j == 0:  # Only left column
                ax.set_ylabel('Best Tour Length', fontsize=9)
            
            ax.set_title(f'{config}\n{inst_type}', fontsize=10, fontweight='bold')
            ax.legend(loc='upper right', fontsize=8)
            ax.grid(True, alpha=0.3)
            ax.tick_params(labelsize=8)
    
    plt.suptitle('Convergence Comparison', fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    output_file = results_dir / 'plot_convergence_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_file} ({num_rows}×{num_cols} grid)")

def generate_all_plots(summary: dict, results_dir: Path):
    """
    Generate all visualisations.
    Main function to be imported by run.py.
    """
    print("\nGenerating visualisations...")
    
    analysis = summary.get('analysis', {})
    results = summary.get('results', [])
    
    if not analysis:
        print("Warning: No analysis data found in summary.json")
        return
    
    plot_algorithm_comparison(analysis, results_dir)
    plot_scalability(results, results_dir)
    plot_runtime_comparison(analysis, results_dir)
    plot_improvements(analysis, results_dir)
    plot_quality_time_tradeoff(results, results_dir)
    plot_with_baseline(results, results_dir)
    plot_convergence(results, results_dir)
    
    print(f"All plots saved to: {results_dir}")

def plot_instance_distribution(instance_data, output_path):
    """
    Visualise TSP instance city distribution.
    Uses generation metadata if available.
    """
    name = instance_data['name']
    coords = np.array(instance_data['coordinates'])
    generation = instance_data.get('generation', {})

    fig, ax = plt.subplots(figsize=(10, 10))

    if generation.get('mode') == 'clustered' and 'centres' in generation:
        centres = np.array(generation['centres'])
        num_clusters = generation.get('num_clusters', len(centres))
        cluster_std = generation.get('cluster_std')

        colors = plt.cm.tab10(np.linspace(0, 1, num_clusters))

        # Assign each city to nearest centre
        distances = np.linalg.norm(
            coords[:, None, :] - centres[None, :, :],
            axis=2
        )
        labels = np.argmin(distances, axis=1)

        for k in range(num_clusters):
            pts = coords[labels == k]
            ax.scatter(pts[:, 0], pts[:, 1], 
                      c=[colors[k]], s=100, alpha=0.6,
                      edgecolors='black', linewidth=1,
                      label=f'Cluster {k + 1}')
            ax.scatter(centres[k, 0], centres[k, 1], 
                      c='red', s=200, marker='X', 
                      edgecolors='black', linewidth=2, zorder=10)

            # Draw circle based on actual cluster spread or cluster_std
            if len(pts) > 0:
                actual_distances = np.linalg.norm(pts - centres[k], axis=1)
                actual_radius = np.max(actual_distances)
                # Use max of actual radius or 2x cluster_std if available
                radius = max(actual_radius * 1.1, cluster_std * 2 if cluster_std else 0)
            else:
                radius = cluster_std * 2 if cluster_std else 100
            
            ax.add_patch(Circle(centres[k], radius, 
                              fill=False, linestyle='--', 
                              linewidth=2, edgecolor=colors[k], alpha=0.5))

        ax.legend(fontsize=10)
        title = f'{name}\n{len(coords)} cities, {num_clusters} clusters'

    else:
        ax.scatter(
            coords[:, 0], coords[:, 1],
            c='steelblue', s=100, alpha=0.6,
            edgecolors='black', linewidth=1
        )
        title = f'{name}\n{len(coords)} cities (uniform distribution)'

    ax.set_xlabel('X coordinate')
    ax.set_ylabel('Y coordinate')
    ax.set_title(title)

    ax.grid(alpha=0.3)
    ax.set_aspect('equal', 'box')

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
