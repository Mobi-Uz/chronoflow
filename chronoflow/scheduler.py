from __future__ import annotations
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Set, Any

class TaskStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

@dataclass
class TaskResult:
    name: str
    status: TaskStatus
    duration_seconds: float = 0.0
    error: str | None = None
    output: Any = None

@dataclass
class Task:
    name: str
    action: Callable[[], Any]
    dependencies: Set[str] = field(default_factory=set)

class CycleError(Exception):
    """Raised when a circular dependency is detected in the task graph."""
    pass

class Scheduler:
    """Manages and executes tasks in topological order based on dependencies."""

    def __init__(self) -> None:
        self._tasks: Dict[str, Task] = {}

    def add_task(self, task: Task) -> None:
        if task.name in self._tasks:
            raise ValueError(f"Task already exists: {task.name}")
        self._tasks[task.name] = task

    def _validate_dependencies(self) -> None:
        for task in self._tasks.values():
            for dep in task.dependencies:
                if dep not in self._tasks:
                    raise KeyError(f"Task '{task.name}' depends on non-existent task '{dep}'")

    def _topological_sort(self) -> List[str]:
        self._validate_dependencies()
        
        in_degree: Dict[str, int] = {name: 0 for name in self._tasks}
        adj_list: Dict[str, List[str]] = {name: [] for name in self._tasks}

        for name, task in self._tasks.items():
            for dep in task.dependencies:
                adj_list[dep].append(name)
                in_degree[name] += 1

        queue = [name for name, deg in in_degree.items() if deg == 0]
        queue.sort()

        order: List[str] = []

        while queue:
            current = queue.pop(0)
            order.append(current)
            for neighbor in sorted(adj_list[current]):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
                    queue.sort()

        if len(order) != len(self._tasks):
            raise CycleError("Circular dependency detected in task graph")

        return order

    def run(self) -> Dict[str, TaskResult]:
        order = self._topological_sort()
        results: Dict[str, TaskResult] = {}
        failed_tasks: Set[str] = set()

        for name in order:
            task = self._tasks[name]
            
            # Check if any dependency failed or was skipped
            skipped = False
            for dep in task.dependencies:
                if dep in failed_tasks or results[dep].status in (TaskStatus.FAILED, TaskStatus.SKIPPED):
                    skipped = True
                    break

            if skipped:
                results[name] = TaskResult(name=name, status=TaskStatus.SKIPPED)
                failed_tasks.add(name)
                continue

            start_time = time.perf_counter()
            try:
                output = task.action()
                duration = time.perf_counter() - start_time
                results[name] = TaskResult(
                    name=name,
                    status=TaskStatus.SUCCESS,
                    duration_seconds=duration,
                    output=output
                )
            except Exception as e:
                duration = time.perf_counter() - start_time
                results[name] = TaskResult(
                    name=name,
                    status=TaskStatus.FAILED,
                    duration_seconds=duration,
                    error=str(e)
                )
                failed_tasks.add(name)

        return results
