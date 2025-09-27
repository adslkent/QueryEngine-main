"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
import asyncio
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from typing import List, Dict
from query_engine.data_modeling.typing_hint import TaskWithArgs, T


# Helper function to run async functions in a separate process
def run_async_in_process(fn, **kwargs):
    """Run an async function to completion in a separate process."""
    return asyncio.run(fn(**kwargs))

class TaskExecutor:
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers if max_workers else os.cpu_count()-1
    
    def run_parallel_tasks(self, tasks: List[TaskWithArgs]) -> Dict[str, T]:
        """
        Execute multiple different tasks in parallel.
        
        Args:
            tasks: List of tasks to execute with their arguments.
            
        Returns:
            Dictionary of task_name: result
        """
        results = {}

        # No tasks to execute
        if len(tasks) == 0:
            return results
        
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            futures_to_names = {}
            
            for task in tasks:
                if asyncio.iscoroutinefunction(task.fn):
                    # For async functions, use run_async_in_process
                    future = executor.submit(run_async_in_process, task.fn, **task.args)
                else:
                    # For regular functions, call them directly
                    future = executor.submit(task.fn, **task.args)
                futures_to_names[future] = task.name
            
            # Collect results as they complete
            for future in as_completed(futures_to_names.keys()):
                task_name = futures_to_names[future]
                try:
                    results[task_name] = future.result()
                except Exception as e:
                    results[task_name] = f"Error in {task_name}: {str(e)}"
        return results
    
    def run_with_threads(self, tasks: List[TaskWithArgs]) -> Dict[str, T]:
        """
        Execute multiple different tasks in parallel.
        
        Args:
            tasks: List of tasks to execute with their arguments.
        """
        results = {}

        # No tasks to execute
        if len(tasks) == 0:
            return results
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            futures_to_names = {}
            
            for task in tasks:
                if asyncio.iscoroutinefunction(task.fn):
                    # For async functions, use run_async_in_process
                    future = executor.submit(run_async_in_process, task.fn, **task.args)
                else:
                    # For regular functions, call them directly
                    future = executor.submit(task.fn, **task.args)
                futures_to_names[future] = task.name
            
            # Collect results as they complete
            for future in as_completed(futures_to_names.keys()):
                task_name = futures_to_names[future]
                try:
                    results[task_name] = future.result()
                except Exception as e:
                    results[task_name] = f"Error in {task_name}: {str(e)}"
        return results
    