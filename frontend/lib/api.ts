/**
 * API client for backend communication.
 */

import type { AuthResponse, LoginCredentials, SignupCredentials, User } from '@/types/auth';
import type { Task, TaskCreate, TaskUpdate, TaskListResponse } from '@/types/task';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

class ApiClient {
  private getToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('access_token');
  }

  private getHeaders(): HeadersInit {
    const token = this.getToken();
    return {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
    };
  }

  private async handleResponse<T>(response: Response): Promise<T> {
    if (response.status === 401) {
      // Token expired or invalid - clear and redirect
      if (typeof window !== 'undefined') {
        localStorage.removeItem('access_token');
        window.location.href = '/login';
      }
      throw new ApiError(401, 'Unauthorized');
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new ApiError(response.status, error.detail || 'Request failed');
    }

    // Handle 204 No Content
    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  }

  async get<T>(endpoint: string): Promise<T> {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse<T>(response);
  }

  async post<T>(endpoint: string, data?: unknown): Promise<T> {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: data ? JSON.stringify(data) : undefined,
    });
    return this.handleResponse<T>(response);
  }

  async put<T>(endpoint: string, data: unknown): Promise<T> {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'PUT',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });
    return this.handleResponse<T>(response);
  }

  async patch<T>(endpoint: string, data?: unknown): Promise<T> {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'PATCH',
      headers: this.getHeaders(),
      body: data ? JSON.stringify(data) : undefined,
    });
    return this.handleResponse<T>(response);
  }

  async delete(endpoint: string): Promise<void> {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'DELETE',
      headers: this.getHeaders(),
    });
    await this.handleResponse<void>(response);
  }

  // Auth methods
  async signup(credentials: SignupCredentials): Promise<AuthResponse> {
    return this.post<AuthResponse>('/api/auth/signup', credentials);
  }

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    return this.post<AuthResponse>('/api/auth/login', credentials);
  }

  async getCurrentUser(): Promise<User> {
    return this.get<User>('/api/auth/me');
  }

  // Task methods
  async getTasks(status?: string): Promise<TaskListResponse> {
    const query = status && status !== 'all' ? `?status=${status}` : '';
    return this.get<TaskListResponse>(`/api/tasks${query}`);
  }

  async getTask(id: string): Promise<Task> {
    return this.get<Task>(`/api/tasks/${id}`);
  }

  async createTask(data: TaskCreate): Promise<Task> {
    return this.post<Task>('/api/tasks', data);
  }

  async updateTask(id: string, data: TaskUpdate): Promise<Task> {
    return this.put<Task>(`/api/tasks/${id}`, data);
  }

  async deleteTask(id: string): Promise<void> {
    return this.delete(`/api/tasks/${id}`);
  }

  async toggleTaskComplete(id: string): Promise<Task> {
    return this.patch<Task>(`/api/tasks/${id}/complete`);
  }
}

export const api = new ApiClient();
export { ApiError };
