'use client';

import { ChatBotIcon } from './ChatBotIcon';
import { useAuth } from '@/lib/auth';

export default function ChatbotRootWrapper() {
  const { user, isAuthenticated } = useAuth();

  // Only show the chatbot icon if user is authenticated
  if (!isAuthenticated || !user?.id) {
    return null;
  }

  return <ChatBotIcon userId={user.id} />;
}