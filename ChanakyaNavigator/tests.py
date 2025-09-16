"""
Tests Module for BotBrain Navigation Assistant
Runs example queries and generates comparison tables
"""

import pandas as pd
import os
from typing import Dict, List
from campus_graph import create_campus_graph, CampusGraph
from search_algorithms import PathfindingAlgorithms, SearchResult
from visualizer import create_visualizer


class BotBrainTester:
    """Tests and benchmarks the BotBrain navigation system"""
    
    def __init__(self, campus_graph: CampusGraph):
        """
        Initialize tester with campus graph
        
        Args:
            campus_graph: CampusGraph instance
        """
        self.graph = campus_graph
        self.pathfinder = PathfindingAlgorithms(campus_graph)
        self.visualizer = create_visualizer(campus_graph)
        
        # Define test queries based on available nodes
        self.test_queries = self._get_test_queries()
    
    def _get_test_queries(self) -> List[tuple]:
        """
        Get test queries based on available nodes in the graph
        
        Returns:
            List of (source, destination) tuples
        """
        nodes = self.graph.get_nodes()
        
        # Try to find the requested test cases or use alternatives
        test_cases = []
        
        # Helper function to find node by partial name match
        def find_node(partial_name: str) -> str:
            partial_lower = partial_name.lower()
            matches = [node for node in nodes if partial_lower in node.lower()]
            return matches[0] if matches else None
        
        # Test case 1: Entry Gate → Faculty Block
        entry = find_node("entry") or find_node("gate")
        faculty = find_node("faculty") or find_node("acad")
        if entry and faculty:
            test_cases.append((entry, faculty))
        
        # Test case 2: Hostel → Food Court 2 (or Food Court 1)
        hostel = find_node("hostel")
        food_court = find_node("food court 2") or find_node("food court 1") or find_node("food")
        if hostel and food_court:
            test_cases.append((hostel, food_court))
        
        # Test case 3: Cricket Ground → Acad 1
        cricket = find_node("cricket")
        acad = find_node("acad 1") or find_node("acad")
        if cricket and acad:
            test_cases.append((cricket, acad))
        
        # If we couldn't find the specific test cases, create alternatives
        if len(test_cases) < 3 and len(nodes) >= 6:
            # Add additional test cases using available nodes
            remaining_nodes = [n for n in nodes if not any(n in case for case in test_cases)]
            
            while len(test_cases) < 3 and len(remaining_nodes) >= 2:
                test_cases.append((remaining_nodes[0], remaining_nodes[1]))
                remaining_nodes = remaining_nodes[2:]
        
        # Ensure we have at least one test case
        if not test_cases and len(nodes) >= 2:
            test_cases.append((nodes[0], nodes[1]))
        
        return test_cases
    
    def run_test_queries(self) -> Dict[str, Dict[str, SearchResult]]:
        """
        Run all test queries with all algorithms
        
        Returns:
            Dictionary mapping query names to algorithm results
        """
        print("🧪 Running BotBrain Test Queries...")
        print("=" * 60)
        
        all_results = {}
        
        for i, (source, destination) in enumerate(self.test_queries, 1):
            query_name = f"Query {i}: {source} → {destination}"
            print(f"\n{query_name}")
            print("-" * 40)
            
            # Run all algorithms for this query
            results = self.pathfinder.run_all_algorithms(source, destination)
            all_results[query_name] = results
            
            # Print summary for each algorithm
            for algorithm, result in results.items():
                if result:
                    print(f"{algorithm:>8}: ✅ Path found - {result.total_distance:.1f}m, "
                          f"{result.walking_time:.1f}min, {len(result.nodes_explored)} nodes explored")
                else:
                    print(f"{algorithm:>8}: ❌ No path found")
        
        return all_results
    
    def generate_comparison_csv(self, results: Dict[str, Dict[str, SearchResult]], 
                               filename: str = "algorithm_comparison.csv") -> str:
        """
        Generate CSV comparison table of algorithm performance
        
        Args:
            results: Test results from run_test_queries
            filename: Output CSV filename
            
        Returns:
            Path to generated CSV file
        """
        print(f"\n📊 Generating comparison table: {filename}")
        
        # Prepare data for DataFrame
        data = []
        
        for query_name, query_results in results.items():
            for algorithm, result in query_results.items():
                if result:
                    row = {
                        'Query': query_name,
                        'Algorithm': algorithm,
                        'Path Found': 'Yes',
                        'Path': ' → '.join(result.path),
                        'Path Length (nodes)': len(result.path),
                        'Distance (m)': round(result.total_distance, 1),
                        'Walking Time (min)': round(result.walking_time, 1),
                        'Nodes Explored': len(result.nodes_explored),
                        'Exploration Order': ' → '.join(result.nodes_explored)
                    }
                else:
                    row = {
                        'Query': query_name,
                        'Algorithm': algorithm,
                        'Path Found': 'No',
                        'Path': 'N/A',
                        'Path Length (nodes)': 0,
                        'Distance (m)': 0,
                        'Walking Time (min)': 0,
                        'Nodes Explored': 0,
                        'Exploration Order': 'N/A'
                    }
                
                data.append(row)
        
        # Create DataFrame and save to CSV
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
        print(f"✅ Comparison table saved to: {filename}")
        return filename
    
    def create_test_visualizations(self, results: Dict[str, Dict[str, SearchResult]]) -> List[str]:
        """
        Create visualizations for test results
        
        Args:
            results: Test results from run_test_queries
            
        Returns:
            List of paths to generated visualization files
        """
        print("\n🎨 Creating test visualizations...")
        
        visualization_files = []
        
        # Create overall campus map
        campus_map = self.visualizer.visualize_campus(save_path="campus_overview.png")
        visualization_files.append(campus_map)
        
        # Create visualization for each successful query
        for i, (query_name, query_results) in enumerate(results.items(), 1):
            # Find the best result (shortest path or UCS result)
            best_result = None
            best_algorithm = None
            
            # Prefer UCS result if available, otherwise shortest path
            if query_results.get('UCS'):
                best_result = query_results['UCS']
                best_algorithm = 'UCS'
            elif query_results.get('A*'):
                best_result = query_results['A*']
                best_algorithm = 'A*'
            else:
                # Find any successful result
                for alg, result in query_results.items():
                    if result:
                        best_result = result
                        best_algorithm = alg
                        break
            
            if best_result:
                filename = f"path_query_{i}.png"
                visualization_path = self.visualizer.visualize_campus(
                    highlighted_path=best_result.path,
                    algorithm_name=f"{best_algorithm} - {query_name}",
                    save_path=filename
                )
                visualization_files.append(visualization_path)
        
        print(f"✅ Created {len(visualization_files)} visualizations")
        return visualization_files
    
    def run_comprehensive_test(self) -> Dict:
        """
        Run comprehensive test suite and generate all outputs
        
        Returns:
            Dictionary with test results and generated files
        """
        print("🚀 Starting Comprehensive BotBrain Test Suite")
        print("=" * 60)
        
        # Print graph information
        self.graph.print_graph_info()
        
        # Run test queries
        results = self.run_test_queries()
        
        if not results:
            print("❌ No test queries could be executed")
            return {}
        
        # Generate comparison CSV
        csv_file = self.generate_comparison_csv(results)
        
        # Create visualizations
        visualization_files = self.create_test_visualizations(results)
        
        # Generate summary report
        self._generate_summary_report(results)
        
        return {
            'test_results': results,
            'csv_file': csv_file,
            'visualization_files': visualization_files
        }
    
    def _generate_summary_report(self, results: Dict[str, Dict[str, SearchResult]]):
        """
        Generate a summary report of test results
        
        Args:
            results: Test results from run_test_queries
        """
        print("\n📋 TEST SUMMARY REPORT")
        print("=" * 60)
        
        total_queries = len(results)
        algorithms = ['BFS', 'DFS', 'UCS', 'A*']
        
        print(f"Total test queries: {total_queries}")
        print(f"Algorithms tested: {', '.join(algorithms)}")
        print()
        
        # Success rate by algorithm
        print("Algorithm Success Rates:")
        for algorithm in algorithms:
            successful = sum(1 for query_results in results.values() 
                           if query_results.get(algorithm) is not None)
            success_rate = (successful / total_queries) * 100 if total_queries > 0 else 0
            print(f"  {algorithm:>3}: {successful}/{total_queries} ({success_rate:.1f}%)")
        
        print()
        
        # Performance comparison for successful paths
        print("Performance Comparison (successful paths only):")
        print(f"{'Algorithm':<8} {'Avg Distance (m)':<15} {'Avg Time (min)':<15} {'Avg Nodes Explored':<20}")
        print("-" * 60)
        
        for algorithm in algorithms:
            successful_results = [query_results[algorithm] for query_results in results.values() 
                                if query_results.get(algorithm) is not None]
            
            if successful_results:
                avg_distance = sum(r.total_distance for r in successful_results) / len(successful_results)
                avg_time = sum(r.walking_time for r in successful_results) / len(successful_results)
                avg_nodes = sum(len(r.nodes_explored) for r in successful_results) / len(successful_results)
                
                print(f"{algorithm:<8} {avg_distance:<15.1f} {avg_time:<15.1f} {avg_nodes:<20.1f}")
            else:
                print(f"{algorithm:<8} {'No successful paths':<15}")


def main():
    """Main function to run the test suite"""
    print("🤖 BotBrain Test Suite - Campus Navigation Assistant")
    print("=" * 65)
    
    # Create campus graph
    print("Loading campus graph...")
    graph = create_campus_graph("chanakya_university_map.kml")
    
    # Create and run tester
    tester = BotBrainTester(graph)
    test_results = tester.run_comprehensive_test()
    
    if test_results:
        print("\n✅ All tests completed successfully!")
        print(f"Generated files:")
        print(f"  - CSV report: {test_results.get('csv_file', 'N/A')}")
        print(f"  - Visualizations: {len(test_results.get('visualization_files', []))} files")
    else:
        print("\n❌ Test suite failed to complete")


if __name__ == "__main__":
    main()