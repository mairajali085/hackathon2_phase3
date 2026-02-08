'use client';

import { ChatPanel } from './ChatPanel';

interface TodoChatPanelProps {
  userId: string;
}

export default function TodoChatPanel({ userId }: TodoChatPanelProps) {
  return (
    <div style={{ height: "100%", color: "white" }}>
      <div style={{ height: "100%" }}>
        <ChatPanel userId={userId} />
      </div>
    </div>
  );
}