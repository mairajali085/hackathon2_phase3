'use client';

import { useEffect, useState } from 'react';
import { TaskCard } from './TaskCard';
import { EmptyTasks } from './EmptyTasks';
import { useTasksStore } from '@/hooks/useTasks';
import { motion, AnimatePresence } from 'framer-motion';
import { TaskFilters } from '@/types';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Search } from 'lucide-react';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

interface TaskListProps {
  filters?: Partial<TaskFilters>;
}

export function TaskList({ filters }: TaskListProps) {
  const { tasks, loading, error, fetchTasks, userId, setFilters, filters: storeFilters } = useTasksStore();
  const [statusFilter, setStatusFilter] = useState(filters?.status || 'all');
  const [sortOption, setSortOption] = useState(filters?.sort || 'created');
  const [order, setOrder] = useState(filters?.order || 'desc');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    if (userId) {
      fetchTasks(userId, { status: statusFilter, sort: sortOption, order });
    }
  }, [userId, statusFilter, sortOption, order, fetchTasks]);

  // Apply filters to tasks if provided
  let filteredTasks = tasks.filter(task => {
    if (statusFilter === 'completed') return task.completed;
    if (statusFilter === 'pending') return !task.completed;
    return true; // 'all' or no filter
  });

  // Apply search filter
  filteredTasks = filteredTasks.filter(task =>
    task &&
    ((task.title && task.title.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (task.description && task.description.toLowerCase().includes(searchTerm.toLowerCase())))
  );

  // Sort tasks if specified
  const sortedTasks = [...filteredTasks].sort((a, b) => {
    if (!a || !b) return 0; // Handle null/undefined tasks

    if (sortOption === 'title') {
      return order === 'asc'
        ? (a.title || '').localeCompare(b.title || '')
        : (b.title || '').localeCompare(a.title || '');
    }
    // Default sort by creation date
    return order === 'asc'
      ? new Date(a.createdAt || a.createdAt).getTime() - new Date(b.createdAt || b.createdAt).getTime()
      : new Date(b.createdAt || b.createdAt).getTime() - new Date(a.createdAt || a.createdAt).getTime();
  });

  const handleStatusChange = (value: string) => {
    setStatusFilter(value as any);
    setFilters({ status: value as any });
  };

  const handleSortChange = (value: string) => {
    setSortOption(value as any);
    setFilters({ sort: value as any });
  };

  const handleOrderChange = () => {
    const newOrder = order === 'asc' ? 'desc' : 'asc';
    setOrder(newOrder);
    setFilters({ order: newOrder });
  };

  if (loading) {
    return (
      <div className="space-y-4">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="p-4 rounded-lg border bg-gray-100 dark:bg-gray-800 animate-pulse">
            <div className="flex items-center gap-3">
              <div className="h-5 w-5 rounded bg-gray-300 dark:bg-gray-600"></div>
              <div className="flex-1 space-y-2">
                <div className="h-4 bg-gray-300 dark:bg-gray-600 rounded w-3/4"></div>
                <div className="h-3 bg-gray-300 dark:bg-gray-600 rounded w-1/2"></div>
              </div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <p className="text-red-500">{error}</p>
      </div>
    );
  }

  if (sortedTasks.length === 0) {
    return <EmptyTasks />;
  }

  return (
    <div className="space-y-4">
      {/* Controls for filtering and sorting */}
      <div className="flex flex-wrap gap-4 items-center">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
          <Input
            type="text"
            placeholder="Search tasks..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10"
          />
        </div>

        <div className="flex items-center gap-2">
          <span className="text-sm font-medium">Status:</span>
          <Select value={statusFilter} onValueChange={handleStatusChange}>
            <SelectTrigger className="w-[120px]">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All</SelectItem>
              <SelectItem value="pending">Pending</SelectItem>
              <SelectItem value="completed">Completed</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-sm font-medium">Sort by:</span>
          <Select value={sortOption} onValueChange={handleSortChange}>
            <SelectTrigger className="w-[120px]">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="created">Date</SelectItem>
              <SelectItem value="title">Title</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <Button variant="outline" size="sm" onClick={handleOrderChange}>
          {order === 'asc' ? '↑' : '↓'}
        </Button>
      </div>

      {/* Task list */}
      <AnimatePresence>
        <div className="space-y-3">
          {sortedTasks.map((task) => (
            <motion.div
              key={task.id}
              layout
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.2 }}
            >
              <TaskCard task={task} />
            </motion.div>
          ))}
        </div>
      </AnimatePresence>
    </div>
  );
}