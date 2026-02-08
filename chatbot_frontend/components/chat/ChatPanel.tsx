'use client';

import { useState, useRef, useEffect } from 'react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Send, Bot, User } from 'lucide-react';
import { useAuth } from '@/lib/auth';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  timestamp: string;
  tool_calls?: any[];
  tool_call_result?: any[];
}

interface ChatPanelProps {
  userId: string;
}

export const ChatPanel = ({ userId }: ChatPanelProps) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const { token } = useAuth();

  // Load conversation history on mount
  useEffect(() => {
    const loadHistory = async () => {
      try {
        const response = await fetch(`http://localhost:8005/api/${userId}/conversations`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });

        if (response.ok) {
          const data = await response.json();
          if (data.conversations && data.conversations.length > 0) {
            // Load the most recent conversation
            const latestConv = data.conversations[0];
            setCurrentConversationId(latestConv.id);

            const historyResponse = await fetch(`http://localhost:8005/api/${userId}/conversations/${latestConv.id}`, {
              headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json',
              },
            });

            if (historyResponse.ok) {
              const historyData = await historyResponse.json();
              if (historyData.history) {
                setMessages(historyData.history.map((msg: any) => ({
                  id: msg.id || Math.random().toString(36).substr(2, 9),
                  role: msg.role,
                  content: msg.content,
                  timestamp: msg.timestamp,
                  tool_calls: msg.tool_calls,
                  tool_call_result: msg.tool_call_result,
                })));
              }
            }
          }
        }
      } catch (error) {
        console.error('Error loading conversation history:', error);
      }
    };

    loadHistory();
  }, [userId, token]);

  // Scroll to bottom when messages change
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputValue.trim() || isLoading) return;

    // Add user message to chat
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputValue,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const res = await fetch(`http://localhost:8005/api/${userId}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}` },
        body: JSON.stringify({
          message: inputValue,
          conversation_id: currentConversationId || undefined,
        })
      })

      const data = await res.json()

      if (!res.ok) {
        console.error("Backend error:", data)

        // Show backend-provided error message to the user when available
        const backendMessage = data.error || data.detail || data.message || JSON.stringify(data)

        setMessages(prev => [
          ...prev,
          {
            id: Date.now().toString(),
            role: "assistant",
            content: backendMessage,
            timestamp: new Date().toISOString(),
          }
        ])

        setIsLoading(false)
        return
      }

      // Add assistant response to chat
      const assistantMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date().toISOString(),
        tool_calls: data.tool_calls,
        tool_call_result: data.tool_results,
      };

      setMessages(prev => [...prev, assistantMessage])

    } catch (err) {
      console.error("Chat error:", err)
      setMessages(prev => [
        ...prev,
        {
          id: Date.now().toString(),
          role: "assistant",
          content: "Sorry, I encountered an error processing your request.",
          timestamp: new Date().toISOString(),
        }
      ])
    } finally {
      setIsLoading(false);
    }
  };


  return (
    <div className="flex flex-col h-full bg-background border rounded-lg">
      <div className="p-4 border-b">
        <h2 className="text-xl font-semibold flex items-center gap-2">
          <Bot className="h-5 w-5" />
          Todo AI Assistant
        </h2>
        <p className="text-sm text-muted-foreground">Manage your tasks with natural language</p>
      </div>

      <ScrollArea className="flex-grow p-4" ref={scrollAreaRef}>
        <div className="space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-lg p-3 ${
                  message.role === 'user'
                    ? 'bg-primary text-primary-foreground'
                    : 'bg-secondary text-secondary-foreground'
                }`}
              >
                <div className="flex items-start gap-2">
                  {message.role !== 'user' && (
                    <Bot className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  )}
                  <div className="flex-1">
                    <p>{message.content}</p>
                    {message.tool_calls && message.tool_calls.length > 0 && (
                      <div className="mt-2 text-xs opacity-75">
                        <p>Used tools:</p>
                        <ul className="list-disc pl-4">
                          {message.tool_calls.map((call, idx) => (
                            <li key={idx}>{call.name}: {JSON.stringify(call.arguments)}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                  {message.role === 'user' && (
                    <User className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  )}
                </div>
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex justify-start">
              <div className="max-w-[80%] rounded-lg p-3 bg-secondary text-secondary-foreground">
                <div className="flex items-center gap-2">
                  <Bot className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  <div className="flex space-x-1">
                    <div className="h-2 w-2 bg-muted-foreground rounded-full animate-bounce"></div>
                    <div className="h-2 w-2 bg-muted-foreground rounded-full animate-bounce delay-75"></div>
                    <div className="h-2 w-2 bg-muted-foreground rounded-full animate-bounce delay-150"></div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </ScrollArea>

      <form onSubmit={handleSubmit} className="p-4 border-t">
        <div className="flex gap-2">
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask me to add, complete, or manage your tasks..."
            disabled={isLoading}
            className="flex-1"
          />
          <Button type="submit" disabled={isLoading || !inputValue.trim()}>
            <Send className="h-4 w-4" />
          </Button>
        </div>
        <p className="text-xs text-muted-foreground mt-2">
          Example: "Add a task: Buy groceries" or "Complete the meeting task"
        </p>
      </form>
    </div>
  );
};