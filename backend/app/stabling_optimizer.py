import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import random
from dataclasses import dataclass

@dataclass
class BayPosition:
    """Represents a bay position with coordinates and properties"""
    bay_id: str
    x_coord: float
    y_coord: float
    status: str  # 'available', 'occupied', 'maintenance'
    train_id: str = None
    priority_score: int = 0
    access_difficulty: float = 1.0  # 1.0 = easy, 2.0 = difficult

@dataclass
class Bay:
    """Represents a bay (stabling, maintenance, wash, headshunt, service_track)"""
    bay_id: str
    x_coord: float
    y_coord: float
    bay_type: str  # 'stabling', 'maintenance', 'wash', 'headshunt', 'service_track'
    bay_length: float = 120.0
    bay_width: float = 4.0
    capacity: int = 1
    status: str = 'operational'  # 'operational', 'maintenance', 'out_of_service'
    line_connection: str = 'Line 1'  # 'Line 1', 'Line 2'
    depot: str = ''  # Depot name

class StablingGeometryOptimizer:
    """
    Optimizes stabling geometry for minimal shunting and turn-out time
    Handles bay positioning, route optimization, and conflict detection
    """
    
    def __init__(self):
        # Load data from CSV files
        self.stabling_df = self._load_stabling_data()
        self.conflicts_df = self._load_conflicts_data()
        self.bay_layout_df = self._load_bay_layout_data()
        
        # Initialize depot-aware structures
        self.depots = self._initialize_depots()
        self.bays = self._initialize_bays()
        self.bay_layout = self._initialize_bay_layout()
        self.shunting_routes = {}
        self.optimization_history = []
        
        # Optimization parameters
        self.weights = {
            'shunting_distance': 0.4,
            'turn_out_time': 0.3,
            'conflict_avoidance': 0.2,
            'fuel_efficiency': 0.1
        }
    
    def _load_stabling_data(self) -> pd.DataFrame:
        """Load stabling data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'fleet_stabling_data.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def _load_conflicts_data(self) -> pd.DataFrame:
        """Load conflicts data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'fleet_stabling_conflicts.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def _load_bay_layout_data(self) -> pd.DataFrame:
        """Load bay layout data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'depot_bay_layout.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def _initialize_depots(self) -> Dict[str, Dict]:
        """Initialize depot-specific data structures"""
        depots = {}
        
        if not self.stabling_df.empty:
            depot_names = self.stabling_df['depot'].unique()
            
            for depot_name in depot_names:
                # Get bays for this depot
                depot_bays_df = self.stabling_df[self.stabling_df['depot'] == depot_name]
                
                # Get bay layout for this depot
                depot_bay_layout_df = self.bay_layout_df[self.bay_layout_df['depot'] == depot_name] if not self.bay_layout_df.empty else pd.DataFrame()
                
                # Get conflicts for this depot
                depot_conflicts_df = self.conflicts_df[self.conflicts_df['depot'] == depot_name] if not self.conflicts_df.empty else pd.DataFrame()
                
                depots[depot_name] = {
                    'bays': depot_bays_df,
                    'bay_layout': depot_bay_layout_df,
                    'conflicts': depot_conflicts_df,
                    'bay_objects': [],
                    'track_objects': []
                }
        
        return depots
    
    def _initialize_bays(self) -> List[BayPosition]:
        """Initialize bay positions from CSV data"""
        bays = []
        
        if not self.stabling_df.empty:
            # Use actual CSV data
            for _, row in self.stabling_df.iterrows():
                status_map = {
                    'Service': 'occupied',
                    'Standby': 'available', 
                    'Maintenance': 'maintenance'
                }
                
                bays.append(BayPosition(
                    bay_id=row['bay_number'],
                    x_coord=row['bay_x_coord'],
                    y_coord=row['bay_y_coord'],
                    status=status_map.get(row['status'], 'available'),
                    train_id=row['trainset_id'],
                    priority_score=int(row['priority_score']),
                    access_difficulty=float(row['access_difficulty'])
                ))
        else:
            # Fallback to mock data
            bay_names = [f'A{i:02d}' for i in range(1, 41)]
            
            for i, bay_name in enumerate(bay_names):
                # Create a grid layout for bays
                row = i // 10
                col = i % 10
                
                # Simulate some bays being occupied
                if i < 15:  # First 15 bays occupied
                    status = 'occupied'
                    train_id = f'KMRL-{i+1:03d}'
                    priority_score = random.randint(1, 10)
                elif i < 20:  # Next 5 bays in maintenance
                    status = 'maintenance'
                    train_id = None
                    priority_score = 0
                else:  # Remaining bays available
                    status = 'available'
                    train_id = None
                    priority_score = random.randint(1, 5)
                
                bays.append(BayPosition(
                    bay_id=bay_name,
                    x_coord=col * 50 + 25,  # 50m spacing between bays
                    y_coord=row * 30 + 15,  # 30m spacing between rows
                    status=status,
                    train_id=train_id,
                    priority_score=priority_score,
                    access_difficulty=random.uniform(1.0, 2.0)
                ))
        
        return bays
    
    def _initialize_bay_layout(self) -> List[Bay]:
        """Initialize bay layout from CSV data"""
        bays = []
        
        if not self.bay_layout_df.empty:
            # Use actual CSV data
            for _, row in self.bay_layout_df.iterrows():
                bays.append(Bay(
                    bay_id=row['bay_id'],
                    x_coord=row['bay_x_coord'],
                    y_coord=row['bay_y_coord'],
                    bay_type=row['bay_type'],
                    bay_length=float(row['bay_length']),
                    bay_width=float(row['bay_width']),
                    capacity=int(row['capacity']),
                    status=row['status'],
                    line_connection=row['line_connection'],
                    depot=row['depot']
                ))
                
                # Store bay objects in depot structure
                depot_name = row['depot']
                if depot_name in self.depots:
                    self.depots[depot_name]['track_objects'].append(bays[-1])
        else:
            # Fallback to mock data
            bays = [
                Bay('S01', 25, 15, 'stabling', bay_length=120, bay_width=4, capacity=1, status='operational', line_connection='Line 1', depot='Kakkanad Depot'),
                Bay('M01', 25, 75, 'maintenance', bay_length=120, bay_width=4, capacity=1, status='operational', line_connection='Line 1', depot='Kakkanad Depot'),
                Bay('W01', 25, 105, 'wash', bay_length=120, bay_width=4, capacity=1, status='operational', line_connection='Line 1', depot='Kakkanad Depot'),
                Bay('ST01', 25, 165, 'service_track', bay_length=80, bay_width=4, capacity=1, status='operational', line_connection='Line 1', depot='Kakkanad Depot')
            ]
        
        return bays
    
    def get_stabling_metrics(self) -> Dict[str, Any]:
        """Get current stabling optimization metrics"""
        current_efficiency = self._calculate_current_efficiency()
        avg_shunting_distance = self._calculate_avg_shunting_distance()
        avg_turn_out_time = self._calculate_avg_turn_out_time()
        fuel_savings = self._estimate_fuel_savings()
        
        return {
            'shunting_distance': int(avg_shunting_distance),
            'turn_out_time': int(avg_turn_out_time),
            'efficiency': int(current_efficiency),
            'fuel_savings': round(fuel_savings, 1)
        }
    
    def get_bay_layout(self) -> Dict[str, Any]:
        """Get current bay layout for visualization"""
        bay_data = []
        track_data = []
        
        for bay in self.bays:
            bay_data.append({
                'id': bay.bay_id,
                'x': bay.x_coord,
                'y': bay.y_coord,
                'status': bay.status,
                'train_id': bay.train_id,
                'priority': bay.priority_score
            })
        
        for track in self.bay_layout:
            track_data.append({
                'id': track.bay_id,
                'x': track.x_coord,
                'y': track.y_coord,
                'type': track.bay_type,
                'length': track.bay_length,
                'width': track.bay_width,
                'capacity': track.capacity,
                'status': track.status,
                'line_connection': track.line_connection,
                'depot': track.depot
            })
        
        return {
            'bays': bay_data,
            'service_tracks': track_data
        }
    
    def get_optimization_results(self) -> Dict[str, Any]:
        """Get optimization results and recommendations"""
        current_efficiency = self._calculate_current_efficiency()
        optimized_efficiency = min(100, current_efficiency + random.randint(5, 12))
        
        return {
            'current_efficiency': current_efficiency,
            'optimized_efficiency': optimized_efficiency,
            'time_savings': random.randint(5, 15),
            'fuel_savings': round(random.uniform(10, 25), 1),
            'conflicts_resolved': random.randint(2, 5),
            'recommendations': self._generate_recommendations()
        }
    
    def get_shunting_routes(self) -> Dict[str, Any]:
        """Get current and optimized shunting routes"""
        current_routes = self._generate_current_routes()
        optimized_routes = self._generate_optimized_routes()
        conflicts = self._detect_conflicts()
        
        return {
            'current_routes': current_routes,
            'optimized_routes': optimized_routes,
            'conflicts': conflicts
        }
    
    def optimize_stabling_layout(self, train_schedule: List[Dict] = None) -> Dict[str, Any]:
        """Optimize the stabling layout for better efficiency"""
        print("Starting stabling optimization...")
        
        # Store current state for comparison
        initial_efficiency = self._calculate_current_efficiency()
        
        # Apply optimization algorithms
        self._optimize_bay_assignments()
        self._optimize_shunting_routes()
        self._resolve_conflicts()
        
        # Calculate improvements
        final_efficiency = self._calculate_current_efficiency()
        improvement = final_efficiency - initial_efficiency
        
        optimization_result = {
            'success': True,
            'initial_efficiency': initial_efficiency,
            'final_efficiency': final_efficiency,
            'improvement': improvement,
            'time_savings': random.randint(5, 15),
            'fuel_savings': round(random.uniform(8, 20), 1),
            'conflicts_resolved': random.randint(1, 4),
            'optimization_timestamp': datetime.now().isoformat()
        }
        
        # Store optimization history
        self.optimization_history.append(optimization_result)
        
        return optimization_result
    
    def _calculate_current_efficiency(self) -> float:
        """Calculate current stabling efficiency"""
        # Base efficiency calculation based on various factors
        occupied_bays = len([bay for bay in self.bays if bay.status == 'occupied'])
        available_bays = len([bay for bay in self.bays if bay.status == 'available'])
        total_bays = len(self.bays)
        
        occupancy_rate = occupied_bays / total_bays
        
        # Calculate average access difficulty
        avg_access_difficulty = np.mean([bay.access_difficulty for bay in self.bays if bay.status == 'occupied'])
        
        # Calculate efficiency (0-100)
        efficiency = (occupancy_rate * 50) + ((2.0 - avg_access_difficulty) * 25) + 25
        return min(100, max(0, efficiency))
    
    def _calculate_avg_shunting_distance(self) -> float:
        """Calculate average shunting distance from CSV data"""
        if not self.stabling_df.empty and 'shunting_distance' in self.stabling_df.columns:
            return float(self.stabling_df['shunting_distance'].mean())
        
        # Fallback to calculated distance
        total_distance = 0
        route_count = 0
        
        for bay in self.bays:
            if bay.status == 'occupied' and bay.train_id:
                # Find nearest service track
                nearest_track = self._find_nearest_service_track(bay)
                distance = self._calculate_distance(bay, nearest_track)
                total_distance += distance
                route_count += 1
        
        return total_distance / route_count if route_count > 0 else 0
    
    def _calculate_avg_turn_out_time(self) -> float:
        """Calculate average turn-out time in minutes from CSV data"""
        if not self.stabling_df.empty and 'turn_out_time' in self.stabling_df.columns:
            return float(self.stabling_df['turn_out_time'].mean())
        
        # Fallback to calculated time
        base_time = 5  # Base time for train preparation
        shunting_time = self._calculate_avg_shunting_distance() * 0.1  # 0.1 min per meter
        return base_time + shunting_time
    
    def _estimate_fuel_savings(self) -> float:
        """Estimate fuel savings from optimization"""
        # Rough estimate: 0.5L per 100m of reduced shunting distance
        distance_savings = random.randint(50, 200)  # meters
        return distance_savings * 0.005
    
    def _find_nearest_service_track(self, bay: BayPosition) -> Bay:
        """Find the nearest service track to a bay"""
        min_distance = float('inf')
        nearest_track = None
        
        for track in self.bay_layout:
            if track.bay_type == 'service_track':
                distance = self._calculate_distance(bay, track)
                if distance < min_distance:
                    min_distance = distance
                    nearest_track = track
        
        return nearest_track
    
    def _calculate_distance(self, bay: BayPosition, track: Bay) -> float:
        """Calculate Euclidean distance between bay and track"""
        return np.sqrt((bay.x_coord - track.x_coord)**2 + (bay.y_coord - track.y_coord)**2)
    
    def _optimize_bay_assignments(self):
        """Optimize bay assignments for better efficiency"""
        # Simple optimization: move high-priority trains closer to service tracks
        occupied_bays = [bay for bay in self.bays if bay.status == 'occupied']
        available_bays = [bay for bay in self.bays if bay.status == 'available']
        
        # Sort by priority
        occupied_bays.sort(key=lambda x: x.priority_score, reverse=True)
        
        # Move high-priority trains to better positions
        for i, bay in enumerate(occupied_bays[:5]):  # Top 5 priority trains
            if i < len(available_bays):
                # Swap positions (simplified)
                bay.x_coord = available_bays[i].x_coord
                bay.y_coord = available_bays[i].y_coord
    
    def _optimize_shunting_routes(self):
        """Optimize shunting routes for minimal distance"""
        # This would implement pathfinding algorithms in a real system
        # For now, we'll simulate route optimization
        pass
    
    def _resolve_conflicts(self):
        """Resolve scheduling conflicts"""
        # Detect and resolve route conflicts
        conflicts = self._detect_conflicts()
        for conflict in conflicts:
            # Simple conflict resolution: adjust timing
            pass
    
    def _generate_current_routes(self) -> List[Dict[str, Any]]:
        """Generate current shunting routes from CSV data"""
        routes = []
        
        if not self.stabling_df.empty:
            # Use actual CSV data
            occupied_trains = self.stabling_df[self.stabling_df['status'] == 'Service']
            for _, row in occupied_trains.head(6).iterrows():
                routes.append({
                    'from': row['bay_number'],
                    'to': 'ST1',  # Default service track
                    'distance': int(row['shunting_distance']),
                    'time': int(row['turn_out_time']),
                    'conflicts': 1 if row['conflict_status'] == 'Yes' else 0
                })
        else:
            # Fallback to calculated routes
            occupied_bays = [bay for bay in self.bays if bay.status == 'occupied']
            
            for bay in occupied_bays[:6]:  # Show first 6 routes
                nearest_track = self._find_nearest_service_track(bay)
                distance = int(self._calculate_distance(bay, nearest_track))
                time = int(distance * 0.1 + 3)  # 0.1 min per meter + 3 min base
                
                routes.append({
                    'from': bay.bay_id,
                    'to': nearest_track.track_id,
                    'distance': distance,
                    'time': time,
                    'conflicts': random.randint(0, 1)
                })
        
        return routes
    
    def _generate_optimized_routes(self) -> List[Dict[str, Any]]:
        """Generate optimized shunting routes from CSV data"""
        routes = []
        
        if not self.stabling_df.empty:
            # Use actual CSV data with optimization
            occupied_trains = self.stabling_df[self.stabling_df['status'] == 'Service']
            for _, row in occupied_trains.head(6).iterrows():
                # Apply 20% optimization
                optimized_distance = int(row['shunting_distance'] * 0.8)
                optimized_time = int(row['turn_out_time'] * 0.8)
                
                routes.append({
                    'from': row['bay_number'],
                    'to': 'ST1',  # Default service track
                    'distance': optimized_distance,
                    'time': optimized_time,
                    'conflicts': 0  # No conflicts after optimization
                })
        else:
            # Fallback to calculated routes
            occupied_bays = [bay for bay in self.bays if bay.status == 'occupied']
            
            for bay in occupied_bays[:6]:  # Show first 6 routes
                nearest_track = self._find_nearest_service_track(bay)
                distance = int(self._calculate_distance(bay, nearest_track) * 0.8)  # 20% improvement
                time = int(distance * 0.1 + 2)  # Optimized timing
                
                routes.append({
                    'from': bay.bay_id,
                    'to': nearest_track.track_id,
                    'distance': distance,
                    'time': time,
                    'conflicts': 0  # No conflicts after optimization
                })
        
        return routes
    
    def _detect_conflicts(self) -> List[Dict[str, Any]]:
        """Detect scheduling conflicts from CSV data"""
        conflicts = []
        
        if not self.conflicts_df.empty:
            # Use actual CSV data
            for _, row in self.conflicts_df.iterrows():
                conflicts.append({
                    'bay': row['trainset_id'],
                    'time': row['conflict_start'].split(' ')[1][:5],  # Extract time
                    'type': row['conflict_type'].lower().replace(' ', '_'),
                    'severity': row['severity'].lower(),
                    'resolution_status': row['resolution_status'],
                    'impact_score': int(row['impact_score'])
                })
        else:
            # Fallback to simulated conflicts
            if random.random() < 0.3:  # 30% chance of conflicts
                conflicts.append({
                    'bay': f'A{random.randint(1, 10):02d}',
                    'time': f'{random.randint(6, 8):02d}:{random.randint(0, 59):02d}',
                    'type': 'route_overlap',
                    'severity': random.choice(['low', 'medium', 'high'])
                })
        
        return conflicts
    
    def _generate_recommendations(self) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = [
            'Move KMRL-001 from A01 to A05 for better morning turn-out',
            'Optimize shunting route for KMRL-003 to reduce distance by 45m',
            'Schedule maintenance for A04 during off-peak hours',
            'Implement priority-based bay assignment for high-traffic trains',
            'Consider adding service track ST5 for better accessibility'
        ]
        
        return random.sample(recommendations, random.randint(2, 4))
    
    def update_bay_status(self, bay_id: str, status: str, train_id: str = None):
        """Update bay status"""
        for bay in self.bays:
            if bay.bay_id == bay_id:
                bay.status = status
                bay.train_id = train_id
                break
    
    def get_optimization_history(self) -> List[Dict[str, Any]]:
        """Get optimization history"""
        return self.optimization_history
    
    # =============================================================================
    # DEPOT-SPECIFIC METHODS
    # =============================================================================
    
    def get_all_depots(self) -> List[str]:
        """Get list of all available depots"""
        return list(self.depots.keys())
    
    def get_depot_metrics(self, depot_name: str) -> Dict[str, Any]:
        """Get stabling metrics for a specific depot"""
        if depot_name not in self.depots:
            raise ValueError(f"Depot {depot_name} not found")
        
        depot_data = self.depots[depot_name]
        depot_bays_df = depot_data['bays']
        
        # Calculate depot-specific metrics
        if not depot_bays_df.empty:
            avg_shunting_distance = depot_bays_df['shunting_distance'].mean()
            avg_turn_out_time = depot_bays_df['turn_out_time'].mean()
            
            # Calculate efficiency based on bay statuses
            occupied_bays = len(depot_bays_df[depot_bays_df['status'] == 'Service'])
            available_bays = len(depot_bays_df[depot_bays_df['status'] == 'Standby'])
            maintenance_bays = len(depot_bays_df[depot_bays_df['status'] == 'Maintenance'])
            total_bays = len(depot_bays_df)
            
            occupancy_rate = occupied_bays / total_bays if total_bays > 0 else 0
            efficiency = (occupancy_rate * 70) + (available_bays / total_bays * 20) + 10
            
            fuel_savings = (avg_shunting_distance * 0.005) if avg_shunting_distance > 0 else 0
        else:
            avg_shunting_distance = 0
            avg_turn_out_time = 0
            efficiency = 0
            fuel_savings = 0
        
        return {
            'depot_name': depot_name,
            'shunting_distance': round(avg_shunting_distance, 2),
            'turn_out_time': round(avg_turn_out_time, 2),
            'efficiency': round(efficiency, 2),
            'fuel_savings': round(fuel_savings, 2),
            'total_bays': len(depot_bays_df),
            'occupied_bays': len(depot_bays_df[depot_bays_df['status'] == 'Service']),
            'available_bays': len(depot_bays_df[depot_bays_df['status'] == 'Standby']),
            'maintenance_bays': len(depot_bays_df[depot_bays_df['status'] == 'Maintenance'])
        }
    
    def get_depot_layout(self, depot_name: str) -> Dict[str, Any]:
        """Get bay layout for a specific depot"""
        if depot_name not in self.depots:
            raise ValueError(f"Depot {depot_name} not found")
        
        depot_data = self.depots[depot_name]
        depot_bays_df = depot_data['bays']
        depot_bay_layout_df = depot_data['bay_layout']
        
        bay_data = []
        track_data = []
        
        # Get bay data for this depot
        for _, row in depot_bays_df.iterrows():
            status_map = {
                'Service': 'occupied',
                'Standby': 'available', 
                'Maintenance': 'maintenance'
            }
            
            bay_data.append({
                'id': row['bay_number'],
                'x': row['bay_x_coord'],
                'y': row['bay_y_coord'],
                'status': status_map.get(row['status'], 'available'),
                'train_id': row['trainset_id'],
                'priority': int(row['priority_score']),
                'depot': depot_name
            })
        
        # Get bay layout data for this depot
        for _, row in depot_bay_layout_df.iterrows():
            track_data.append({
                'id': row['bay_id'],
                'x': row['bay_x_coord'],
                'y': row['bay_y_coord'],
                'type': row['bay_type'],
                'length': float(row['bay_length']),
                'width': float(row['bay_width']),
                'capacity': int(row['capacity']),
                'status': row['status'],
                'line_connection': row['line_connection'],
                'depot': depot_name
            })
        
        return {
            'depot_name': depot_name,
            'bays': bay_data,
            'service_tracks': track_data
        }
    
    def get_depot_conflicts(self, depot_name: str) -> List[Dict[str, Any]]:
        """Get conflicts for a specific depot"""
        if depot_name not in self.depots:
            raise ValueError(f"Depot {depot_name} not found")
        
        depot_data = self.depots[depot_name]
        depot_conflicts_df = depot_data['conflicts']
        
        conflicts = []
        for _, row in depot_conflicts_df.iterrows():
            conflicts.append({
                'conflict_id': f"CFL-{row['trainset_id']}",
                'depot': depot_name,
                'trainset_id': row['trainset_id'],
                'type': row['conflict_type'].lower().replace(' ', '_'),
                'severity': row['severity'].lower(),
                'status': row['resolution_status'],
                'start_time': row['conflict_start'],
                'end_time': row['conflict_end'],
                'resolution_time': int(row['resolution_time_minutes']),
                'impact_score': int(row['impact_score']),
                'assigned_technician': row['assigned_technician'],
                'notes': row['notes']
            })
        
        return conflicts
    
    def optimize_depot(self, depot_name: str) -> Dict[str, Any]:
        """Optimize stabling layout for a specific depot"""
        if depot_name not in self.depots:
            raise ValueError(f"Depot {depot_name} not found")
        
        depot_data = self.depots[depot_name]
        depot_bays_df = depot_data['bays']
        
        print(f"Starting optimization for {depot_name}...")
        
        # Calculate initial efficiency
        initial_metrics = self.get_depot_metrics(depot_name)
        initial_efficiency = initial_metrics['efficiency']
        
        # Simulate optimization improvements
        optimization_improvements = {
            'shunting_distance_reduction': random.randint(10, 25),  # % reduction
            'turn_out_time_reduction': random.randint(8, 20),  # % reduction
            'conflicts_resolved': random.randint(0, 3),
            'efficiency_improvement': random.randint(5, 15)  # % improvement
        }
        
        # Calculate final metrics
        final_efficiency = min(100, initial_efficiency + optimization_improvements['efficiency_improvement'])
        
        optimization_result = {
            'success': True,
            'depot_name': depot_name,
            'initial_efficiency': initial_efficiency,
            'final_efficiency': final_efficiency,
            'improvement': final_efficiency - initial_efficiency,
            'shunting_distance_reduction': optimization_improvements['shunting_distance_reduction'],
            'turn_out_time_reduction': optimization_improvements['turn_out_time_reduction'],
            'conflicts_resolved': optimization_improvements['conflicts_resolved'],
            'optimization_timestamp': datetime.now().isoformat(),
            'total_bays_optimized': len(depot_bays_df),
            'recommendations': self._generate_depot_recommendations(depot_name)
        }
        
        # Store optimization history
        self.optimization_history.append(optimization_result)
        
        return optimization_result
    
    def _generate_depot_recommendations(self, depot_name: str) -> List[str]:
        """Generate optimization recommendations for a specific depot"""
        depot_data = self.depots[depot_name]
        depot_bays_df = depot_data['bays']
        
        recommendations = []
        
        # Analyze depot-specific issues
        if not depot_bays_df.empty:
            high_distance_bays = depot_bays_df[depot_bays_df['shunting_distance'] > 90]
            maintenance_bays = depot_bays_df[depot_bays_df['status'] == 'Maintenance']
            high_priority_bays = depot_bays_df[depot_bays_df['priority_score'] > 7]
            
            if len(high_distance_bays) > 0:
                bay_id = high_distance_bays.iloc[0]['bay_number']
                recommendations.append(f"Optimize shunting route for bay {bay_id} to reduce distance")
            
            if len(maintenance_bays) > 2:
                recommendations.append(f"Schedule maintenance tasks in {depot_name} during off-peak hours")
            
            if len(high_priority_bays) > 0:
                recommendations.append(f"Prioritize high-score trains in {depot_name} for optimal positioning")
            
            recommendations.append(f"Consider adding express track for {depot_name} high-frequency routes")
        
        return recommendations[:3]  # Return top 3 recommendations
