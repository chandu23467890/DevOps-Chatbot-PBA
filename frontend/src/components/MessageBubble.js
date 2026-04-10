import React, { useState } from 'react';
import { Copy, ThumbsUp, ThumbsDown, Check, AlertCircle } from 'lucide-react';
import { chatService } from '../services/chatService';
import { useChat } from '../contexts/ChatContext';

const MessageBubble = ({ message }) => {
  const [feedback, setFeedback] = useState(null);
  const [copied, setCopied] = useState(false);
  const { sendMessage } = useChat();

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error('Failed to copy text:', error);
    }
  };

  const handleFeedback = async (type) => {
    if (feedback) return;
    
    try {
      await chatService.submitFeedback(message.id, { type });
      setFeedback(type);
    } catch (error) {
      console.error('Failed to submit feedback:', error);
    }
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const renderContent = () => {
    if (message.isError) {
      return (
        <div className="flex items-center space-x-2 text-red-600 dark:text-red-400">
          <AlertCircle className="w-4 h-4" />
          <span>{message.content}</span>
        </div>
      );
    }

    // Handle code blocks
    const content = message.content;
    const codeBlockRegex = /```(\w+)?\n([\s\S]*?)```/g;
    const parts = [];
    let lastIndex = 0;
    let match;

    while ((match = codeBlockRegex.exec(content)) !== null) {
      // Add text before code block
      if (match.index > lastIndex) {
        parts.push({
          type: 'text',
          content: content.substring(lastIndex, match.index),
        });
      }

      // Add code block
      parts.push({
        type: 'code',
        language: match[1] || 'text',
        content: match[2],
      });

      lastIndex = match.index + match[0].length;
    }

    // Add remaining text
    if (lastIndex < content.length) {
      parts.push({
        type: 'text',
        content: content.substring(lastIndex),
      });
    }

    return parts.map((part, index) => {
      if (part.type === 'code') {
        return (
          <div key={index} className="my-2">
            <div className="bg-gray-900 text-gray-100 rounded-lg p-3 overflow-x-auto">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-gray-400 font-mono">
                  {part.language}
                </span>
                <button
                  onClick={() => navigator.clipboard.writeText(part.content)}
                  className="text-xs text-gray-400 hover:text-white transition-colors"
                >
                  Copy
                </button>
              </div>
              <pre className="text-sm font-mono whitespace-pre-wrap">
                <code>{part.content}</code>
              </pre>
            </div>
          </div>
        );
      }
      
      return (
        <p key={index} className="whitespace-pre-wrap">
          {part.content}
        </p>
      );
    });
  };

  return (
    <div className={`flex items-start space-x-3 ${message.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        message.sender === 'user'
          ? 'bg-primary-600 text-white'
          : 'bg-gradient-to-r from-primary-500 to-primary-600 text-white'
      }`}>
        <span className="font-bold text-sm">
          {message.sender === 'user' ? 'U' : 'D'}
        </span>
      </div>
      
      <div className={`max-w-xs lg:max-w-2xl flex-1`}>
        <div className={`message-bubble ${
          message.sender === 'user' ? 'message-user' : 'message-bot'
        }`}>
          {renderContent()}
          
          {message.confidence && (
            <div className="mt-2 pt-2 border-t border-gray-200 dark:border-gray-600">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500 dark:text-gray-400">
                  Confidence: {Math.round(message.confidence * 100)}%
                </span>
                <div className="flex items-center space-x-1">
                  <button
                    onClick={() => handleFeedback('positive')}
                    className={`p-1 rounded transition-colors ${
                      feedback === 'positive'
                        ? 'text-green-600 bg-green-100 dark:bg-green-900/30'
                        : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
                    }`}
                    title="Helpful"
                  >
                    <ThumbsUp className="w-3 h-3" />
                  </button>
                  <button
                    onClick={() => handleFeedback('negative')}
                    className={`p-1 rounded transition-colors ${
                      feedback === 'negative'
                        ? 'text-red-600 bg-red-100 dark:bg-red-900/30'
                        : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
                    }`}
                    title="Not helpful"
                  >
                    <ThumbsDown className="w-3 h-3" />
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
        
        <div className={`flex items-center space-x-2 mt-1 text-xs text-gray-500 dark:text-gray-400 ${
          message.sender === 'user' ? 'justify-end' : ''
        }`}>
          <span>{formatTimestamp(message.timestamp)}</span>
          
          {message.sender === 'bot' && (
            <button
              onClick={handleCopy}
              className="flex items-center space-x-1 hover:text-gray-700 dark:hover:text-gray-300 transition-colors"
              title="Copy message"
            >
              {copied ? (
                <Check className="w-3 h-3" />
              ) : (
                <Copy className="w-3 h-3" />
              )}
            </button>
          )}
        </div>
        
        {message.suggestions && message.suggestions.length > 0 && (
          <div className="mt-2 space-y-1">
            <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Suggested follow-ups:</p>
            {message.suggestions.map((suggestion, index) => (
              <button
                key={index}
                onClick={() => {
                  // Send the suggestion as a new message
                  sendMessage(suggestion);
                }}
                className="block w-full text-left px-3 py-2 text-sm bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 rounded-lg transition-colors text-gray-700 dark:text-gray-300"
              >
                {suggestion}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default MessageBubble;
