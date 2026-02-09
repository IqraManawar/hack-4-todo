'use client';

/**
 * SWR hooks for task data fetching.
 */

import useSWR from 'swr';
import { api } from '@/lib/api';
import type { TaskListResponse, TaskFilter } from '@/types/task';

const fetcher = async (url: string): Promise<TaskListResponse> => {
  // Extract filter from URL if present
  const urlObj = new URL(url, 'http://localhost');
  const status = urlObj.searchParams.get('status') || undefined;
  return api.getTasks(status);
};

export function useTasks(filter: TaskFilter = 'all') {
  const key = filter === 'all' ? '/api/tasks' : `/api/tasks?status=${filter}`;

  const { data, error, isLoading, mutate } = useSWR<TaskListResponse>(
    key,
    fetcher,
    {
      revalidateOnFocus: true,
      revalidateOnReconnect: true,
    }
  );

  return {
    tasks: data?.tasks ?? [],
    total: data?.total ?? 0,
    isLoading,
    isError: !!error,
    error,
    refresh: mutate,
  };
}
