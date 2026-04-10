import React from 'react';
import { Wifi, WifiOff, Loader2 } from 'lucide-react';

const StatusIndicator = ({ isConnected, isTyping }) => {
  return (
    <div className="flex items-center justify-between px-4 py-2 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
      <div className="flex items-center space-x-2">
        <div className={`flex items-center space-x-1 text-xs ${
          isConnected ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'
        }`}>
          {isConnected ? (
            <>
              <Wifi className="w-3 h-3" />
              <span>Online</span>
            </>
          ) : (
            <>
              <WifiOff className="w-3 h-3" />
              <span>Offline</span>
            </>
          )}
        </div>
      </div>
      
      {isTyping && (
        <div className="flex items-center space-x-2 text-xs text-gray-500 dark:text-gray-400">
          <Loader2 className="w-3 h-3 animate-spin" />
          <span>DevOps Assistant is typing...</span>
        </div>
      )}
    </div>
  );
};

export default StatusIndicator;
