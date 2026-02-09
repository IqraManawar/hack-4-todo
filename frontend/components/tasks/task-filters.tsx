'use client';

import type { TaskFilter } from '@/types/task';

interface TaskFiltersProps {
  currentFilter: TaskFilter;
  onFilterChange: (filter: TaskFilter) => void;
  counts: {
    all: number;
    pending: number;
    completed: number;
  };
}

export function TaskFilters({
  currentFilter,
  onFilterChange,
  counts,
}: TaskFiltersProps) {
  const filters: { value: TaskFilter; label: string; count: number }[] = [
    { value: 'all', label: 'All', count: counts.all },
    { value: 'pending', label: 'Pending', count: counts.pending },
    { value: 'completed', label: 'Completed', count: counts.completed },
  ];

  return (
    <div className="flex flex-wrap gap-2" role="tablist" aria-label="Filter tasks">
      {filters.map((filter) => (
        <button
          key={filter.value}
          onClick={() => onFilterChange(filter.value)}
          role="tab"
          aria-selected={currentFilter === filter.value}
          aria-controls="task-list"
          className={`px-3 py-2 sm:py-1.5 text-sm font-medium rounded-md transition-colors touch-target ${
            currentFilter === filter.value
              ? 'bg-primary-100 text-primary-700'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          {filter.label}
          <span
            className={`ml-1.5 px-1.5 py-0.5 text-xs rounded-full ${
              currentFilter === filter.value
                ? 'bg-primary-200 text-primary-800'
                : 'bg-gray-200 text-gray-600'
            }`}
            aria-label={`${filter.count} tasks`}
          >
            {filter.count}
          </span>
        </button>
      ))}
    </div>
  );
}
