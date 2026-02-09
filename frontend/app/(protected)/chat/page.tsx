'use client';

import { useState, useEffect, useRef } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api } from '@/lib/api';
import { ChatMessage } from '@/components/chat/chat-message';
import { ChatInput } from '@/components/chat/chat-input';
import { ChatHeader } from '@/components/chat/chat-header';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at?: string;
}

interface ChatApiResponse {
  conversation_id: string;
  content: string;
  tool_calls?: Array<Record<string, unknown>>;
}

interface ChatHistoryApiResponse {
  conversation_id: string | null;
  messages: Message[];
}

export default function ChatPage() {
  useAuth(); // Ensure authenticated
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load conversation history on mount
  useEffect(() => {
    loadHistory();
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadHistory = async () => {
    try {
      const data = await api.get<ChatHistoryApiResponse>('/api/chat/history');
      if (data.messages && data.messages.length > 0) {
        setMessages(data.messages);
        setConversationId(data.conversation_id);
      }
    } catch (err) {
      console.error('Failed to load history:', err);
    }
  };

  const sendMessage = async (content: string) => {
    if (!content.trim()) return;

    // Add user message optimistically
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: content.trim(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      const data = await api.post<ChatApiResponse>('/api/chat', {
        message: content.trim(),
        conversation_id: conversationId,
      });

      // Add assistant message
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.content,
      };
      setMessages((prev) => [...prev, assistantMessage]);

      // Update conversation ID if this was the first message
      if (!conversationId && data.conversation_id) {
        setConversationId(data.conversation_id);
      }
    } catch (err: unknown) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to send message';
      console.error('Failed to send message:', err);
      setError(errorMsg);

      // Add error message to chat
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: errorMsg.includes('Chat service not configured')
          ? 'Chat service is not configured. Please set OPENAI_API_KEY in the backend environment.'
          : errorMsg.includes('insufficient_quota') || errorMsg.includes('RateLimitError')
          ? 'OpenAI API quota exceeded. Please check your API key and billing settings.'
          : "I'm having trouble processing your request. Please try again.",
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const clearHistory = async () => {
    if (!confirm('Are you sure you want to clear the conversation history?')) {
      return;
    }

    try {
      await api.delete('/api/chat/history');
      setMessages([]);
      setConversationId(null);
    } catch (err) {
      console.error('Failed to clear history:', err);
      setError('Failed to clear history');
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <ChatHeader onClearHistory={clearHistory} />

      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center px-4">
            <div className="mb-4">
              <svg
                className="w-16 h-16 text-gray-400 mx-auto"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
                />
              </svg>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              Welcome to Task Assistant
            </h3>
            <p className="text-gray-600 max-w-md">
              I can help you manage your tasks using natural language. Try
              saying:
            </p>
            <ul className="mt-4 space-y-2 text-sm text-gray-700">
              <li>&ldquo;Add a task to buy groceries&rdquo;</li>
              <li>&ldquo;Show me all my tasks&rdquo;</li>
              <li>&ldquo;Mark task [id] as complete&rdquo;</li>
              <li>&ldquo;What tasks are pending?&rdquo;</li>
            </ul>
          </div>
        ) : (
          <>
            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}
            {isLoading && (
              <div className="flex items-center space-x-2 text-gray-500">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary-600"></div>
                <span>Assistant is thinking...</span>
              </div>
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {error && (
        <div className="px-4 py-2 bg-red-50 border-t border-red-200">
          <p className="text-sm text-red-600">{error}</p>
        </div>
      )}

      <ChatInput onSend={sendMessage} disabled={isLoading} />
    </div>
  );
}
