'use client';

import { useState, useCallback } from 'react';
import Link from 'next/link';
import { useAuth } from '@/lib/auth-context';
import { useTasks } from '@/hooks/use-tasks';
import { api } from '@/lib/api';
import { TaskForm } from '@/components/tasks/task-form';
import { TaskList } from '@/components/tasks/task-list';
import { TaskFilters } from '@/components/tasks/task-filters';
import { Button } from '@/components/ui/button';
import { useToast } from '@/components/ui/toast';
import { ErrorBoundary } from '@/components/ui/error-boundary';
import type { TaskFilter, TaskCreate, TaskUpdate } from '@/types/task';

export default function TasksPage() {
  const { user, logout } = useAuth();
  const { addToast } = useToast();
  const [filter, setFilter] = useState<TaskFilter>('all');
  const { tasks, isLoading, refresh } = useTasks(filter);

  // Calculate filter counts from all tasks
  const allTasks = useTasks('all');
  const counts = {
    all: allTasks.total,
    pending: allTasks.tasks.filter((t) => !t.is_completed).length,
    completed: allTasks.tasks.filter((t) => t.is_completed).length,
  };

  const handleCreateTask = useCallback(
    async (data: TaskCreate) => {
      try {
        await api.createTask(data);
        addToast('Task created successfully', 'success');
        refresh();
        allTasks.refresh();
      } catch (error) {
        addToast(error instanceof Error ? error.message : 'Failed to create task', 'error');
        throw error;
      }
    },
    [refresh, allTasks, addToast]
  );

  const handleToggleComplete = useCallback(
    async (id: string) => {
      try {
        await api.toggleTaskComplete(id);
        refresh();
        allTasks.refresh();
      } catch (error) {
        addToast(error instanceof Error ? error.message : 'Failed to update task', 'error');
      }
    },
    [refresh, allTasks, addToast]
  );

  const handleUpdateTask = useCallback(
    async (id: string, data: TaskUpdate) => {
      try {
        await api.updateTask(id, data);
        addToast('Task updated successfully', 'success');
        refresh();
      } catch (error) {
        addToast(error instanceof Error ? error.message : 'Failed to update task', 'error');
        throw error;
      }
    },
    [refresh, addToast]
  );

  const handleDeleteTask = useCallback(
    async (id: string) => {
      try {
        await api.deleteTask(id);
        addToast('Task deleted', 'success');
        refresh();
        allTasks.refresh();
      } catch (error) {
        addToast(error instanceof Error ? error.message : 'Failed to delete task', 'error');
      }
    },
    [refresh, allTasks, addToast]
  );

  return (
    <ErrorBoundary>
      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {/* Header */}
        <header className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 sm:mb-8">
          <div>
            <h1 className="text-xl sm:text-2xl font-bold text-gray-900">My Tasks</h1>
            <p className="text-sm text-gray-500 truncate max-w-[200px] sm:max-w-none">{user?.email}</p>
          </div>
          <div className="flex gap-2 self-start sm:self-auto">
            <Link href="/chat">
              <Button variant="primary" className="touch-target">
                AI Chat Assistant
              </Button>
            </Link>
            <Button variant="secondary" onClick={logout} className="touch-target">
              Log Out
            </Button>
          </div>
        </header>

        {/* Create Task Form */}
        <section className="card mb-6 sm:mb-8" aria-labelledby="add-task-heading">
          <h2 id="add-task-heading" className="text-lg font-medium mb-4">Add New Task</h2>
          <TaskForm onSubmit={handleCreateTask} />
        </section>

        {/* Filters */}
        <nav className="mb-4 sm:mb-6" aria-label="Task filters">
          <TaskFilters
            currentFilter={filter}
            onFilterChange={setFilter}
            counts={counts}
          />
        </nav>

        {/* Task List */}
        <section aria-label="Task list">
          <TaskList
            tasks={tasks}
            isLoading={isLoading}
            onToggleComplete={handleToggleComplete}
            onUpdate={handleUpdateTask}
            onDelete={handleDeleteTask}
          />
        </section>
      </div>
    </ErrorBoundary>
  );
}
