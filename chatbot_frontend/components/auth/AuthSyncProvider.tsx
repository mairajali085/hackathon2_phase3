'use client';

import { ReactNode, useEffect } from 'react';
import { useAuth } from '@/lib/auth';
import { useTasksStore } from '@/hooks/useTasks';

interface AuthSyncProviderProps {
  children: ReactNode;
}

export function AuthSyncProvider({ children }: AuthSyncProviderProps) {
  const { user, isAuthenticated } = useAuth();
  const { setUserId } = useTasksStore();

  useEffect(() => {
    // Sync the user ID with the tasks store when authentication state changes
    if (isAuthenticated && user?.id) {
      setUserId(user.id);
    } else if (!isAuthenticated) {
      setUserId(null); // Clear the userId when user logs out
    }
  }, [isAuthenticated, user, setUserId]);

  return <>{children}</>;
}