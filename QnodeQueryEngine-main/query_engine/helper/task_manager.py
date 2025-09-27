"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from typing import Dict, List, Callable, Union, Tuple, Literal  
from query_engine.helper.task_executor import TaskExecutor
from query_engine.data_modeling.typing_hint import (T,
                                                    TaskName,
                                                    TaskFn,
                                                    TaskArgs,
                                                    TaskWithArgs,
                                                    FnName)

class TaskManager:
    def __init__(self,
                 task_fns: Tuple[Callable] | Callable,
                 max_workers: int = None):
        self.executor = TaskExecutor(max_workers)
        self.task_fns = (task_fns, ) if isinstance(task_fns, Callable) else task_fns
        self.registered_tasks: Dict[TaskName, TaskFn] = {
            task_fn.__name__: task_fn
            for task_fn in self.task_fns
        }
        
    def register(self, task_fn: Callable) -> None:
        """Register a task with a name"""
        self.registered_tasks[task_fn.__name__] = task_fn
        
    def execute(self,
                task_with_args: List[Tuple[TaskName, FnName, TaskArgs]],
                executor_type: Literal["processor", "thread"] = "processor") -> Union[List[T], Dict[str, T]]:
        """
        Execute one or multiple tasks
        
        Args:
            task_with_args: Tuple of task name, function name and task arguments.
                A task name is usually the name of a task callable.
                A function name is the name of the function to be executed.
                A task argument is a dictionary of arguments to be passed to the function.
        Returns:
            Results from task execution
        """
        # Multiple tasks
        unregistered = [fn_name for _, fn_name, _ in task_with_args if fn_name not in self.registered_tasks]
        if unregistered:
            raise KeyError(f"Tasks not registered: {', '.join(unregistered)}")
        
        if not all([isinstance(args, dict) for _, _, args in task_with_args]):
            raise ValueError("Items must be a key-value pair of task arguments and values")
        
        tasks = [TaskWithArgs(name=name,
                              fn=self.registered_tasks[fn_name],
                              args=args) for name, fn_name, args in task_with_args]
        
        if executor_type == "processor":
            return self.executor.run_parallel_tasks(tasks)
        elif executor_type == "thread":
            return self.executor.run_with_threads(tasks)
        else:
            raise ValueError("Invalid executor type: only processor or thread is allowed")