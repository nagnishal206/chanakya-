"""
Campus Graph Module for BotBrain Navigation Assistant
Handles KML parsing, coordinate extraction, and graph construction
"""

import os
import math
from typing import Dict, List, Tuple, Optional
from geopy.distance import geodesic
from fastkml import kml
from shapely.geometry import Point as ShapelyPoint


class CampusGraph:
    """
    Handles campus graph creation from KML files or fallback hardcoded data
    """
    
    def __init__(self, kml_file_path: Optional[str] = None):
        """
        Initialize campus graph from KML file or use fallback data
        
        Args:
            kml_file_path: Path to KML file, if None uses hardcoded fallback
        """
        self.nodes = {}  # node_name -> (lat, lon)
        self.graph = {}  # adjacency list: node_name -> {neighbor: distance_in_meters}
        
        if kml_file_path and os.path.exists(kml_file_path):
            try:
                self._load_from_kml(kml_file_path)
                print(f"Loaded campus graph from KML file: {kml_file_path}")
            except Exception as e:
                print(f"Error loading KML file: {e}")
                print("Falling back to hardcoded campus graph...")
                self._load_fallback_graph()
        else:
            print("No KML file provided or file not found. Using hardcoded campus graph...")
            self._load_fallback_graph()
    
    def _iter_features(self, obj):
        """
        Robust compatibility helper to iterate features across fastkml versions
        
        Args:
            obj: KML object with features attribute
            
        Returns:
            List of features
        """
        # Handle different fastkml types explicitly
        from fastkml import kml
        
        if hasattr(obj, 'features'):
            feats = getattr(obj, 'features', None)
            if feats is None:
                return []
            # Handle both callable and list-like features
            features_list = list(feats() if callable(feats) else feats)
            return features_list
        return []
    
    def _gather_placemarks(self, root):
        """
        Robustly gather all placemarks from KML structure with detailed diagnostics
        
        Args:
            root: KML root object
            
        Returns:
            List of all placemarks found
        """
        from fastkml import kml
        
        placemarks = []
        visited = set()
        stack = [(root, "root")]
        
        print(f"Starting KML traversal from {type(root).__name__}")
        
        while stack:
            obj, path = stack.pop()
            obj_id = id(obj)
            
            # Avoid infinite loops
            if obj_id in visited:
                continue
            visited.add(obj_id)
            
            obj_type = type(obj).__name__
            print(f"Processing {obj_type} at path: {path}")
            
            # Check if this is a Placemark with geometry
            if (hasattr(obj, 'geometry') and obj.geometry is not None and 
                hasattr(obj, 'name') and obj.name):
                print(f"  Found Placemark: {obj.name} with {obj.geometry.geom_type}")
                placemarks.append(obj)
            
            # Add child features to stack for processing
            child_features = self._iter_features(obj)
            print(f"  Found {len(child_features)} child features")
            
            for i, child in enumerate(child_features):
                child_path = f"{path}/{type(child).__name__}_{i}"
                stack.append((child, child_path))
        
        print(f"Total placemarks found: {len(placemarks)}")
        return placemarks
    
    def _parse_kml_fastkml(self, kml_file_path: str):
        """Try parsing with fastkml"""
        try:
            with open(kml_file_path, 'r', encoding='utf-8') as f:
                doc_content = f.read()
            
            k = kml.KML()
            k.from_string(doc_content.encode('utf-8'))
            
            # Extract features from the KML document with recursive traversal
            top_level_features = self._iter_features(k)
            if top_level_features:
                document = top_level_features[0]
                # Get all placemarks using recursive traversal
                return self._gather_placemarks(document)
        except Exception as e:
            print(f"fastkml parsing error: {e}")
        
        return []
    
    def _parse_kml_lxml(self, kml_file_path: str):
        """Parse KML directly using lxml as fallback"""
        try:
            from lxml import etree
            
            # Parse the KML file
            with open(kml_file_path, 'r', encoding='utf-8') as f:
                tree = etree.parse(f)
            
            # Define namespace
            ns = {'kml': 'http://www.opengis.net/kml/2.2'}
            
            placemarks = []
            
            # Find all Placemark elements
            placemark_elements = tree.xpath('//kml:Placemark', namespaces=ns)
            print(f"Found {len(placemark_elements)} placemark elements via lxml")
            
            for pm_elem in placemark_elements:
                name_elem = pm_elem.find('.//kml:name', ns)
                point_elem = pm_elem.find('.//kml:Point/kml:coordinates', ns)
                linestring_elem = pm_elem.find('.//kml:LineString/kml:coordinates', ns)
                
                if name_elem is not None and name_elem.text:
                    name = name_elem.text.strip()
                    
                    # Create a simple placemark-like object
                    class SimplePlacemark:
                        def __init__(self, name, coords, geom_type):
                            self.name = name
                            self.coordinates = coords
                            self.geom_type = geom_type
                    
                    if point_elem is not None and point_elem.text:
                        # Parse point coordinates (lon,lat,alt)
                        coords_text = point_elem.text.strip()
                        coords = coords_text.split(',')
                        if len(coords) >= 2:
                            try:
                                lon, lat = float(coords[0]), float(coords[1])
                                placemarks.append(SimplePlacemark(name, [(lon, lat)], 'Point'))
                                print(f"  Point: {name} at ({lat}, {lon})")
                            except ValueError:
                                continue
                    
                    elif linestring_elem is not None and linestring_elem.text:
                        # Parse linestring coordinates
                        coords_text = linestring_elem.text.strip()
                        coord_pairs = []
                        for coord_str in coords_text.split():
                            coords = coord_str.split(',')
                            if len(coords) >= 2:
                                try:
                                    lon, lat = float(coords[0]), float(coords[1])
                                    coord_pairs.append((lon, lat))
                                except ValueError:
                                    continue
                        
                        if len(coord_pairs) >= 2:
                            placemarks.append(SimplePlacemark(name, coord_pairs, 'LineString'))
                            print(f"  LineString: {name} with {len(coord_pairs)} points")
            
            return placemarks
            
        except Exception as e:
            print(f"lxml parsing error: {e}")
            return []
    
    def _load_from_kml(self, kml_file_path: str):
        """
        Parse KML file to extract landmarks and paths
        
        Args:
            kml_file_path: Path to the KML file
        """
        try:
            # Try fastkml first, fall back to lxml direct parsing
            placemarks = self._parse_kml_fastkml(kml_file_path)
            
            if not placemarks:
                print("fastkml parsing failed, trying direct lxml parsing...")
                placemarks = self._parse_kml_lxml(kml_file_path)
            
        except Exception as e:
            print(f"All KML parsing methods failed: {e}")
            placemarks = []
        
        # Process placemarks (moved out of except block)
        point_landmarks = {}
        path_connections = []
        
        for placemark in placemarks:
            # Handle both fastkml objects and simple objects from lxml parser
            if hasattr(placemark, 'geometry') and placemark.geometry:
                # fastkml object
                if placemark.geometry.geom_type == 'Point':
                    coords = list(placemark.geometry.coords)
                    if coords:
                        lon, lat = coords[0][:2]  # ignore altitude
                        name = placemark.name.strip()
                        point_landmarks[name] = (lat, lon)
                
                elif placemark.geometry.geom_type == 'LineString':
                    coords = list(placemark.geometry.coords)
                    if coords and len(coords) >= 2:
                        path_connections.append({
                            'name': placemark.name.strip(),
                            'coordinates': [(lat, lon) for lon, lat, *_ in coords]
                        })
            
            elif hasattr(placemark, 'geom_type'):
                # Simple object from lxml parser
                if placemark.geom_type == 'Point':
                    coords = placemark.coordinates
                    if coords:
                        lon, lat = coords[0][:2]
                        name = placemark.name.strip()
                        point_landmarks[name] = (lat, lon)
                
                elif placemark.geom_type == 'LineString':
                    coords = placemark.coordinates
                    if coords and len(coords) >= 2:
                        path_connections.append({
                            'name': placemark.name.strip(),
                            'coordinates': [(lat, lon) for lon, lat in coords]
                        })
        
        # Store landmarks
        self.nodes = point_landmarks
        
        # Create graph adjacency list with all nodes
        for node in self.nodes:
            self.graph[node] = {}
        
        # Process path connections to create edges
        self._create_edges_from_paths(path_connections)
        
        # If no path connections found, create a basic connectivity based on proximity
        if not any(self.graph.values()):
            self._create_proximity_based_edges()
        
        if not self.nodes:
            raise ValueError("No valid landmarks found in KML file")
    
    def _create_edges_from_paths(self, path_connections: List[Dict]):
        """
        Create graph edges from path LineStrings in KML
        
        Args:
            path_connections: List of path data with coordinates
        """
        for path in path_connections:
            coords = path['coordinates']
            
            # For each segment in the path, find nearest landmarks and connect them
            for i in range(len(coords) - 1):
                start_coord = coords[i]
                end_coord = coords[i + 1]
                
                # Find nearest landmarks to start and end points
                start_landmark = self._find_nearest_landmark(start_coord)
                end_landmark = self._find_nearest_landmark(end_coord)
                
                if start_landmark and end_landmark and start_landmark != end_landmark:
                    distance = self._calculate_distance(
                        self.nodes[start_landmark], 
                        self.nodes[end_landmark]
                    )
                    
                    # Add bidirectional edge
                    self.graph[start_landmark][end_landmark] = distance
                    self.graph[end_landmark][start_landmark] = distance
    
    def _find_nearest_landmark(self, coord: Tuple[float, float], max_distance: float = 200) -> Optional[str]:
        """
        Find the nearest landmark to a given coordinate
        
        Args:
            coord: (lat, lon) coordinate
            max_distance: Maximum distance in meters to consider
            
        Returns:
            Name of nearest landmark or None
        """
        min_distance = float('inf')
        nearest_landmark = None
        
        for landmark, landmark_coord in self.nodes.items():
            distance = self._calculate_distance(coord, landmark_coord)
            if distance < min_distance and distance <= max_distance:
                min_distance = distance
                nearest_landmark = landmark
        
        return nearest_landmark
    
    def _create_proximity_based_edges(self, max_distance: float = 400):
        """
        Create edges between landmarks based on proximity when no paths are defined
        
        Args:
            max_distance: Maximum distance in meters to create connections
        """
        landmarks = list(self.nodes.keys())
        
        for i, landmark1 in enumerate(landmarks):
            for landmark2 in landmarks[i + 1:]:
                distance = self._calculate_distance(
                    self.nodes[landmark1], 
                    self.nodes[landmark2]
                )
                
                if distance <= max_distance:
                    self.graph[landmark1][landmark2] = distance
                    self.graph[landmark2][landmark1] = distance
    
    def _load_fallback_graph(self):
        """
        Load hardcoded campus graph with 16 predefined nodes
        """
        # Hardcoded coordinates (approximate locations for Chanakya University)
        fallback_nodes = {
            "Entry Gate": (13.2200, 77.7540),
            "Exit Gate": (13.2201, 77.7550),
            "Check Post 1": (13.2213, 77.7551),
            "Check Post 2": (13.2214, 77.7552),
            "Flag Post": (13.2217, 77.7549),
            "Acad 1": (13.2222, 77.7554),
            "Acad 2": (13.2234, 77.7559),
            "Faculty Block": (13.2225, 77.7556),
            "Bridge": (13.2240, 77.7565),
            "Food Court 1": (13.2251, 77.7573),
            "Food Court 2": (13.2250, 77.7575),
            "Hostel": (13.2245, 77.7590),
            "Cricket Ground": (13.2289, 77.7571),
            "Volleyball Court": (13.2287, 77.7586),
            "Tennis Court": (13.2284, 77.7584),
            "Football Ground": (13.2281, 77.7564)
        }
        
        self.nodes = fallback_nodes
        
        # Create adjacency list
        for node in self.nodes:
            self.graph[node] = {}
        
        # Define connections with approximate distances (in meters)
        connections = [
            ("Entry Gate", "Exit Gate", 120),
            ("Entry Gate", "Check Post 1", 180),
            ("Exit Gate", "Check Post 2", 150),
            ("Check Post 1", "Flag Post", 100),
            ("Check Post 2", "Flag Post", 110),
            ("Flag Post", "Acad 1", 160),
            ("Flag Post", "Faculty Block", 140),
            ("Acad 1", "Acad 2", 180),
            ("Acad 1", "Faculty Block", 120),
            ("Acad 2", "Bridge", 200),
            ("Faculty Block", "Bridge", 220),
            ("Bridge", "Food Court 1", 250),
            ("Bridge", "Food Court 2", 280),
            ("Food Court 1", "Food Court 2", 80),
            ("Food Court 1", "Hostel", 300),
            ("Food Court 2", "Hostel", 250),
            ("Hostel", "Cricket Ground", 380),
            ("Cricket Ground", "Volleyball Court", 200),
            ("Cricket Ground", "Tennis Court", 180),
            ("Cricket Ground", "Football Ground", 150),
            ("Volleyball Court", "Tennis Court", 100),
            ("Tennis Court", "Football Ground", 220),
            ("Football Ground", "Bridge", 350),
            ("Acad 2", "Food Court 1", 300),
            ("Faculty Block", "Food Court 1", 320)
        ]
        
        # Add bidirectional edges
        for node1, node2, distance in connections:
            self.graph[node1][node2] = distance
            self.graph[node2][node1] = distance
    
    def _calculate_distance(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        
        Args:
            coord1: (lat, lon) first coordinate
            coord2: (lat, lon) second coordinate
            
        Returns:
            Distance in meters
        """
        return geodesic(coord1, coord2).meters
    
    def get_nodes(self) -> List[str]:
        """Get list of all node names"""
        return list(self.nodes.keys())
    
    def get_neighbors(self, node: str) -> Dict[str, float]:
        """Get neighbors of a node with distances"""
        return self.graph.get(node, {})
    
    def get_coordinate(self, node: str) -> Optional[Tuple[float, float]]:
        """Get coordinates of a node"""
        return self.nodes.get(node)
    
    def node_exists(self, node: str) -> bool:
        """Check if a node exists in the graph"""
        return node in self.nodes
    
    def get_edge_weight(self, node1: str, node2: str) -> Optional[float]:
        """Get distance between two connected nodes"""
        return self.graph.get(node1, {}).get(node2)
    
    def is_connected(self, node1: str, node2: str) -> bool:
        """Check if two nodes are directly connected"""
        return node2 in self.graph.get(node1, {})
    
    def print_graph_info(self):
        """Print graph statistics and information"""
        print(f"\nCampus Graph Information:")
        print(f"Total landmarks: {len(self.nodes)}")
        print(f"Total connections: {sum(len(neighbors) for neighbors in self.graph.values()) // 2}")
        print(f"\nLandmarks:")
        for node in sorted(self.nodes.keys()):
            coord = self.nodes[node]
            neighbors = len(self.graph[node])
            print(f"  {node}: {coord} ({neighbors} connections)")


def create_campus_graph(kml_file_path: Optional[str] = None) -> CampusGraph:
    """
    Factory function to create a campus graph
    
    Args:
        kml_file_path: Path to KML file, if None uses hardcoded fallback
        
    Returns:
        CampusGraph instance
    """
    return CampusGraph(kml_file_path)


if __name__ == "__main__":
    # Test the campus graph creation
    print("Testing Campus Graph Creation...")
    
    # Test with KML file
    graph = create_campus_graph("chanakya_university_map.kml")
    graph.print_graph_info()
    
    # Test with fallback
    print("\n" + "="*50)
    print("Testing Fallback Graph...")
    fallback_graph = create_campus_graph()
    fallback_graph.print_graph_info()