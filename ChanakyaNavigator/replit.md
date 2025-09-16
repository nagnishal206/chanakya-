# BotBrain - Campus Navigation Assistant

## Overview

BotBrain is a campus navigation assistant specifically designed for Chanakya University. The system provides pathfinding capabilities using multiple search algorithms to help users navigate between campus locations. The application can load campus data from KML files or use a fallback hardcoded campus graph with 16 predefined locations including academic buildings, hostels, sports facilities, and entry/exit points.

The system implements four different pathfinding algorithms (BFS, DFS, UCS, and A*) and provides both command-line interface for navigation queries and visualization capabilities for path display. It calculates real-world distances between locations and provides walking time estimates based on average human walking speed.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Components

**Graph Representation**: The system uses an adjacency list structure to represent the campus as a weighted graph, where nodes represent campus locations and edges represent walkable paths with distances in meters. The graph supports both coordinate-based positioning (from KML files) and fallback hardcoded layouts.

**Algorithm Engine**: Four distinct pathfinding algorithms are implemented as separate methods within a unified PathfindingAlgorithms class:
- Breadth-First Search for unweighted shortest path
- Depth-First Search for path exploration 
- Uniform Cost Search for weighted shortest path
- A* Search with Euclidean heuristic for optimal pathfinding

**Data Loading Strategy**: The system employs a graceful fallback mechanism - it attempts to load campus data from KML files first, and if that fails, automatically switches to a predefined hardcoded graph ensuring the system always remains functional.

**Result Standardization**: All algorithms return results through a standardized SearchResult class containing path, total distance, walking time, and exploration metadata for consistent output formatting.

### Interface Design

**Command-Line Interface**: A menu-driven CLI provides user interaction for location selection, algorithm choice, and result display. The interface includes input validation and user-friendly location listing.

**Visualization System**: NetworkX and Matplotlib integration creates visual representations of the campus graph with path highlighting capabilities, supporting both coordinate-based and spring layout positioning.

### Distance Calculation

**Real-World Metrics**: The system uses geodesic distance calculation via the geopy library for accurate distance measurements between coordinates, with fallback to Euclidean distance for hardcoded graphs.

**Time Estimation**: Walking time calculations assume a standard human walking speed of 1.4 meters per second for practical trip planning.

## External Dependencies

**Geospatial Processing**: 
- fastkml for KML file parsing and landmark extraction
- shapely for geometric operations and coordinate handling
- geopy for accurate geodesic distance calculations

**Graph Operations and Algorithms**:
- networkx for graph data structure support and advanced graph operations
- Custom implementations for BFS, DFS, UCS, and A* search algorithms

**Visualization**:
- matplotlib for graph plotting and path visualization
- pandas for data analysis and comparison table generation

**Data Processing**:
- lxml for XML parsing support in KML processing
- Standard Python libraries (math, collections, heapq) for core algorithm implementations

**File I/O**: The system reads KML files from the local filesystem and generates PNG visualizations, with no external database or API dependencies.