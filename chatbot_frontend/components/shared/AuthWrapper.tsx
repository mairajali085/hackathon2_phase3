'use client';

import { AuthProvider } from '@/lib/auth';
import { AuthSyncProvider } from '@/components/auth/AuthSyncProvider';
import { Toaster } from '@/components/ui/sonner';
import { ReactNode } from 'react';

interface AuthWrapperProps {
  children: ReactNode;
}

export default function AuthWrapper({ children }: AuthWrapperProps) {
  return (
    <AuthProvider>
      <AuthSyncProvider>
        {children}
        <Toaster />
      </AuthSyncProvider>
    </AuthProvider>
  );
}