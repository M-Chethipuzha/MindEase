import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import { FaSun, FaMoon } from 'react-icons/fa';

function App() {
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    const savedTheme = localStorage.getItem('darkMode');
    if (savedTheme) {
      setDarkMode(JSON.parse(savedTheme));
    }
  }, []);

  useEffect(() => {
    localStorage.setItem('darkMode', JSON.stringify(darkMode));
    if (darkMode) {
      document.body.classList.add('dark');
    } else {
      document.body.classList.remove('dark');
    }
  }, [darkMode]);

  const toggleDarkMode = () => {
    setDarkMode(!darkMode);
  };

  return (
    <div className={`App ${darkMode ? 'dark' : ''}`}>
      <header className="app-header">
        <div className="header-content">
          <h1 className="app-title">
            <span className="logo">🧠</span>
            MindEase
          </h1>
          <p className="app-subtitle">Your compassionate AI companion</p>
          <button 
            className="theme-toggle"
            onClick={toggleDarkMode}
            aria-label="Toggle dark mode"
          >
            {darkMode ? <FaSun /> : <FaMoon />}
          </button>
        </div>
      </header>
      
      <main className="app-main">
        <ChatInterface darkMode={darkMode} />
      </main>
      
      <footer className="app-footer">
        <p className="disclaimer">
          ⚠️ MindEase provides emotional support but is not a replacement for professional therapy. 
          In crisis situations, please contact emergency services or a crisis hotline.
        </p>
      </footer>
    </div>
  );
}

export default App;
