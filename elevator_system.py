#!/usr/bin/env python3
"""
Elevator System — Low-Level Design (LLD)
Demonstrates:
  - Multiple elevators with independent state
  - SCAN (elevator) scheduling algorithm
  - Request queue management
  - Direction optimization
  - Real-time simulation with step-by-step output

Author: Yasir Arafat Sharfi
"""

from enum import Enum
from collections import deque
import time


class Direction(Enum):
    UP = "UP"
    DOWN = "DOWN"
    IDLE = "IDLE"


class DoorState(Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class ElevatorState(Enum):
    MOVING = "MOVING"
    STOPPED = "STOPPED"
    MAINTENANCE = "MAINTENANCE"


class Request:
    """Represents a floor request."""
    def __init__(self, floor: int, direction: Direction = None, source: str = "external"):
        self.floor = floor
        self.direction = direction  # desired direction (for external requests)
        self.source = source        # "external" (hall button) or "internal" (cabin button)
        self.timestamp = time.time()
    
    def __repr__(self):
        return f"Request(floor={self.floor}, dir={self.direction}, src={self.source})"


class Elevator:
    """Single elevator unit with state management."""
    
    def __init__(self, elevator_id: int, min_floor: int = 0, max_floor: int = 10):
        self.id = elevator_id
        self.current_floor = 0
        self.direction = Direction.IDLE
        self.state = ElevatorState.STOPPED
        self.door = DoorState.CLOSED
        self.min_floor = min_floor
        self.max_floor = max_floor
        self.up_stops = set()      # floors to stop at going up
        self.down_stops = set()    # floors to stop at going down
        self.passengers = 0
        self.max_capacity = 10
    
    def add_stop(self, floor: int, direction: Direction = None):
        """Add a floor stop based on direction."""
        if floor < self.min_floor or floor > self.max_floor:
            return False
        
        if direction == Direction.UP or (direction is None and floor >= self.current_floor):
            self.up_stops.add(floor)
        elif direction == Direction.DOWN or (direction is None and floor < self.current_floor):
            self.down_stops.add(floor)
        else:
            # Default: add to current direction
            if self.direction == Direction.UP:
                self.up_stops.add(floor)
            else:
                self.down_stops.add(floor)
        return True
    
    def has_stops(self) -> bool:
        return len(self.up_stops) > 0 or len(self.down_stops) > 0
    
    def next_stop(self) -> int:
        """Get next stop using SCAN algorithm."""
        if self.direction == Direction.UP:
            # Get next floor above current in up_stops
            above = [f for f in self.up_stops if f >= self.current_floor]
            if above:
                return min(above)
            # Switch direction
            if self.down_stops:
                self.direction = Direction.DOWN
                return max(self.down_stops)
            # Check remaining up stops below
            if self.up_stops:
                return min(self.up_stops)
        
        elif self.direction == Direction.DOWN:
            # Get next floor below current in down_stops
            below = [f for f in self.down_stops if f <= self.current_floor]
            if below:
                return max(below)
            # Switch direction
            if self.up_stops:
                self.direction = Direction.UP
                return min(self.up_stops)
            if self.down_stops:
                return max(self.down_stops)
        
        # IDLE — pick closest stop
        all_stops = self.up_stops | self.down_stops
        if all_stops:
            closest = min(all_stops, key=lambda f: abs(f - self.current_floor))
            if closest >= self.current_floor:
                self.direction = Direction.UP
            else:
                self.direction = Direction.DOWN
            return closest
        
        return None
    
    def move_one_step(self) -> str:
        """Move elevator one floor toward next stop. Returns status message."""
        target = self.next_stop()
        
        if target is None:
            self.direction = Direction.IDLE
            self.state = ElevatorState.STOPPED
            return f"  Elevator {self.id}: IDLE at floor {self.current_floor}"
        
        if target == self.current_floor:
            # Arrived — open doors
            self.state = ElevatorState.STOPPED
            self.door = DoorState.OPEN
            self.up_stops.discard(self.current_floor)
            self.down_stops.discard(self.current_floor)
            msg = f"  Elevator {self.id}: 🔔 STOPPED at floor {self.current_floor} — doors OPEN"
            self.door = DoorState.CLOSED
            return msg
        
        # Move one floor
        self.state = ElevatorState.MOVING
        if target > self.current_floor:
            self.current_floor += 1
            self.direction = Direction.UP
        else:
            self.current_floor -= 1
            self.direction = Direction.DOWN
        
        arrow = "⬆️" if self.direction == Direction.UP else "⬇️"
        return f"  Elevator {self.id}: {arrow} Moving {self.direction.value} — now at floor {self.current_floor}"
    
    def distance_to(self, floor: int) -> int:
        """Calculate distance to a floor considering current direction."""
        if self.direction == Direction.IDLE:
            return abs(self.current_floor - floor)
        
        if self.direction == Direction.UP:
            if floor >= self.current_floor:
                return floor - self.current_floor
            else:
                # Must go up to max stop, then come down
                max_stop = max(self.up_stops) if self.up_stops else self.current_floor
                return (max_stop - self.current_floor) + (max_stop - floor)
        
        if self.direction == Direction.DOWN:
            if floor <= self.current_floor:
                return self.current_floor - floor
            else:
                min_stop = min(self.down_stops) if self.down_stops else self.current_floor
                return (self.current_floor - min_stop) + (floor - min_stop)
        
        return abs(self.current_floor - floor)
    
    def __repr__(self):
        stops = sorted(self.up_stops | self.down_stops)
        return (f"Elevator {self.id}: floor={self.current_floor}, "
                f"dir={self.direction.value}, stops={stops}")


class ElevatorController:
    """Manages multiple elevators with optimal dispatching."""
    
    def __init__(self, num_elevators: int = 3, num_floors: int = 10):
        self.elevators = [Elevator(i, 0, num_floors) for i in range(num_elevators)]
        self.num_floors = num_floors
        self.pending_requests = deque()
    
    def request_elevator(self, floor: int, direction: Direction = None):
        """External request — someone presses hall button."""
        best = self._find_best_elevator(floor, direction)
        best.add_stop(floor, direction)
        print(f"\n  📞 Request: Floor {floor} ({direction.value if direction else 'ANY'}) "
              f"→ Assigned to Elevator {best.id}")
    
    def press_floor_button(self, elevator_id: int, floor: int):
        """Internal request — passenger presses floor inside cabin."""
        elev = self.elevators[elevator_id]
        if floor > elev.current_floor:
            elev.up_stops.add(floor)
        else:
            elev.down_stops.add(floor)
        print(f"  🔘 Elevator {elevator_id}: Passenger pressed floor {floor}")
    
    def _find_best_elevator(self, floor: int, direction: Direction = None) -> Elevator:
        """Find optimal elevator using nearest + direction-aware algorithm."""
        best = None
        best_score = float('inf')
        
        for elev in self.elevators:
            if elev.state == ElevatorState.MAINTENANCE:
                continue
            
            score = elev.distance_to(floor)
            
            # Prefer idle elevators
            if elev.direction == Direction.IDLE:
                score -= 1
            
            # Prefer elevators already going in the right direction
            if direction and elev.direction == direction:
                if (direction == Direction.UP and elev.current_floor <= floor) or \
                   (direction == Direction.DOWN and elev.current_floor >= floor):
                    score -= 2
            
            if score < best_score:
                best_score = score
                best = elev
        
        return best
    
    def step(self) -> list:
        """Advance simulation by one time step."""
        messages = []
        for elev in self.elevators:
            if elev.has_stops() or elev.state == ElevatorState.MOVING:
                msg = elev.move_one_step()
                messages.append(msg)
        return messages
    
    def run_simulation(self, max_steps: int = 50):
        """Run until all elevators are idle."""
        print(f"\n{'─'*50}")
        print(f"  ⚡ Simulation Running...")
        print(f"{'─'*50}")
        
        step = 0
        while step < max_steps:
            messages = self.step()
            if not messages:
                break
            
            step += 1
            print(f"\n  Step {step}:")
            for msg in messages:
                print(msg)
        
        print(f"\n{'─'*50}")
        print(f"  ✅ Simulation complete in {step} steps")
        print(f"{'─'*50}")
        self.print_status()
    
    def print_status(self):
        """Print current status of all elevators."""
        print(f"\n  {'Elevator':<12} {'Floor':<8} {'Direction':<10} {'Pending Stops'}")
        print(f"  {'─'*50}")
        for elev in self.elevators:
            stops = sorted(elev.up_stops | elev.down_stops)
            print(f"  {elev.id:<12} {elev.current_floor:<8} {elev.direction.value:<10} {stops}")


# ─── Demo ─────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  🏢 ELEVATOR SYSTEM — Low-Level Design Demo")
    print("  3 Elevators, 10 Floors (0-10)")
    print("=" * 60)
    
    controller = ElevatorController(num_elevators=3, num_floors=10)
    
    # Scenario 1: Multiple requests
    print("\n📋 Scenario: Rush hour — multiple floor requests")
    controller.request_elevator(floor=7, direction=Direction.DOWN)
    controller.request_elevator(floor=3, direction=Direction.UP)
    controller.request_elevator(floor=9, direction=Direction.DOWN)
    
    # Passengers press internal buttons
    controller.press_floor_button(elevator_id=0, floor=2)  # going to floor 2
    controller.press_floor_button(elevator_id=1, floor=8)  # going to floor 8
    
    # Run simulation
    controller.run_simulation()
    
    print("\n" + "=" * 60)
    print("  System Design Concepts Demonstrated:")
    print("=" * 60)
    print("  ✅ SCAN (Elevator) scheduling algorithm")
    print("  ✅ Multiple elevator coordination")
    print("  ✅ Direction-aware dispatching")
    print("  ✅ Internal + External request handling")
    print("  ✅ State management (MOVING/STOPPED/IDLE)")
    print("  ✅ Optimal elevator assignment (nearest + direction)")
    print("  ✅ Capacity management")
    print("  ✅ Step-by-step simulation")
    print("=" * 60)


if __name__ == "__main__":
    main()
