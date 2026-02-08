// Note: Since we're building a custom chat interface that connects to our backend API,
// this component will serve as a wrapper that might be used to integrate with OpenAI ChatKit
// if we decide to use it in the future. For now, our ChatPanel provides the full functionality.

import { ChatPanel } from './ChatPanel';

interface ChatKitWrapperProps {
  userId: string;
}

export const ChatKitWrapper = ({ userId }: ChatKitWrapperProps) => {
  return <ChatPanel userId={userId} />;
};