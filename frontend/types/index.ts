// User type definition
export interface User {
  id: string; // Unique identifier for the user (UUID format)
  email: string; // User's email address (used for login)
  name: string; // Display name for the user
  createdAt: string; // Timestamp of account creation (ISO 8601 format)
  avatarUrl?: string; // Optional URL to user's profile image
}

// Task type definition
export interface Task {
  id: string; // Unique identifier for the task (UUID format)
  userId: string; // Foreign key linking to the owning user
  title: string; // Title of the task (required)
  description?: string; // Optional detailed description of the task
  completed: boolean; // Whether the task is completed (default: false)
  due_date?: string; // Optional due date for the task (ISO 8601 format)
  priority: 'low' | 'medium' | 'high'; // Priority level (default: 'medium')
  category?: string; // Optional category for the task
  status: 'pending' | 'in-progress' | 'completed' | 'cancelled'; // Task status (default: 'pending')
  createdAt: string; // Timestamp of task creation (ISO 8601 format)
  updatedAt: string; // Timestamp of last update (ISO 8601 format)
}

// Task creation input type
export interface CreateTaskInput {
  title: string; // Title of the task (required, 1-200 chars)
  description?: string; // Optional detailed description of the task (0-1000 chars)
  due_date?: string; // Optional due date for the task (ISO 8601 format)
  priority?: 'low' | 'medium' | 'high'; // Priority level (default: 'medium')
  category?: string; // Optional category for the task
  status?: 'pending' | 'in-progress' | 'completed' | 'cancelled'; // Task status (default: 'pending')
}

// Task update input type
export interface UpdateTaskInput {
  title?: string; // Title of the task (1-200 chars)
  description?: string; // Optional detailed description of the task (0-1000 chars)
  completed?: boolean; // Whether the task is completed
  due_date?: string; // Optional due date for the task (ISO 8601 format)
  priority?: 'low' | 'medium' | 'high'; // Priority level
  category?: string; // Optional category for the task
  status?: 'pending' | 'in-progress' | 'completed' | 'cancelled'; // Task status
}

// Task filter options
export interface TaskFilters {
  status: 'all' | 'pending' | 'completed'; // Default: 'all'
  sort: 'created' | 'title'; // Default: 'created'
  order: 'asc' | 'desc'; // Default: 'desc'
}

// API response types
export interface GetTasksResponse {
  tasks: Task[];
  total: number;
  filteredCount: number;
}

// Authentication types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface SignupCredentials {
  email: string;
  password: string;
  name: string;
}

export interface AuthResponse {
  success: boolean;
  user: User;
  token: string;
}