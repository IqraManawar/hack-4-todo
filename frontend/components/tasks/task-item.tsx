'use client';

import { useState } from 'react';
import type { Task } from '@/types/task';
import { TaskForm } from './task-form';

interface TaskItemProps {
  task: Task;
  onToggleComplete: (id: string) => Promise<void>;
  onUpdate: (id: string, data: { title?: string; description?: string }) => Promise<void>;
  onDelete: (id: string) => Promise<void>;
}

export function TaskItem({
  task,
  onToggleComplete,
  onUpdate,
  onDelete,
}: TaskItemProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [showConfirmDelete, setShowConfirmDelete] = useState(false);

  const handleToggle = async () => {
    await onToggleComplete(task.id);
  };

  const handleUpdate = async (data: { title?: string; description?: string }) => {
    await onUpdate(task.id, data);
    setIsEditing(false);
  };

  const handleDelete = async () => {
    setIsDeleting(true);
    await onDelete(task.id);
  };

  if (isEditing) {
    return (
      <article className="card" aria-label={`Editing task: ${task.title}`}>
        <TaskForm
          onSubmit={handleUpdate}
          onCancel={() => setIsEditing(false)}
          defaultValues={{
            title: task.title,
            description: task.description || '',
          }}
          isEdit
        />
      </article>
    );
  }

  return (
    <article
      className={`card ${task.is_completed ? 'bg-gray-50' : ''}`}
      aria-label={`Task: ${task.title}${task.is_completed ? ' (completed)' : ''}`}
    >
      <div className="flex items-start gap-3">
        {/* Checkbox */}
        <input
          type="checkbox"
          id={`task-${task.id}`}
          checked={task.is_completed}
          onChange={handleToggle}
          className="mt-1 h-5 w-5 rounded border-gray-300 text-primary-600 focus:ring-primary-500 cursor-pointer"
          aria-label={`Mark "${task.title}" as ${task.is_completed ? 'incomplete' : 'complete'}`}
        />

        {/* Content */}
        <div className="flex-1 min-w-0">
          <label
            htmlFor={`task-${task.id}`}
            className={`font-medium cursor-pointer ${
              task.is_completed ? 'text-gray-500 line-through' : 'text-gray-900'
            }`}
          >
            {task.title}
          </label>
          {task.description && (
            <p
              className={`mt-1 text-sm break-words ${
                task.is_completed ? 'text-gray-400' : 'text-gray-600'
              }`}
            >
              {task.description}
            </p>
          )}
          <p className="mt-2 text-xs text-gray-400">
            <time dateTime={task.created_at}>
              Created {new Date(task.created_at).toLocaleDateString()}
            </time>
            {task.completed_at && (
              <>
                {' · '}
                <time dateTime={task.completed_at}>
                  Completed {new Date(task.completed_at).toLocaleDateString()}
                </time>
              </>
            )}
          </p>
        </div>

        {/* Actions */}
        <div className="flex gap-1 sm:gap-2 flex-shrink-0">
          <button
            onClick={() => setIsEditing(true)}
            className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-md transition-colors touch-target"
            aria-label={`Edit task: ${task.title}`}
          >
            <svg
              className="h-5 w-5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
              />
            </svg>
          </button>

          {showConfirmDelete ? (
            <div className="flex items-center gap-1" role="group" aria-label="Confirm delete">
              <button
                onClick={handleDelete}
                disabled={isDeleting}
                className="px-2 py-1 text-red-600 hover:text-red-800 text-xs font-medium hover:bg-red-50 rounded transition-colors disabled:opacity-50"
                aria-label="Confirm delete"
              >
                {isDeleting ? '...' : 'Yes'}
              </button>
              <button
                onClick={() => setShowConfirmDelete(false)}
                className="px-2 py-1 text-gray-600 hover:text-gray-800 text-xs font-medium hover:bg-gray-100 rounded transition-colors"
                aria-label="Cancel delete"
              >
                No
              </button>
            </div>
          ) : (
            <button
              onClick={() => setShowConfirmDelete(true)}
              className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors touch-target"
              aria-label={`Delete task: ${task.title}`}
            >
              <svg
                className="h-5 w-5"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                />
              </svg>
            </button>
          )}
        </div>
      </div>
    </article>
  );
}
