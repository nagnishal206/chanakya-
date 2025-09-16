"""
Search Algorithms Module for BotBrain Navigation Assistant
Implements BFS, DFS, UCS, and A* pathfinding algorithms
"""

import math
from typing import List, Dict, Tuple, Optional, Set
from collections import deque
import heapq
from campus_graph import CampusGraph


class SearchResult:
    """Container for search algorithm results"""
    
    def __init__(self, path: List[str], total_distance: float, 
                 walking_time: float, nodes_explored: List[str]):
        self.path = path
        self.total_distance = total_distance
        self.walking_time = walking_time
        self.nodes_explored = nodes_explored
    
    def __str__(self):
        return (f"Path: {' -> '.join(self.path)}\n"
                f"Distance: {self.total_distance:.1f}m\n"
                f"Walking Time: {self.walking_time:.1f} minutes\n"
                f"Nodes Explored: {len(self.nodes_explored)}")


class PathfindingAlgorithms:
    """Implementation of various pathfinding algorithms"""
    
    def __init__(self, campus_graph: CampusGraph):
        """
        Initialize with a campus graph
        
        Args:
            campus_graph: CampusGraph instance
        """
        self.graph = campus_graph
        self.walking_speed = 1.4  # meters per second (average walking speed)
    
    def breadth_first_search(self, start: str, goal: str) -> Optional[SearchResult]:
        """
        Breadth-First Search algorithm
        
        Args:
            start: Starting node name
            goal: Destination node name
            
        Returns:
            SearchResult or None if no path found
        """
        if not self.graph.node_exists(start) or not self.graph.node_exists(goal):
            return None
        
        if start == goal:
            return SearchResult([start], 0.0, 0.0, [start])
        
        queue = deque([(start, [start])])
        visited = {start}
        nodes_explored = []
        
        while queue:
            current, path = queue.popleft()
            nodes_explored.append(current)
            
            for neighbor in self.graph.get_neighbors(current):
                if neighbor == goal:
                    final_path = path + [neighbor]
                    nodes_explored.append(neighbor)
                    distance = self._calculate_path_distance(final_path)
                    walking_time = self._calculate_walking_time(distance)
                    return SearchResult(final_path, distance, walking_time, nodes_explored)
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None  # No path found
    
    def depth_first_search(self, start: str, goal: str) -> Optional[SearchResult]:
        """
        Depth-First Search algorithm
        
        Args:
            start: Starting node name
            goal: Destination node name
            
        Returns:
            SearchResult or None if no path found
        """
        if not self.graph.node_exists(start) or not self.graph.node_exists(goal):
            return None
        
        if start == goal:
            return SearchResult([start], 0.0, 0.0, [start])
        
        stack = [(start, [start])]
        visited = set()
        nodes_explored = []
        
        while stack:
            current, path = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored.append(current)
            
            if current == goal:
                distance = self._calculate_path_distance(path)
                walking_time = self._calculate_walking_time(distance)
                return SearchResult(path, distance, walking_time, nodes_explored)
            
            # Add neighbors to stack (reverse order for consistent behavior)
            neighbors = list(self.graph.get_neighbors(current).keys())
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    stack.append((neighbor, path + [neighbor]))
        
        return None  # No path found
    
    def uniform_cost_search(self, start: str, goal: str) -> Optional[SearchResult]:
        """
        Uniform Cost Search algorithm (Dijkstra's algorithm)
        
        Args:
            start: Starting node name
            goal: Destination node name
            
        Returns:
            SearchResult or None if no path found
        """
        if not self.graph.node_exists(start) or not self.graph.node_exists(goal):
            return None
        
        if start == goal:
            return SearchResult([start], 0.0, 0.0, [start])
        
        # Priority queue: (cost, current_node, path)
        pq = [(0.0, start, [start])]
        visited = set()
        nodes_explored = []
        
        while pq:
            cost, current, path = heapq.heappop(pq)
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored.append(current)
            
            if current == goal:
                walking_time = self._calculate_walking_time(cost)
                return SearchResult(path, cost, walking_time, nodes_explored)
            
            for neighbor, edge_cost in self.graph.get_neighbors(current).items():
                if neighbor not in visited:
                    new_cost = cost + edge_cost
                    new_path = path + [neighbor]
                    heapq.heappush(pq, (new_cost, neighbor, new_path))
        
        return None  # No path found
    
    def a_star_search(self, start: str, goal: str) -> Optional[SearchResult]:
        """
        A* Search algorithm with Euclidean heuristic
        
        Args:
            start: Starting node name
            goal: Destination node name
            
        Returns:
            SearchResult or None if no path found
        """
        if not self.graph.node_exists(start) or not self.graph.node_exists(goal):
            return None
        
        if start == goal:
            return SearchResult([start], 0.0, 0.0, [start])
        
        goal_coord = self.graph.get_coordinate(goal)
        if not goal_coord:
            return None
        
        # Priority queue: (f_score, g_score, current_node, path)
        pq = [(0.0, 0.0, start, [start])]
        visited = set()
        nodes_explored = []
        
        while pq:
            f_score, g_score, current, path = heapq.heappop(pq)
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored.append(current)
            
            if current == goal:
                walking_time = self._calculate_walking_time(g_score)
                return SearchResult(path, g_score, walking_time, nodes_explored)
            
            current_coord = self.graph.get_coordinate(current)
            if not current_coord:
                continue
            
            for neighbor, edge_cost in self.graph.get_neighbors(current).items():
                if neighbor not in visited:
                    neighbor_coord = self.graph.get_coordinate(neighbor)
                    if neighbor_coord:
                        new_g_score = g_score + edge_cost
                        h_score = self._euclidean_distance(neighbor_coord, goal_coord)
                        new_f_score = new_g_score + h_score
                        new_path = path + [neighbor]
                        heapq.heappush(pq, (new_f_score, new_g_score, neighbor, new_path))
        
        return None  # No path found
    
    def _calculate_path_distance(self, path: List[str]) -> float:
        """
        Calculate total distance of a path
        
        Args:
            path: List of node names in order
            
        Returns:
            Total distance in meters
        """
        if len(path) < 2:
            return 0.0
        
        total_distance = 0.0
        for i in range(len(path) - 1):
            edge_weight = self.graph.get_edge_weight(path[i], path[i + 1])
            if edge_weight is not None:
                total_distance += edge_weight
            else:
                # Fallback: direct distance calculation
                coord1 = self.graph.get_coordinate(path[i])
                coord2 = self.graph.get_coordinate(path[i + 1])
                if coord1 and coord2:
                    from geopy.distance import geodesic
                    total_distance += geodesic(coord1, coord2).meters
        
        return total_distance
    
    def _calculate_walking_time(self, distance_meters: float) -> float:
        """
        Calculate walking time in minutes
        
        Args:
            distance_meters: Distance in meters
            
        Returns:
            Walking time in minutes
        """
        time_seconds = distance_meters / self.walking_speed
        return time_seconds / 60.0  # Convert to minutes
    
    def _euclidean_distance(self, coord1: Tuple[float, float], 
                           coord2: Tuple[float, float]) -> float:
        """
        Calculate Euclidean distance between two coordinates (heuristic for A*)
        
        Args:
            coord1: (lat, lon) first coordinate
            coord2: (lat, lon) second coordinate
            
        Returns:
            Euclidean distance (approximation in meters)
        """
        lat1, lon1 = coord1
        lat2, lon2 = coord2
        
        # Convert degrees to approximate meters (rough approximation)
        # 1 degree latitude ≈ 111,000 meters
        # 1 degree longitude ≈ 111,000 * cos(latitude) meters
        lat_avg = math.radians((lat1 + lat2) / 2)
        
        lat_diff = (lat2 - lat1) * 111000
        lon_diff = (lon2 - lon1) * 111000 * math.cos(lat_avg)
        
        return math.sqrt(lat_diff**2 + lon_diff**2)
    
    def run_all_algorithms(self, start: str, goal: str) -> Dict[str, Optional[SearchResult]]:
        """
        Run all four algorithms and return results
        
        Args:
            start: Starting node name
            goal: Destination node name
            
        Returns:
            Dictionary with algorithm names as keys and SearchResult as values
        """
        algorithms = {
            'BFS': self.breadth_first_search,
            'DFS': self.depth_first_search,
            'UCS': self.uniform_cost_search,
            'A*': self.a_star_search
        }
        
        results = {}
        for name, algorithm in algorithms.items():
            try:
                results[name] = algorithm(start, goal)
            except Exception as e:
                print(f"Error running {name}: {e}")
                results[name] = None
        
        return results
    
    def compare_algorithms(self, start: str, goal: str) -> None:
        """
        Compare all algorithms and print results
        
        Args:
            start: Starting node name
            goal: Destination node name
        """
        results = self.run_all_algorithms(start, goal)
        
        print(f"\nPathfinding from '{start}' to '{goal}':")
        print("=" * 60)
        
        for algorithm_name, result in results.items():
            print(f"\n{algorithm_name}:")
            if result:
                print(f"  Path: {' -> '.join(result.path)}")
                print(f"  Distance: {result.total_distance:.1f}m")
                print(f"  Walking Time: {result.walking_time:.1f} minutes")
                print(f"  Nodes Explored: {len(result.nodes_explored)}")
            else:
                print("  No path found")


if __name__ == "__main__":
    # Test the pathfinding algorithms
    from campus_graph import create_campus_graph
    
    print("Testing Pathfinding Algorithms...")
    
    # Create campus graph
    graph = create_campus_graph("chanakya_university_map.kml")
    pathfinder = PathfindingAlgorithms(graph)
    
    # Test with available nodes
    nodes = graph.get_nodes()
    if len(nodes) >= 2:
        start = nodes[0]
        goal = nodes[1] if len(nodes) > 1 else nodes[0]
        
        print(f"\nTesting pathfinding from '{start}' to '{goal}'...")
        pathfinder.compare_algorithms(start, goal)
    else:
        print("Not enough nodes in graph for testing")