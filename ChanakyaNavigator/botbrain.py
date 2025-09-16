"""
BotBrain CLI - Campus Navigation Assistant for Chanakya University
Command-line interface for pathfinding using various algorithms
"""

import sys
from typing import Optional
from campus_graph import create_campus_graph, CampusGraph
from search_algorithms import PathfindingAlgorithms


class BotBrainCLI:
    """Command-line interface for BotBrain navigation system"""
    
    def __init__(self):
        """Initialize the CLI with campus graph and pathfinding algorithms"""
        print("🤖 BotBrain - Campus Navigation Assistant for Chanakya University")
        print("=" * 65)
        
        # Load campus graph
        print("Loading campus map...")
        self.graph = create_campus_graph("chanakya_university_map.kml")
        self.pathfinder = PathfindingAlgorithms(self.graph)
        
        print("✅ Campus map loaded successfully!")
        self.graph.print_graph_info()
    
    def display_menu(self):
        """Display the main menu"""
        print("\n" + "=" * 65)
        print("🗺️  NAVIGATION MENU")
        print("=" * 65)
        print("1. Find path using specific algorithm")
        print("2. Compare all algorithms")
        print("3. List all locations")
        print("4. Exit")
        print("-" * 65)
    
    def display_algorithm_menu(self):
        """Display algorithm selection menu"""
        print("\n📍 Select Pathfinding Algorithm:")
        print("1. Breadth-First Search (BFS)")
        print("2. Depth-First Search (DFS)")
        print("3. Uniform Cost Search (UCS)")
        print("4. A* Search")
        print("5. Back to main menu")
    
    def get_valid_location(self, prompt: str) -> Optional[str]:
        """
        Get a valid location from user input
        
        Args:
            prompt: Prompt message for user
            
        Returns:
            Valid location name or None if cancelled
        """
        nodes = self.graph.get_nodes()
        
        while True:
            print(f"\n{prompt}")
            print("Available locations:")
            for i, node in enumerate(sorted(nodes), 1):
                print(f"  {i}. {node}")
            
            choice = input("\nEnter location number or name (or 'cancel' to go back): ").strip()
            
            if choice.lower() == 'cancel':
                return None
            
            # Try to parse as number
            try:
                index = int(choice) - 1
                if 0 <= index < len(nodes):
                    return sorted(nodes)[index]
                else:
                    print(f"❌ Invalid number. Please enter 1-{len(nodes)}")
                    continue
            except ValueError:
                pass
            
            # Try to find by name (case-insensitive partial match)
            choice_lower = choice.lower()
            matches = [node for node in nodes if choice_lower in node.lower()]
            
            if len(matches) == 1:
                return matches[0]
            elif len(matches) > 1:
                print(f"❌ Multiple matches found: {', '.join(matches)}")
                print("Please be more specific.")
            else:
                print(f"❌ Location '{choice}' not found.")
    
    def run_single_algorithm(self):
        """Run a single pathfinding algorithm"""
        # Get source location
        source = self.get_valid_location("🚀 Select starting location:")
        if not source:
            return
        
        # Get destination location
        destination = self.get_valid_location("🎯 Select destination:")
        if not destination:
            return
        
        if source == destination:
            print("❌ Source and destination cannot be the same!")
            return
        
        # Get algorithm choice
        self.display_algorithm_menu()
        
        while True:
            try:
                choice = int(input("\nEnter algorithm choice (1-5): "))
                if choice == 5:
                    return
                elif 1 <= choice <= 4:
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-5.")
            except ValueError:
                print("❌ Please enter a valid number.")
        
        algorithms = {
            1: ('BFS', self.pathfinder.breadth_first_search),
            2: ('DFS', self.pathfinder.depth_first_search),
            3: ('UCS', self.pathfinder.uniform_cost_search),
            4: ('A*', self.pathfinder.a_star_search)
        }
        
        algorithm_name, algorithm_func = algorithms[choice]
        
        print(f"\n🔍 Running {algorithm_name} from '{source}' to '{destination}'...")
        print("-" * 65)
        
        result = algorithm_func(source, destination)
        
        if result:
            print(f"✅ Path found using {algorithm_name}!")
            print(f"📍 Path: {' → '.join(result.path)}")
            print(f"📏 Total Distance: {result.total_distance:.1f} meters")
            print(f"⏱️  Walking Time: {result.walking_time:.1f} minutes")
            print(f"🔍 Nodes Explored: {len(result.nodes_explored)}")
            print(f"📊 Exploration Order: {' → '.join(result.nodes_explored)}")
        else:
            print(f"❌ No path found from '{source}' to '{destination}' using {algorithm_name}")
    
    def compare_all_algorithms(self):
        """Compare all pathfinding algorithms"""
        # Get source location
        source = self.get_valid_location("🚀 Select starting location:")
        if not source:
            return
        
        # Get destination location
        destination = self.get_valid_location("🎯 Select destination:")
        if not destination:
            return
        
        if source == destination:
            print("❌ Source and destination cannot be the same!")
            return
        
        print(f"\n🔍 Comparing all algorithms from '{source}' to '{destination}'...")
        print("=" * 80)
        
        results = self.pathfinder.run_all_algorithms(source, destination)
        
        # Create comparison table
        print(f"{'Algorithm':<12} {'Path Found':<12} {'Distance (m)':<12} {'Time (min)':<12} {'Nodes Explored':<15}")
        print("-" * 80)
        
        for algorithm_name, result in results.items():
            if result:
                path_found = "✅ Yes"
                distance = f"{result.total_distance:.1f}"
                time = f"{result.walking_time:.1f}"
                nodes_explored = str(len(result.nodes_explored))
            else:
                path_found = "❌ No"
                distance = "N/A"
                time = "N/A"
                nodes_explored = "N/A"
            
            print(f"{algorithm_name:<12} {path_found:<12} {distance:<12} {time:<12} {nodes_explored:<15}")
        
        # Show detailed path for successful algorithms
        print("\n📍 Detailed Results:")
        print("-" * 50)
        
        for algorithm_name, result in results.items():
            if result:
                print(f"\n{algorithm_name}:")
                print(f"  Path: {' → '.join(result.path)}")
                print(f"  Exploration: {' → '.join(result.nodes_explored)}")
    
    def list_locations(self):
        """List all available locations"""
        nodes = sorted(self.graph.get_nodes())
        print(f"\n📍 Available Locations ({len(nodes)} total):")
        print("-" * 50)
        
        for i, node in enumerate(nodes, 1):
            coord = self.graph.get_coordinate(node)
            neighbors = len(self.graph.get_neighbors(node))
            if coord:
                print(f"{i:2}. {node:<20} ({coord[0]:.6f}, {coord[1]:.6f}) - {neighbors} connections")
            else:
                print(f"{i:2}. {node:<20} - {neighbors} connections")
    
    def run(self):
        """Main CLI loop"""
        while True:
            self.display_menu()
            
            try:
                choice = input("Enter your choice (1-4): ").strip()
                
                if choice == '1':
                    self.run_single_algorithm()
                elif choice == '2':
                    self.compare_all_algorithms()
                elif choice == '3':
                    self.list_locations()
                elif choice == '4':
                    print("\n👋 Thank you for using BotBrain!")
                    print("Safe travels around Chanakya University! 🎓")
                    sys.exit(0)
                else:
                    print("❌ Invalid choice. Please enter 1-4.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
            except Exception as e:
                print(f"❌ An error occurred: {e}")
                print("Please try again.")


def main():
    """Main entry point for BotBrain CLI"""
    try:
        cli = BotBrainCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()