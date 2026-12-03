# ChronoFlow

**ChronoFlow** is a modern, high-precision deterministic task sequencing and dependency resolution engine for Python 3.12. Designed for offline workflow orchestration, build pipelines, and structured step execution.

## Features

- Directed Acyclic Graph (DAG) task scheduling.
- Circular dependency detection.
- Deterministic topological sorting.
- Zero external dependencies (standard library only).
- Comprehensive execution metrics and status tracking.

## Installation

```bash
pip install -e .
```

## Usage Example

```python
from chronoflow.scheduler import Scheduler, Task

# Define task actions
def step_a():
    print("Executing Step A")

def step_b():
    print("Executing Step B")

scheduler = Scheduler()
scheduler.add_task(Task(name="task_a", action=step_a))
scheduler.add_task(Task(name="task_b", action=step_b, dependencies={"task_a"}))

results = scheduler.run()
print(results)
```
