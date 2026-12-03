import unittest
from chronoflow.scheduler import Scheduler, Task, TaskStatus, CycleError

class TestScheduler(unittest.TestCase):

    def test_basic_execution(self):
        execution_log = []

        def task_a():
            execution_log.append("A")
            return "result_a"

        def task_b():
            execution_log.append("B")
            return "result_b"

        scheduler = Scheduler()
        scheduler.add_task(Task(name="a", action=task_a))
        scheduler.add_task(Task(name="b", action=task_b, dependencies={"a"}))

        results = scheduler.run()

        self.assertEqual(execution_log, ["A", "B"])
        self.assertEqual(results["a"].status, TaskStatus.SUCCESS)
        self.assertEqual(results["a"].output, "result_a")
        self.assertEqual(results["b"].status, TaskStatus.SUCCESS)
        self.assertEqual(results["b"].output, "result_b")

    def test_cycle_detection(self):
        scheduler = Scheduler()
        scheduler.add_task(Task(name="a", action=lambda: None, dependencies={"b"}))
        scheduler.add_task(Task(name="b", action=lambda: None, dependencies={"a"}))

        with self.assertRaises(CycleError):
            scheduler.run()

    def test_missing_dependency(self):
        scheduler = Scheduler()
        scheduler.add_task(Task(name="a", action=lambda: None, dependencies={"nonexistent"}))

        with self.assertRaises(KeyError):
            scheduler.run()

    def test_failure_propagation(self):
        def fail_task():
            raise ValueError("Intentional failure")

        executed = []

        def dependent_task():
            executed.append(1)

        scheduler = Scheduler()
        scheduler.add_task(Task(name="fail", action=fail_task))
        scheduler.add_task(Task(name="dep", action=dependent_task, dependencies={"fail"}))

        results = scheduler.run()

        self.assertEqual(results["fail"].status, TaskStatus.FAILED)
        self.assertEqual(results["dep"].status, TaskStatus.SKIPPED)
        self.assertEqual(executed, [])

if __name__ == "__main__":
    unittest.main()
