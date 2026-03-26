import sys
import json
import random
import argparse
import numpy as np
from pathlib import Path

def generate_uniform(n, seed, bounds=(0, 1000)):
    """Generate n cities uniformly distributed in a square."""
    random.seed(seed)
    np.random.seed(seed)
    
    coordinates = []
    for _ in range(n):
        x = random.uniform(bounds[0], bounds[1])
        y = random.uniform(bounds[0], bounds[1])
        coordinates.append([round(x, 2), round(y, 2)])
    
    return coordinates

def generate_clustered(n, seed, num_clusters=4, cluster_std=60, bounds=(0, 1000)):
    """Generate n cities clustered around random centres."""
    random.seed(seed)
    np.random.seed(seed)
    
    # Generate cluster centres
    centres = []
    margin = cluster_std * 3
    for _ in range(num_clusters):
        cx = random.uniform(bounds[0] + margin, bounds[1] - margin)
        cy = random.uniform(bounds[0] + margin, bounds[1] - margin)
        centres.append((cx, cy))
    
    # Distribute cities among clusters
    coordinates = []
    cities_per_cluster = n // num_clusters
    remainder = n % num_clusters
    
    for i, (cx, cy) in enumerate(centres):
        count = cities_per_cluster + (1 if i < remainder else 0)
        
        for _ in range(count):
            x = np.random.normal(cx, cluster_std)
            y = np.random.normal(cy, cluster_std)
            
            x = max(bounds[0], min(bounds[1], x))
            y = max(bounds[0], min(bounds[1], y))
            
            coordinates.append([round(x, 2), round(y, 2)])
    
    random.shuffle(coordinates)
    return coordinates, centres

def generate_instance(n, mode, seed, num_clusters=4, cluster_std=60):
    """Generate TSP instance based on mode."""
    if mode == 'uniform':
        coordinates = generate_uniform(n, seed)
        name = f"tsp_{n}_uniform_seed{seed}"

        instance = {
                "name": name,
                "dimension": n,
                "metric": "euclidean_2d",
                "coordinates": coordinates
            }
        return instance

    elif mode == 'clustered':
        coordinates, centres = generate_clustered(n, seed, num_clusters, cluster_std)
        name = f"tsp_{n}_{num_clusters}clustered_seed{seed}"

        instance = {
            "name": name,
            "dimension": n,
            "metric": "euclidean_2d",
            "coordinates": coordinates,
            "generation": {
                "mode": "clustered",
                "num_clusters": num_clusters,
                "cluster_std": cluster_std,
                "centres": [[round(c[0], 2), round(c[1], 2)] for c in centres]
            }
        }
        return instance

    else:
        raise ValueError(f"Unknown mode: {mode}")

def save_instance(instance, output_path, enable_visuals=True):
    """Save instance to JSON file and optionally generate visualisation."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(instance, f, indent=2)
    
    print(f"Instance saved to: {output_path}")
    
    # Generate visualisation
    if enable_visuals:
        project_root = Path(__file__).parent.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        from experiments import plot_instance_distribution
        
        try: 
            figures_dir = output_path.parent / 'figures'
            figures_dir.mkdir(exist_ok=True)
            
            figure_path = figures_dir / f"{instance['name']}.png"
            plot_instance_distribution(instance, figure_path)
            print(f"Visualisation saved to: {figure_path}")
        except Exception as e:
            print(f"Warning: Visualisation failed: {e}")

def main():
    parser = argparse.ArgumentParser(description='Generate TSP instances with uniform or clustered distribution')
    parser.add_argument('--n', type=int, required=True, help='Number of cities')
    parser.add_argument('--mode', type=str, required=True, choices=['uniform', 'clustered'], help='Distribution mode')
    parser.add_argument('--seed', type=int, required=True, help='Random seed for reproducibility')
    parser.add_argument('--out', type=str, default=None, help='Output JSON file path (default: auto-generated in config/instances/)')
    parser.add_argument('--clusters', type=int, default=4, help='Number of clusters (for clustered mode)')
    parser.add_argument('--cluster-std', type=float, default=60, help='Cluster standard deviation (for clustered mode)')
    parser.add_argument('--disable-visuals', action='store_true', help='Disable plot generation')
    args = parser.parse_args()
    
    instance = generate_instance(
        n=args.n,
        mode=args.mode,
        seed=args.seed,
        num_clusters=args.clusters,
        cluster_std=args.cluster_std
    )
    
    if args.out is None:
        script_dir = Path(__file__).parent.parent
        output_dir = script_dir / 'config' / 'instances'
        output_path = output_dir / f"{instance['name']}.json"
    else:
        output_path = args.out
    
    save_instance(instance, output_path, enable_visuals=not args.disable_visuals)

if __name__ == '__main__':
    main()
