import React, { useState } from 'react';
import NoteManager from './NoteManager';
import TodoManager from './TodoManager';
import VoiceInterface from './VoiceInterface';
import './AISidebar.css';

const AISidebar = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState('notes');

  if (!isOpen) return null;

  return (
    <>
      <div className="sidebar-overlay" onClick={onClose}></div>
      <div className="ai-sidebar">
        <div className="sidebar-header">
          <h2>🤖 AI Assistant</h2>
          <button className="sidebar-close" onClick={onClose}>×</button>
        </div>
        
        <div className="sidebar-tabs">
          <button
            className={`sidebar-tab ${activeTab === 'notes' ? 'active' : ''}`}
            onClick={() => setActiveTab('notes')}
          >
            📝 Notes
          </button>
          <button
            className={`sidebar-tab ${activeTab === 'todos' ? 'active' : ''}`}
            onClick={() => setActiveTab('todos')}
          >
            ✅ Todos
          </button>
          <button
            className={`sidebar-tab ${activeTab === 'voice' ? 'active' : ''}`}
            onClick={() => setActiveTab('voice')}
          >
            🎤 Voice
          </button>
        </div>

        <div className="sidebar-content">
          {activeTab === 'notes' && <NoteManager />}
          {activeTab === 'todos' && <TodoManager />}
          {activeTab === 'voice' && <VoiceInterface />}
        </div>
      </div>
    </>
  );
};

export default AISidebar;

