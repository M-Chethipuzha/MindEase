import React, { useState, useRef, useEffect } from 'react';
import { FaPaperPlane, FaMicrophone, FaUser, FaRobot, FaStop } from 'react-icons/fa';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ChatInterface = ({ darkMode }) => {
  const [messages, setMessages] = useState([
    {
      id: '1',
      role: 'assistant',
      content: "Hello! I'm MindEase, your compassionate AI companion. I'm here to listen and support you. How are you feeling today?",
      timestamp: new Date(),
      audioUrl: null
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [error, setError] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [retryCount, setRetryCount] = useState(0);
  const [isRetrying, setIsRetrying] = useState(false);

  const messagesEndRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const inputRef = useRef(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    checkConnection();
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const checkConnection = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      setIsConnected(response.ok);
    } catch (error) {
      setIsConnected(false);
    }
  };

  const sendMessage = async (message, isRetry = false) => {
    if (!message.trim()) return;

    setError(null);
    if (!isRetry) {
      setIsLoading(true);
      setRetryCount(0);
    } else {
      setIsRetrying(true);
    }

    // Add user message
    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: new Date(),
      audioUrl: null
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 60000); // 60 second timeout

      const response = await fetch(`${API_BASE_URL}/api/v1/chat/text`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: message,
          conversation_id: conversationId
        }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Set conversation ID if new
      if (!conversationId) {
        setConversationId(data.conversation_id);
      }

      // Add assistant message
      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date(data.timestamp),
        audioUrl: data.audio_url,
        isCrisis: data.is_crisis_detected,
        crisisResources: data.crisis_resources
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Play audio if available
      if (data.audio_url) {
        playAudio(data.audio_url);
      }

    } catch (error) {
      console.error('Error sending message:', error);
      
      let errorMessage = "I'm sorry, I'm having trouble connecting right now. Please try again in a moment.";
      let canRetry = false;
      
      if (error.name === 'AbortError') {
        errorMessage = "The request timed out. Please check your connection and try again.";
        canRetry = true;
      } else if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        errorMessage = "Network connection issue. Please check your internet connection and try again.";
        canRetry = true;
      }
      
      setError(errorMessage);
      
      // Add error message with retry option
      const errorMsg = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: errorMessage,
        timestamp: new Date(),
        audioUrl: null,
        canRetry: canRetry,
        originalMessage: message
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
      setIsRetrying(false);
    }
  };

  const retryMessage = async (originalMessage) => {
    // Remove the error message
    setMessages(prev => prev.filter(msg => !msg.canRetry));
    // Retry sending the message
    await sendMessage(originalMessage, true);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage(inputMessage);
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await sendAudioMessage(audioBlob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting recording:', error);
      setError('Unable to access microphone. Please check your permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const sendAudioMessage = async (audioBlob) => {
    setIsLoading(true);
    setError(null);

    try {
      // Convert blob to base64
      const arrayBuffer = await audioBlob.arrayBuffer();
      const uint8Array = new Uint8Array(arrayBuffer);
      const base64Audio = btoa(String.fromCharCode(...uint8Array));

      const response = await fetch(`${API_BASE_URL}/api/v1/chat/voice`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          audio_data: base64Audio,
          format: 'wav'
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Add user message (transcribed)
      const userMessage = {
        id: Date.now().toString(),
        role: 'user',
        content: data.response.split('\n')[0], // First line should be transcription
        timestamp: new Date(),
        audioUrl: null
      };

      // Add assistant message
      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date(data.timestamp),
        audioUrl: data.audio_url,
        isCrisis: data.is_crisis_detected,
        crisisResources: data.crisis_resources
      };

      setMessages(prev => [...prev, userMessage, assistantMessage]);

      // Set conversation ID if new
      if (!conversationId) {
        setConversationId(data.conversation_id);
      }

      // Play audio response
      if (data.audio_url) {
        playAudio(data.audio_url);
      }

    } catch (error) {
      console.error('Error sending audio message:', error);
      setError('Failed to process audio message. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const playAudio = (audioUrl) => {
    try {
      const audio = new Audio(audioUrl);
      audio.play().catch(error => {
        console.error('Error playing audio:', error);
      });
    } catch (error) {
      console.error('Error creating audio:', error);
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2 className="chat-title">MindEase Chat</h2>
        <div className="chat-status">
          <span className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}></span>
          {isConnected ? 'Connected' : 'Connecting...'}
        </div>
      </div>

      <div className="chat-messages">
        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {messages.map((message) => (
          <div key={message.id} className={`message ${message.role}`}>
            <div className="message-avatar">
              {message.role === 'user' ? <FaUser /> : <FaRobot />}
            </div>
            <div className="message-content">
              {message.content}
              {message.isCrisis && message.crisisResources && (
                <div className="crisis-alert">
                  <h4>🆘 Crisis Support Resources</h4>
                  <div className="crisis-resources">
                    {message.crisisResources.us && (
                      <div>
                        <strong>US:</strong>
                        <ul>
                          <li>Call: {message.crisisResources.us.hotline}</li>
                          <li>Text: {message.crisisResources.us.text}</li>
                          <li>
                            Web: <a href={message.crisisResources.us.website} target="_blank" rel="noopener noreferrer">
                              Crisis Support
                            </a>
                          </li>
                        </ul>
                      </div>
                    )}
                    {message.crisisResources.international && (
                      <div>
                        <strong>International:</strong>
                        <ul>
                          <li>
                            <a href={message.crisisResources.international.website} target="_blank" rel="noopener noreferrer">
                              Find a Helpline
                            </a>
                          </li>
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              )}
              {message.canRetry && (
                <div className="message-actions">
                  <button 
                    className="retry-button"
                    onClick={() => retryMessage(message.originalMessage)}
                    disabled={isLoading || isRetrying}
                  >
                    {isRetrying ? 'Retrying...' : 'Retry'}
                  </button>
                </div>
              )}
              <div className="message-time">
                {formatTime(message.timestamp)}
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="message assistant">
            <div className="message-avatar">
              <FaRobot />
            </div>
            <div className="message-content">
              <div className="loading-indicator">
                <div className="typing-indicator">
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                </div>
                <span>MindEase is typing...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <form onSubmit={handleSubmit} className="input-container">
          <div className="text-input-wrapper">
            <textarea
              ref={inputRef}
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message here..."
              className="message-input"
              disabled={isLoading}
              onKeyPress={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSubmit(e);
                }
              }}
            />
          </div>
          
          <button
            type="submit"
            className="send-button"
            disabled={isLoading || !inputMessage.trim()}
          >
            <FaPaperPlane />
          </button>

          <button
            type="button"
            className={`voice-button ${isRecording ? 'recording' : ''}`}
            onMouseDown={startRecording}
            onMouseUp={stopRecording}
            onTouchStart={startRecording}
            onTouchEnd={stopRecording}
            disabled={isLoading}
          >
            {isRecording ? <FaStop /> : <FaMicrophone />}
          </button>
        </form>
        
        {isRecording && (
          <div className="loading-indicator">
            <span>🎤 Recording... Release to send</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatInterface;
