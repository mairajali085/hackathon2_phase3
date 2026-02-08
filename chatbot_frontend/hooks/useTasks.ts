import { create } from 'zustand';
import { Task, CreateTaskInput, UpdateTaskInput, TaskFilters } from '@/types';
import { tasksApi } from '@/lib/api';

interface TasksState {
  tasks: Task[];
  loading: boolean;
  error: string | null;
  filters: TaskFilters;
  userId: string | null;
  setUserId: (userId: string | null) => void;
  fetchTasks: (userId: string, filters?: Partial<TaskFilters>) => Promise<void>;
  createTask: (userId: string, taskData: CreateTaskInput) => Promise<Task>;
  updateTask: (userId: string, taskId: string, taskData: UpdateTaskInput) => Promise<Task>;
  deleteTask: (userId: string, taskId: string) => Promise<void>;
  toggleTaskCompletion: (userId: string, taskId: string) => Promise<Task>;
  setFilters: (filters: Partial<TaskFilters>) => void;
  clearTasks: () => void;
}

export const useTasksStore = create<TasksState>((set, get) => ({
  tasks: [],
  loading: false,
  error: null,
  filters: {
    status: 'all',
    sort: 'created',
    order: 'desc',
  },
  userId: null,

  setUserId: (userId) => set({ userId }),

  fetchTasks: async (userId, filters = {}) => {
    set({ loading: true, error: null });
    try {
      const finalFilters = { ...get().filters, ...filters };
      const response = await tasksApi.getTasks(userId, finalFilters);
      set({ tasks: response.data.tasks, loading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to fetch tasks', loading: false });
      throw error;
    }
  },

  createTask: async (userId, taskData) => {
    set({ loading: true, error: null });
    try {
      const response = await tasksApi.createTask(userId, taskData);
      const newTask = response.data.task;
      set((state) => ({ tasks: [newTask, ...state.tasks], loading: false }));
      return newTask;
    } catch (error: any) {
      set({ error: error.message || 'Failed to create task', loading: false });
      throw error;
    }
  },

  updateTask: async (userId, taskId, taskData) => {
    set({ loading: true, error: null });
    try {
      const response = await tasksApi.updateTask(userId, taskId, taskData);
      const updatedTask = response.data.task;
      set((state) => ({
        tasks: state.tasks.map((task) => (task.id === taskId ? updatedTask : task)),
        loading: false,
      }));
      return updatedTask;
    } catch (error: any) {
      set({ error: error.message || 'Failed to update task', loading: false });
      throw error;
    }
  },

  deleteTask: async (userId, taskId) => {
    set({ loading: true, error: null });
    try {
      await tasksApi.deleteTask(userId, taskId);
      set((state) => ({
        tasks: state.tasks.filter((task) => task.id !== taskId),
        loading: false,
      }));
    } catch (error: any) {
      set({ error: error.message || 'Failed to delete task', loading: false });
      throw error;
    }
  },

  toggleTaskCompletion: async (userId, taskId) => {
    set({ loading: true, error: null });
    try {
      const currentTask = get().tasks.find((task) => task.id === taskId);
      if (!currentTask) throw new Error('Task not found');

      const response = await tasksApi.toggleTaskCompletion(userId, taskId, !currentTask.completed);
      const updatedTask = response.data.task;
      set((state) => ({
        tasks: state.tasks.map((task) => (task.id === taskId ? updatedTask : task)),
        loading: false,
      }));
      return updatedTask;
    } catch (error: any) {
      set({ error: error.message || 'Failed to toggle task completion', loading: false });
      throw error;
    }
  },

  setFilters: (filters) => {
    set((state) => ({
      filters: { ...state.filters, ...filters },
    }));
    // Fetch tasks with new filters if userId is set
    const userId = get().userId;
    if (userId) {
      get().fetchTasks(userId, { ...get().filters, ...filters });
    }
  },

  clearTasks: () => set({ tasks: [], loading: false, error: null }),
}));