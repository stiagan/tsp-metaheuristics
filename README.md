#  Beating NP-Hardness (Sort of): Metaheuristics for Logistics Routing


A comparative implementation of **Ant Colony Optimization (ACO)** and **Simulated Annealing (SA)** for solving the metric Traveling Salesperson Problem (TSP). This project demonstrates how metaheuristics can provide high-quality solutions for NP-hard logistics routing problems in realistic time frames.

##  Overview

Efficient route planning is critical in logistics, especially for time-critical deliveries. This project tackles a simplified logistics routing problem inspired by a fictional medical delivery company, NeuroCourier. The problem naturally maps to the metric TSP, a classic NP-hard combinatorial optimization problem.

Since exact algorithms don't scale to large instances, I implemented and compared two powerful metaheuristics:
- **Ant Colony Optimization (ACO)** - Inspired by ant foraging behavior
- **Simulated Annealing (SA)** - Inspired by the metallurgical annealing process

##  Features

- **Two Metaheuristic Implementations**: ACO (Ant System) and SA from scratch
- **Configurable Parameters**: JSON-based configuration for both algorithms
- **Instance Generation**: Uniform and clustered synthetic TSP instances
- **Comprehensive Analysis**: Statistical comparison, convergence tracking, scalability testing
- **Visualization Suite**: Automatic plot generation for results analysis
- **Parallel Execution**: Multi-core support for batch experiments
- **Reproducible Research**: Deterministic seeding for exact reproducibility


##  Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/stiagan/tsp-metaheuristics.git
cd tsp-metaheuristics

# Create and activate virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Make the batch script executable (Linux/Mac only)
chmod +x experiments/genbatch.sh

### Generate Test Instances

# Generate a single 20-city uniform instance
python experiments/generate_instances.py --n 20 --mode uniform --seed 42

# Generate a single 30-city clustered instance (4 clusters, std=60)
python experiments/generate_instances.py --n 30 --mode clustered --seed 43 --clusters 4 --cluster-std 60


### Run Experiments

# Quick test with tiny instance (5 cities)
python experiments/generate_instances.py --n 5 --mode uniform --seed 23


# Batch with filters (only specific instances/algorithms)
python experiments/run.py --batch --runs 5 --filter-instances uniform --filter-algorithms aco --filter-size 20



View Results
After running experiments, check the results/[timestamp]/ folder for:

Individual run JSON files

summary.json - Comprehensive statistics

Performance plots (PNG format)

# Example output
# Results saved to: results/20251227_193042/
# Plots generated:
#   - plot_algorithm_comparison.png
#   - plot_scalability.png
#   - plot_convergence_comparison.png
#   - plot_runtime_comparison.png
#   - plot_improvements.png

### Configuration

# Algorithm Parameters

Ant Colony Optimization (config/algorithms/aco.default.json):
{
  "algorithm": "ACO",
  "num_ants": 50,
  "alpha": 1.0,
  "beta": 2.0,
  "rho": 0.2,
  "max_iterations": 300,
  "local_search": true,
  "local_search_policy": "iteration_best"
}

Simulated Annealing (config/algorithms/sa.default.json):
{
  "algorithm": "SA",
  "initial_temperature": 1000.0,
  "cooling_rate": 0.995,
  "iters_per_temp": 100,
  "min_temperature": 0.001,
  "local_search": true
}

Instance Generation Options

Parameter	    Description  	                      Default
--n	            Number of cities	                  Required
--mode	        uniform or clustered	              Required
--seed	        Random seed for reproducibility	      Required
--clusters	    Number of clusters (clustered mode)	  4
--cluster-std	Cluster standard deviation	          60


Key Findings

Aspect	                  ACO                                      SA
Solution Quality	Better on large instances	        Good, may trap in local minima
Speed	            Slower (population-based)	        Faster per iteration
Scalability      	Less favorable	                    Better for large instances
Stability	        Higher variance	                    More stable
Convergence	        Gradual exploration	                Rapid initial improvement

Both algorithms significantly outperform the greedy nearest-neighbour baseline

Clustered instances are generally harder than uniform distributions

Local search (2-opt) substantially improves solution quality

Parameter tuning reveals trade-offs between exploration and exploitation



### References
Dorigo, M., & Stützle, T. (2004). Ant Colony Optimization. MIT Press.

Russell, S. J., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Prentice Hall.

Christofides, N. (1976). Worst-case analysis of a new heuristic for the travelling salesman problem. Carnegie Mellon University.


