import React, { useState } from 'react';
import AISidebar from './AISidebar';
import NoteManager from './NoteManager';
import logo from '../logo.png';
import './MainApp.css';

const MainApp = ({ onLogout }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const userEmail = localStorage.getItem('user_email') || 'User';

  return (
    <div className="main-app">
      <header className="app-header">
        <div className="header-left">
          <img src={logo} alt="Memory Assistant" className="app-logo-img" />
          <span className="app-logo">Memory Assistant</span>
        </div>
        <div className="header-right">
          <button 
            className="ai-button"
            onClick={() => setSidebarOpen(true)}
            title="Open AI Assistant"
          >
            🤖 AI
          </button>
          <span className="user-email">{userEmail}</span>
          <button className="logout-button" onClick={onLogout}>
            Logout
          </button>
        </div>
      </header>

      <main className="app-main">
        <div className="main-content">
          <NoteManager />
        </div>
      </main>

      <AISidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
    </div>
  );
};

export default MainApp;

