"use client";

import { useEffect, useRef, useState } from "react";
import { Plus, MessageSquare, Settings, Trash2 } from "lucide-react";

type Sender = "user" | "bot";

interface ChatMessage {
  id: string;
  sender: Sender;
  text: string;
  timestamp: Date;
}

interface ChatSession {
  id: string;
  title: string;
  messages: ChatMessage[];
  createdAt: Date;
  updatedAt: Date;
}

const API_BASE_URL = "http://localhost:8000";

// Function to safely render HTML content
function createMarkup(html: string) {
  return { __html: html };
}

// Component to render formatted message content
function MessageContent({ text }: { text: string }) {
  // Clean up the text and convert to proper HTML
  let processedText = text;
  
  // Convert **text** to <strong> tags
  processedText = processedText.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  
  // Convert bullet points to proper HTML
  processedText = processedText.replace(/^•\s+/gm, '<li>');
  processedText = processedText.replace(/^vs\.\s+/gm, '<li><strong>vs. ');
  
  // Wrap consecutive bullet points in <ul> tags
  const lines = processedText.split('\n');
  const processedLines = [];
  let inList = false;
  
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    
    if (line.startsWith('<li>')) {
      if (!inList) {
        processedLines.push('<ul>');
        inList = true;
      }
      processedLines.push(line);
    } else if (line.trim() === '') {
      if (inList) {
        processedLines.push('</ul>');
        inList = false;
      }
      processedLines.push('<br>');
    } else {
      if (inList) {
        processedLines.push('</ul>');
        inList = false;
      }
      processedLines.push(`<p>${line}</p>`);
    }
  }
  
  // Close any open list
  if (inList) {
    processedLines.push('</ul>');
  }
  
  const htmlContent = processedLines.join('\n');
  
  return (
    <div 
      className="prose prose-sm max-w-none"
      dangerouslySetInnerHTML={createMarkup(htmlContent)}
    />
  );
}

