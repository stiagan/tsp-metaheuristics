import random
from typing import List, Tuple

import numpy as np

class TSPInstance:
    """
    Represents a TSP problem instance with coordinates and distance matrix.
    """
    
    def __init__(self, name: str, coordinates: List[Tuple[float, float]]):
        self.name = name
        self.coordinates = np.array(coordinates)
        self.dimension = len(coordinates)
        self.distance_matrix = self._compute_distance_matrix()
    
    def _compute_distance_matrix(self) -> np.ndarray:
        """Compute Euclidean distance matrix from coordinates."""
        n = self.dimension
        dist = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i + 1, n):
                d = np.linalg.norm(self.coordinates[i] - self.coordinates[j])
                dist[i, j] = d
                dist[j, i] = d
        
        return dist
    
    def distance(self, city_i: int, city_j: int) -> float:
        """Get distance between two cities."""
        return self.distance_matrix[city_i, city_j]
    
    def tour_length(self, tour: List[int]) -> float:
        """
        Calculate total length of a tour.
        Tour is a list of city indices, e.g. [0, 3, 1, 4, 2]
        Returns to start city implicitly.
        """
        if not self.is_valid_tour(tour):
            raise ValueError("Invalid tour: must visit each city exactly once")
        
        length = 0.0
        for i in range(len(tour)):
            city_a = tour[i]
            city_b = tour[(i + 1) % len(tour)]
            length += self.distance(city_a, city_b)
        
        return length
    
    def is_valid_tour(self, tour: List[int]) -> bool:
        """Check if tour visits each city exactly once."""
        if len(tour) != self.dimension:
            return False
        
        if set(tour) != set(range(self.dimension)):
            return False
        
        return True
    
    @classmethod
    def from_json(cls, instance_data: dict):
        """Create TSPInstance from loaded JSON data."""
        name = instance_data['name']
        coords = [tuple(c) for c in instance_data['coordinates']]
        return cls(name, coords)

def nearest_neighbour_tour(instance: TSPInstance, start: int = None) -> List[int]:
    """
    Greedy nearest neighbour heuristic.
    Returns a tour starting from the given city.
    """
    if start is None:
        start = random.randint(0, instance.dimension - 1)

    unvisited = set(range(instance.dimension))
    tour = [start]
    unvisited.remove(start)
    
    current = start
    while unvisited:
        nearest = min(unvisited, key=lambda city: instance.distance(current, city))
        tour.append(nearest)
        unvisited.remove(nearest)
        current = nearest
    
    return tour
