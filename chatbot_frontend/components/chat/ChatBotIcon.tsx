'use client';

import { useState } from 'react';
import { Bot } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import TodoChatPanel from './TodoChatPanel';

interface ChatBotIconProps {
  userId: string;
}

export const ChatBotIcon = ({ userId }: ChatBotIconProps) => {
  const [isOpen, setIsOpen] = useState(false);

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  return (
    <>
      {/* 🔥 GUARANTEED VISIBILITY CHAT ICON */}
      <div
        onClick={toggleChat}
        style={{
          position: "fixed",
          bottom: "20px",
          right: "20px",
          width: "60px",
          height: "60px",
          borderRadius: "50%",
          backgroundColor: "#111",
          color: "#fff",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          cursor: "pointer",
          fontSize: "26px",
          zIndex: 2147483647, // 🔥 MAX z-index
          boxShadow: "0 12px 30px rgba(0,0,0,0.35)",
          border: "none",
          outline: "none"
        }}
        aria-label="Open chatbot"
      >
        <Bot className="h-6 w-6" />
      </div>

      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="max-w-2xl max-h-[80vh] flex flex-col">
          <DialogHeader>
            <DialogTitle>Todo AI Assistant</DialogTitle>
          </DialogHeader>
          <div className="flex-grow overflow-hidden">
            <TodoChatPanel userId={userId} />
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};
