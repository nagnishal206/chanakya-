"""
Visualizer Module for BotBrain Navigation Assistant
Creates graph visualizations using NetworkX and Matplotlib
"""

import matplotlib.pyplot as plt
import networkx as nx
import os
from typing import List, Optional, Tuple
from campus_graph import CampusGraph
from search_algorithms import SearchResult


class CampusVisualizer:
    """Visualizes campus graph and navigation paths"""
    
    def __init__(self, campus_graph: CampusGraph):
        """
        Initialize visualizer with campus graph
        
        Args:
            campus_graph: CampusGraph instance
        """
        self.campus_graph = campus_graph
        self.graph = nx.Graph()
        self._build_networkx_graph()
    
    def _build_networkx_graph(self):
        """Build NetworkX graph from campus graph"""
        # Add all nodes
        for node in self.campus_graph.get_nodes():
            coord = self.campus_graph.get_coordinate(node)
            if coord:
                # Use coordinates as position attributes
                self.graph.add_node(node, pos=coord)
            else:
                self.graph.add_node(node)
        
        # Add all edges
        for node in self.campus_graph.get_nodes():
            neighbors = self.campus_graph.get_neighbors(node)
            for neighbor, weight in neighbors.items():
                if not self.graph.has_edge(node, neighbor):
                    self.graph.add_edge(node, neighbor, weight=weight)
    
    def visualize_campus(self, highlighted_path: Optional[List[str]] = None,
                        algorithm_name: str = "", save_path: str = "campus_map.png",
                        figsize: Tuple[int, int] = (12, 10)) -> str:
        """
        Create visualization of campus graph with optional path highlighting
        
        Args:
            highlighted_path: List of nodes representing a path to highlight
            algorithm_name: Name of algorithm used (for title)
            save_path: Path to save the image
            figsize: Figure size (width, height)
            
        Returns:
            Path to saved image file
        """
        plt.figure(figsize=figsize)
        plt.clf()
        
        # Determine node positions
        pos = self._get_node_positions()
        
        # Set up colors
        node_colors = []
        edge_colors = []
        node_sizes = []
        
        # Color nodes based on path
        path_nodes = set(highlighted_path) if highlighted_path else set()
        start_node = highlighted_path[0] if highlighted_path else None
        end_node = highlighted_path[-1] if highlighted_path else None
        
        for node in self.graph.nodes():
            if node == start_node:
                node_colors.append('#2E8B57')  # Sea green for start
                node_sizes.append(800)
            elif node == end_node:
                node_colors.append('#DC143C')  # Crimson for end
                node_sizes.append(800)
            elif node in path_nodes:
                node_colors.append('#FFD700')  # Gold for path nodes
                node_sizes.append(600)
            else:
                node_colors.append('#87CEEB')  # Sky blue for regular nodes
                node_sizes.append(400)
        
        # Color edges based on path
        path_edges = set()
        if highlighted_path and len(highlighted_path) > 1:
            for i in range(len(highlighted_path) - 1):
                edge = (highlighted_path[i], highlighted_path[i + 1])
                path_edges.add(edge)
                path_edges.add((edge[1], edge[0]))  # Add reverse edge
        
        for edge in self.graph.edges():
            if edge in path_edges:
                edge_colors.append('#FF4500')  # Orange red for path edges
            else:
                edge_colors.append('#696969')  # Dim gray for regular edges
        
        # Draw the graph
        nx.draw_networkx_nodes(self.graph, pos, node_color=node_colors, 
                              node_size=node_sizes, alpha=0.9)
        
        # Draw edges with different widths
        path_edge_list = [edge for edge in self.graph.edges() if edge in path_edges]
        regular_edge_list = [edge for edge in self.graph.edges() if edge not in path_edges]
        
        if regular_edge_list:
            nx.draw_networkx_edges(self.graph, pos, edgelist=regular_edge_list,
                                 edge_color='#696969', width=1, alpha=0.6)
        
        if path_edge_list:
            nx.draw_networkx_edges(self.graph, pos, edgelist=path_edge_list,
                                 edge_color='#FF4500', width=4, alpha=0.9)
        
        # Draw labels
        label_pos = {node: (coord[1], coord[0] + 0.0001) for node, coord in pos.items()}
        nx.draw_networkx_labels(self.graph, label_pos, font_size=8, 
                               font_weight='bold', font_color='black')
        
        # Add title and legend
        title = "Chanakya University Campus Map"
        if algorithm_name and highlighted_path:
            path_str = " → ".join(highlighted_path[:3])
            if len(highlighted_path) > 3:
                path_str += "..."
            title += f"\n{algorithm_name}: {path_str}"
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        
        # Create legend
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], marker='o', color='w', markerfacecolor='#2E8B57', 
                      markersize=12, label='Start Location'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='#DC143C', 
                      markersize=12, label='Destination'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='#FFD700', 
                      markersize=10, label='Path Nodes'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='#87CEEB', 
                      markersize=8, label='Other Locations'),
            Line2D([0], [0], color='#FF4500', linewidth=3, label='Navigation Path'),
            Line2D([0], [0], color='#696969', linewidth=1, label='Available Paths')
        ]
        
        plt.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(0.02, 0.98))
        
        # Set axis properties
        plt.axis('equal')
        plt.grid(True, alpha=0.3)
        plt.xlabel('Longitude', fontsize=10)
        plt.ylabel('Latitude', fontsize=10)
        
        # Add campus info text
        info_text = (f"Campus: Chanakya University\n"
                    f"Locations: {len(self.graph.nodes())}\n"
                    f"Connections: {len(self.graph.edges())}")
        
        plt.text(0.02, 0.02, info_text, transform=plt.gca().transAxes,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray", alpha=0.8),
                fontsize=9, verticalalignment='bottom')
        
        # Save the plot
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        print(f"Campus visualization saved to: {save_path}")
        
        return save_path
    
    def _get_node_positions(self):
        """
        Get node positions for visualization
        
        Returns:
            Dictionary mapping node names to (x, y) coordinates
        """
        pos = {}
        
        # Try to use actual coordinates if available
        coords_available = True
        for node in self.graph.nodes():
            coord = self.campus_graph.get_coordinate(node)
            if coord:
                # Use longitude, latitude as x, y
                pos[node] = (coord[1], coord[0])
            else:
                coords_available = False
                break
        
        # Fall back to spring layout if coordinates not available
        if not coords_available:
            print("Using spring layout for node positioning")
            pos = nx.spring_layout(self.graph, k=3, iterations=50, seed=42)
        
        return pos
    
    def visualize_path_comparison(self, results: dict, source: str, destination: str,
                                save_path: str = "path_comparison.png",
                                figsize: Tuple[int, int] = (16, 12)) -> str:
        """
        Create a comparison visualization of multiple algorithm results
        
        Args:
            results: Dictionary mapping algorithm names to SearchResult objects
            source: Source node name
            destination: Destination node name
            save_path: Path to save the image
            figsize: Figure size (width, height)
            
        Returns:
            Path to saved image file
        """
        # Filter successful results
        successful_results = {name: result for name, result in results.items() 
                             if result is not None}
        
        if not successful_results:
            print("No successful paths to visualize")
            return save_path
        
        # Create subplots
        num_algorithms = len(successful_results)
        cols = 2
        rows = (num_algorithms + 1) // 2
        
        fig, axes = plt.subplots(rows, cols, figsize=figsize)
        if num_algorithms == 1:
            axes = [axes]
        elif rows == 1:
            axes = [axes]
        else:
            axes = axes.flatten()
        
        # Get node positions (same for all subplots)
        pos = self._get_node_positions()
        
        for idx, (algorithm_name, result) in enumerate(successful_results.items()):
            ax = axes[idx]
            
            # Set up colors for this subplot
            node_colors = []
            path_nodes = set(result.path)
            
            for node in self.graph.nodes():
                if node == source:
                    node_colors.append('#2E8B57')  # Sea green for start
                elif node == destination:
                    node_colors.append('#DC143C')  # Crimson for end
                elif node in path_nodes:
                    node_colors.append('#FFD700')  # Gold for path nodes
                else:
                    node_colors.append('#E6E6FA')  # Lavender for other nodes
            
            # Draw graph
            nx.draw_networkx_nodes(self.graph, pos, ax=ax, node_color=node_colors,
                                 node_size=300, alpha=0.8)
            
            # Draw regular edges
            nx.draw_networkx_edges(self.graph, pos, ax=ax, edge_color='lightgray',
                                 width=0.5, alpha=0.5)
            
            # Draw path edges
            path_edges = []
            for i in range(len(result.path) - 1):
                if self.graph.has_edge(result.path[i], result.path[i + 1]):
                    path_edges.append((result.path[i], result.path[i + 1]))
            
            if path_edges:
                nx.draw_networkx_edges(self.graph, pos, edgelist=path_edges, ax=ax,
                                     edge_color='red', width=2, alpha=0.8)
            
            # Draw labels
            nx.draw_networkx_labels(self.graph, pos, ax=ax, font_size=6,
                                   font_weight='bold')
            
            # Set subplot title
            ax.set_title(f"{algorithm_name}\n"
                        f"Distance: {result.total_distance:.1f}m, "
                        f"Time: {result.walking_time:.1f}min\n"
                        f"Nodes Explored: {len(result.nodes_explored)}",
                        fontsize=10, fontweight='bold')
            ax.axis('equal')
            ax.grid(True, alpha=0.3)
        
        # Hide unused subplots
        for idx in range(num_algorithms, len(axes)):
            axes[idx].axis('off')
        
        # Add main title
        fig.suptitle(f"Pathfinding Algorithm Comparison\n{source} → {destination}",
                    fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight',
                   facecolor='white', edgecolor='none')
        print(f"Path comparison visualization saved to: {save_path}")
        
        return save_path
    
    def save_path_visualization(self, path: List[str], algorithm_name: str,
                              filename: str = "path.png") -> str:
        """
        Save a path visualization (required by project specs)
        
        Args:
            path: List of nodes in the path
            algorithm_name: Name of the algorithm used
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        return self.visualize_campus(highlighted_path=path, 
                                   algorithm_name=algorithm_name,
                                   save_path=filename)


def create_visualizer(campus_graph: CampusGraph) -> CampusVisualizer:
    """
    Factory function to create a campus visualizer
    
    Args:
        campus_graph: CampusGraph instance
        
    Returns:
        CampusVisualizer instance
    """
    return CampusVisualizer(campus_graph)


if __name__ == "__main__":
    # Test the visualizer
    from campus_graph import create_campus_graph
    from search_algorithms import PathfindingAlgorithms
    
    print("Testing Campus Visualizer...")
    
    # Create campus graph and visualizer
    graph = create_campus_graph("chanakya_university_map.kml")
    visualizer = create_visualizer(graph)
    
    # Create basic campus visualization
    visualizer.visualize_campus(save_path="test_campus.png")
    
    # Test with a path if we have enough nodes
    nodes = graph.get_nodes()
    if len(nodes) >= 2:
        pathfinder = PathfindingAlgorithms(graph)
        result = pathfinder.breadth_first_search(nodes[0], nodes[1])
        
        if result:
            visualizer.visualize_campus(highlighted_path=result.path,
                                      algorithm_name="BFS",
                                      save_path="test_path.png")
            print(f"Test visualizations created!")
        else:
            print("No path found for testing")
    else:
        print("Not enough nodes for path testing")