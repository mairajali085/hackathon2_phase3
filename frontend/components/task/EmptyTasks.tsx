import { PlusCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';

export function EmptyTasks() {
  return (
    <div className="text-center py-12">
      <div className="mx-auto h-24 w-24 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
        <PlusCircle className="h-12 w-12 text-blue-500 dark:text-blue-400" />
      </div>
      <h3 className="mt-4 text-lg font-medium">No tasks yet</h3>
      <p className="mt-2 text-gray-500 dark:text-gray-400">
        Get started by creating your first task.
      </p>
      <div className="mt-6">
        <Button>
          <PlusCircle className="mr-2 h-4 w-4" />
          Create Task
        </Button>
      </div>
    </div>
  );
}