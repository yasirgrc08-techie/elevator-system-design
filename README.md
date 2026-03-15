# Elevator System — Low-Level Design 🏢

A complete elevator/lift system design with multiple elevators, SCAN scheduling, and optimal dispatching. Classic system design interview question.

## Architecture

```
                    ┌─────────────────────────────┐
                    │    ElevatorController        │
                    │  ┌───────────────────────┐   │
  Hall Button ─────▶│  │  Dispatcher           │   │
  (floor, dir)      │  │  - find_best_elevator()│   │
                    │  │  - SCAN scheduling    │   │
                    │  └───────┬───────────────┘   │
                    │          │                    │
                    │  ┌───────▼───────────────┐   │
                    │  │  Elevator Pool         │   │
                    │  │  ┌─────┐┌─────┐┌─────┐│   │
  Cabin Button ────▶│  │  │ E-0 ││ E-1 ││ E-2 ││   │
  (elevator, floor) │  │  └─────┘└─────┘└─────┘│   │
                    │  └───────────────────────┘   │
                    └─────────────────────────────┘
                    
  Each Elevator:
  ┌──────────────────────────────────┐
  │  current_floor, direction, state │
  │  up_stops: {3, 5, 8}            │
  │  down_stops: {6, 2}             │
  │  SCAN: serve in current dir     │
  │         then reverse             │
  └──────────────────────────────────┘
```

## Design Patterns Used

| Pattern | Usage |
|---------|-------|
| **Strategy** | SCAN scheduling algorithm (pluggable) |
| **State Machine** | Elevator states: IDLE → MOVING → STOPPED |
| **Observer** | Controller dispatches to best elevator |
| **Command** | Request objects encapsulate floor + direction |

## Features

- 🛗 Multiple independent elevators
- 📐 SCAN (elevator) scheduling — serves all stops in one direction, then reverses
- 🎯 Optimal dispatching — assigns requests to nearest + direction-aware elevator
- 🔘 Internal (cabin) + External (hall) button handling
- ⚡ Step-by-step simulation with visual output
- 📊 State tracking (floor, direction, stops, door state)

## Run

```bash
python3 elevator_system.py
```

## Sample Output

```
🏢 ELEVATOR SYSTEM — Low-Level Design Demo
  3 Elevators, 10 Floors (0-10)

  📞 Request: Floor 7 (DOWN) → Assigned to Elevator 0
  📞 Request: Floor 3 (UP) → Assigned to Elevator 1
  📞 Request: Floor 9 (DOWN) → Assigned to Elevator 2
  🔘 Elevator 0: Passenger pressed floor 2
  🔘 Elevator 1: Passenger pressed floor 8

  Step 1:
    Elevator 0: ⬆️ Moving UP — now at floor 1
    Elevator 1: ⬆️ Moving UP — now at floor 1
    Elevator 2: ⬆️ Moving UP — now at floor 1

  Step 3:
    Elevator 1: 🔔 STOPPED at floor 3 — doors OPEN
```

## SCAN Algorithm Explained

```
Floor 10  │                          ┌─── reverse ───┐
Floor  9  │                     ●────┘                │
Floor  8  │                ●────┘                     │
Floor  7  │           ●────┘                          │
Floor  6  │      ●────┘                               │
Floor  5  │ ●────┘                                    │
Floor  4  │                                      ●────┘
Floor  3  │                                 ●────┘
Floor  2  │                            ●────┘
Floor  1  │                       ●────┘
Floor  0  │──●────────────────────┘
          └──────────────────────────────────────── Time
            Going UP (serve 5,6,7,8,9)  → Going DOWN (serve 4,3,2,1)
```

## Scaling Considerations

| Aspect | Implementation |
|--------|---------------|
| **Zones** | Split floors into zones (1-10, 11-20) with dedicated elevators |
| **Express** | Express elevators skip certain floors |
| **Priority** | Emergency/VIP requests get priority |
| **Load Balancing** | Distribute requests evenly across elevators |
| **Maintenance** | Mark elevators out-of-service without affecting others |

## License

MIT License
