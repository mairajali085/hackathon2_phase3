'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { Checkbox } from '@/components/ui/checkbox';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Trash2, Edit3, Clock, Flag, Folder } from 'lucide-react';
import { Task } from '@/types';
import { useTasksStore } from '@/hooks/useTasks';
import { toast } from 'sonner';

interface TaskCardProps {
  task: Task;
}

export function TaskCard({ task }: TaskCardProps) {
  const { updateTask, deleteTask, userId } = useTasksStore();
  const [isEditing, setIsEditing] = useState(false);
  const [editText, setEditText] = useState(task.title);

  const handleToggle = async () => {
    if (!userId) return;
    try {
      await updateTask(userId, task.id, { completed: !task.completed });
      toast.success(`Task marked as ${!task.completed ? 'completed' : 'incomplete'}`);
    } catch (error) {
      toast.error('Failed to update task');
    }
  };

  const handleDelete = async () => {
    if (!userId) return;
    try {
      await deleteTask(userId, task.id);
      toast.success('Task deleted');
    } catch (error) {
      toast.error('Failed to delete task');
    }
  };

  const handleSaveEdit = async () => {
    if (!userId) return;
    try {
      await updateTask(userId, task.id, { title: editText });
      setIsEditing(false);
      toast.success('Task updated');
    } catch (error) {
      toast.error('Failed to update task');
    }
  };

  // Helper function to get priority badge style
  const getPriorityBadgeVariant = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'destructive';
      case 'medium':
        return 'default';
      case 'low':
        return 'secondary';
      default:
        return 'default';
    }
  };

  // Helper function to get status badge style
  const getStatusBadgeVariant = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'in-progress':
        return 'default';
      case 'cancelled':
        return 'secondary';
      case 'pending':
        return 'outline';
      default:
        return 'outline';
    }
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      whileHover={{ y: -2 }}
      className={`p-4 rounded-lg border shadow-sm transition-all ${
        task.completed ? 'bg-green-50/30 dark:bg-green-950/20' : 'bg-white dark:bg-gray-800'
      }`}
    >
      <div className="flex items-start gap-3">
        <Checkbox
          checked={task.completed}
          onCheckedChange={handleToggle}
          className="mt-1"
        />

        <div className="flex-1 min-w-0">
          {isEditing ? (
            <input
              type="text"
              value={editText}
              onChange={(e) => setEditText(e.target.value)}
              onBlur={handleSaveEdit}
              onKeyDown={(e) => e.key === 'Enter' && handleSaveEdit()}
              autoFocus
              className="w-full bg-transparent border-b border-gray-300 dark:border-gray-600 focus:outline-none focus:border-blue-500"
            />
          ) : (
            <div
              onClick={() => setIsEditing(true)}
              className={`cursor-pointer ${task.completed ? 'line-through text-gray-500 dark:text-gray-400' : ''}`}
            >
              <h3 className="font-medium">{task.title}</h3>
              {task.description && (
                <p className="text-sm text-gray-500 dark:text-gray-400 mt-1 truncate">
                  {task.description}
                </p>
              )}
            </div>
          )}

          <div className="flex flex-wrap items-center gap-2 mt-2">
            {/* Priority Badge */}
            <Badge variant={getPriorityBadgeVariant(task.priority)} className="text-xs">
              <Flag className="h-3 w-3 mr-1" />
              {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
            </Badge>

            {/* Status Badge */}
            <Badge variant={getStatusBadgeVariant(task.status)} className="text-xs">
              {task.status === 'in-progress' ? 'In Progress' : task.status.charAt(0).toUpperCase() + task.status.slice(1)}
            </Badge>

            {/* Category Badge */}
            {task.category && (
              <Badge variant="outline" className="text-xs">
                <Folder className="h-3 w-3 mr-1" />
                {task.category}
              </Badge>
            )}

            {/* Due Date */}
            {task.due_date && (
              <div className="flex items-center gap-1 text-xs text-gray-500 dark:text-gray-400">
                <Clock className="h-3 w-3" />
                {new Date(task.due_date).toLocaleDateString()}
              </div>
            )}
          </div>

          <div className="flex items-center gap-2 mt-2 text-xs text-gray-500 dark:text-gray-400">
            <span>Created: {new Date(task.createdAt).toLocaleDateString()}</span>
          </div>
        </div>

        <div className="flex gap-1">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setIsEditing(true)}
            className="h-8 w-8 p-0"
          >
            <Edit3 className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={handleDelete}
            className="h-8 w-8 p-0 text-red-500 hover:text-red-700"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </motion.div>
  );
}