export default function ChatPage() {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const endRef = useRef<HTMLDivElement | null>(null);

  const currentSession = sessions.find(s => s.id === currentSessionId);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [currentSession?.messages.length]);

  async function createNewSession() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/new-session`, {
        method: 'POST',
      });
      const data = await response.json();
      
      const newSession: ChatSession = {
        id: data.session_id,
        title: "New Chat",
        messages: [{
          id: crypto.randomUUID(),
          sender: "bot",
          text: "Hello! I'm your AI assistant. How can I help you today?",
          timestamp: new Date(),
        }],
        createdAt: new Date(),
        updatedAt: new Date(),
      };
      setSessions(prev => [newSession, ...prev]);
      setCurrentSessionId(newSession.id);
    } catch (error) {
      console.error("Failed to create new session:", error);
      // Fallback to local session creation
      const newSession: ChatSession = {
        id: crypto.randomUUID(),
        title: "New Chat",
        messages: [{
          id: crypto.randomUUID(),
          sender: "bot",
          text: "Hello! I'm your AI assistant. How can I help you today?",
          timestamp: new Date(),
        }],
        createdAt: new Date(),
        updatedAt: new Date(),
      };
      setSessions(prev => [newSession, ...prev]);
      setCurrentSessionId(newSession.id);
    }
  }

  function deleteSession(sessionId: string) {
    setSessions(prev => prev.filter(s => s.id !== sessionId));
    if (currentSessionId === sessionId) {
      setCurrentSessionId(sessions[0]?.id || null);
    }
  }

  async function sendMessage() {
    const trimmed = input.trim();
    if (!trimmed || isSending || !currentSessionId) return;

    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      sender: "user",
      text: trimmed,
      timestamp: new Date(),
    };

    setSessions(prev => prev.map(s => 
      s.id === currentSessionId 
        ? {
            ...s,
            messages: [...s.messages, userMsg],
            updatedAt: new Date(),
            title: s.messages.length === 1 ? trimmed.slice(0, 30) + "..." : s.title,
          }
        : s
    ));
    setInput("");
    setIsSending(true);

    try {
      // Call the backend API
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: trimmed,
          session_id: currentSessionId,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.success) {
        const botMsg: ChatMessage = {
          id: crypto.randomUUID(),
          sender: "bot",
          text: data.answer,
          timestamp: new Date(),
        };

        setSessions(prev => prev.map(s => 
          s.id === currentSessionId 
            ? {
                ...s,
                messages: [...s.messages, botMsg],
                updatedAt: new Date(),
              }
            : s
        ));
      } else {
        throw new Error(data.error || "Unknown error occurred");
      }
    } catch (e) {
      console.error("API call failed:", e);
      const errMsg: ChatMessage = {
        id: crypto.randomUUID(),
        sender: "bot",
        text: "Sorry, I'm having trouble connecting to the server. Please check if the backend is running.",
        timestamp: new Date(),
      };
      setSessions(prev => prev.map(s => 
        s.id === currentSessionId 
          ? {
              ...s,
              messages: [...s.messages, errMsg],
              updatedAt: new Date(),
            }
          : s
      ));
    } finally {
      setIsSending(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  }

  if (sessions.length === 0) {
    return (
      <div className="flex h-screen bg-gray-50">
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">RAG Chatbot</h1>
            <p className="text-gray-600 mb-8">Your intelligent document assistant</p>
            <button
              onClick={createNewSession}
              className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors"
            >
              Start New Chat
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-80' : 'w-16'} bg-gray-900 text-white transition-all duration-300 flex flex-col`}>
        <div className="p-4 border-b border-gray-700">
          <button
            onClick={createNewSession}
            className="w-full bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-lg flex items-center gap-2 transition-colors"
          >
            <Plus size={16} />
            {sidebarOpen && "New Chat"}
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto">
          {sessions.slice(0, 3).map((session) => (
            <div
              key={session.id}
              className={`p-3 cursor-pointer hover:bg-gray-800 transition-colors ${
                currentSessionId === session.id ? 'bg-gray-800' : ''
              }`}
              onClick={() => setCurrentSessionId(session.id)}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 min-w-0">
                  <MessageSquare size={16} />
                  {sidebarOpen && (
                    <span className="truncate text-sm">{session.title}</span>
                  )}
                </div>
                {sidebarOpen && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteSession(session.id);
                    }}
                    className="text-gray-400 hover:text-red-400 transition-colors"
                  >
                    <Trash2 size={14} />
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
        
        <div className="p-4 border-t border-gray-700">
          <button className="w-full text-gray-400 hover:text-white flex items-center gap-2 transition-colors">
            <Settings size={16} />
            {sidebarOpen && "Settings"}
          </button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-white border-b px-6 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-lg font-semibold text-gray-900">
              {currentSession?.title || "Chat"}
            </h1>
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-gray-500 hover:text-gray-700"
            >
              ☰
            </button>
          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="max-w-4xl mx-auto space-y-6">
            {currentSession?.messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.sender === "user" ? "justify-end" : "justify-start"}`}
              >
                <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  message.sender === "user"
                    ? "bg-blue-600 text-white"
                    : "bg-gray-100 text-gray-900"
                }`}>
                  <MessageContent text={message.text} />
                  <p className={`text-xs mt-2 ${
                    message.sender === "user" ? "text-blue-100" : "text-gray-500"
                  }`}>
                    {message.timestamp.toLocaleTimeString()}
                  </p>
                </div>
              </div>
            ))}
            <div ref={endRef} />
          </div>
        </div>

        {/* Input */}
        <div className="bg-white border-t p-6">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-end gap-4">
              <textarea
                className="flex-1 resize-none border rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 max-h-32"
                placeholder="Type your message..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={isSending}
                rows={1}
              />
              <button
                onClick={sendMessage}
                disabled={isSending || !input.trim()}
                className="bg-blue-600 text-white px-6 py-3 rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                {isSending ? "Sending..." : "Send"}
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-2">
              Press Enter to send, Shift+Enter for new line
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}


