'use client';

import Link from 'next/link';
import { useAuth } from '@/lib/auth-context';

interface ChatHeaderProps {
  onClearHistory: () => void;
}

export function ChatHeader({ onClearHistory }: ChatHeaderProps) {
  const { user, logout } = useAuth();

  return (
    <header className="bg-white border-b border-gray-200 px-4 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-gray-900">
            AI Task Assistant
          </h1>
          <p className="text-sm text-gray-500">
            Manage your tasks with natural language
          </p>
        </div>

        <div className="flex items-center space-x-4">
          <Link
            href="/tasks"
            className="text-sm text-gray-600 hover:text-gray-900"
          >
            View Tasks
          </Link>
          <button
            onClick={onClearHistory}
            className="text-sm text-gray-600 hover:text-gray-900"
            title="Clear conversation history"
          >
            Clear History
          </button>
          <div className="text-sm text-gray-600">{user?.email}</div>
          <button
            onClick={logout}
            className="text-sm text-red-600 hover:text-red-700"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}
