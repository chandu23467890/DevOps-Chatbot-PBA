import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import ChatInterface from './components/ChatInterface';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import { ThemeProvider } from './contexts/ThemeContext';
import { ChatProvider } from './contexts/ChatContext';
import { SocketProvider } from './contexts/SocketContext';
import './index.css';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);

  return (
    <ThemeProvider>
      <SocketProvider>
        <ChatProvider>
          <Router>
            <div className="flex h-screen bg-gray-50 dark:bg-gray-900">
              <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />
              
              <div className={`flex-1 flex flex-col transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-0'}`}>
                <Header onToggleSidebar={() => setSidebarOpen(!sidebarOpen)} />
                
                <main className="flex-1 overflow-hidden">
                  <Routes>
                    <Route path="/" element={<ChatInterface />} />
                    <Route path="/chat/:conversationId" element={<ChatInterface />} />
                  </Routes>
                </main>
              </div>
            </div>
          </Router>
        </ChatProvider>
      </SocketProvider>
    </ThemeProvider>
  );
}

export default App;
