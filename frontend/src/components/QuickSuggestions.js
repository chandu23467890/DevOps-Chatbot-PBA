import React from 'react';
import { Zap, AlertTriangle, Settings, Package, GitBranch, Server } from 'lucide-react';

const QuickSuggestions = ({ onSuggestionClick }) => {
  const suggestions = [
    {
      icon: <AlertTriangle className="w-5 h-5" />,
      title: "Fix deployment error",
      text: "Help me troubleshoot a failed deployment",
      color: "bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 border-red-200 dark:border-red-700"
    },
    {
      icon: <Package className="w-5 h-5" />,
      title: "Docker issue",
      text: "I'm having problems with Docker containers",
      color: "bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-700"
    },
    {
      icon: <GitBranch className="w-5 h-5" />,
      title: "CI/CD pipeline help",
      text: "My CI/CD pipeline is failing",
      color: "bg-green-50 dark:bg-green-900/20 text-green-600 dark:text-green-400 border-green-200 dark:border-green-700"
    },
    {
      icon: <Server className="w-5 h-5" />,
      title: "Kubernetes troubleshooting",
      text: "Help with Kubernetes cluster issues",
      color: "bg-purple-50 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400 border-purple-200 dark:border-purple-700"
    },
    {
      icon: <Settings className="w-5 h-5" />,
      title: "Configuration problem",
      text: "I need help with configuration files",
      color: "bg-yellow-50 dark:bg-yellow-900/20 text-yellow-600 dark:text-yellow-400 border-yellow-200 dark:border-yellow-700"
    },
    {
      icon: <Zap className="w-5 h-5" />,
      title: "Performance optimization",
      text: "How can I improve system performance?",
      color: "bg-indigo-50 dark:bg-indigo-900/20 text-indigo-600 dark:text-indigo-400 border-indigo-200 dark:border-indigo-700"
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 max-w-4xl mx-auto">
      {suggestions.map((suggestion, index) => (
        <button
          key={index}
          onClick={() => onSuggestionClick(suggestion.text)}
          className={`p-4 rounded-lg border transition-all duration-200 hover:shadow-md hover:scale-105 text-left ${suggestion.color}`}
        >
          <div className="flex items-center space-x-3 mb-2">
            <div className="flex-shrink-0">
              {suggestion.icon}
            </div>
            <h3 className="font-semibold text-sm">
              {suggestion.title}
            </h3>
          </div>
          <p className="text-xs opacity-80">
            {suggestion.text}
          </p>
        </button>
      ))}
    </div>
  );
};

export default QuickSuggestions;
