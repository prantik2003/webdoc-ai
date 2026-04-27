import React, { useState, useRef, useEffect } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import { Send, UploadCloud, Database, Bot, User, CheckCircle2 } from "lucide-react";

function ChatBox() {
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [url, setUrl] = useState("");
  
  const [savedSessions, setSavedSessions] = useState(() => {
    const saved = localStorage.getItem("webdoc_sessions");
    return saved ? JSON.parse(saved) : [];
  });
  const [activeSessionId, setActiveSessionId] = useState(null);
  
  const messagesEndRef = useRef(null);

  useEffect(() => {
    localStorage.setItem("webdoc_sessions", JSON.stringify(savedSessions));
  }, [savedSessions]);

  const activeSession = savedSessions.find(s => s.id === activeSessionId);
  const messages = activeSession ? activeSession.messages : [
    { role: "ai", content: "Hello! Upload a document or select a past session from the sidebar." }
  ];
  const sessionId = activeSessionId;

  const setMessages = (updater) => {
    if (!activeSessionId) return;
    setSavedSessions(prev => prev.map(session => {
      if (session.id === activeSessionId) {
        const newMessages = typeof updater === 'function' ? updater(session.messages) : updater;
        return { ...session, messages: newMessages };
      }
      return session;
    }));
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const uploadFile = async () => {
    if (!file) return;
    setUploadStatus("uploading");
    
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await axios.post("http://localhost:5000/api/upload", formData);
      const newSessionId = res.data.session_id;
      const newSession = {
        id: newSessionId,
        name: file.name,
        timestamp: Date.now(),
        messages: [{ role: "ai", content: `I have successfully indexed "${file.name}". What would you like to know about it?` }]
      };
      setSavedSessions(prev => [newSession, ...prev]);
      setActiveSessionId(newSessionId);
      
      setUploadStatus("success");
      setFile(null);
    } catch (error) {
      console.error(error);
      setUploadStatus("error");
    }
  };

  const uploadUrl = async () => {
    if (!url.trim()) return;
    setUploadStatus("uploading_url");
    
    try {
      const res = await axios.post("http://localhost:5000/api/upload-url", { url });
      const newSessionId = res.data.session_id;
      const newSession = {
        id: newSessionId,
        name: url,
        timestamp: Date.now(),
        messages: [{ role: "ai", content: `I have successfully indexed the webpage. What would you like to know about it?` }]
      };
      setSavedSessions(prev => [newSession, ...prev]);
      setActiveSessionId(newSessionId);

      setUploadStatus("success");
      setUrl("");
    } catch (error) {
      console.error(error);
      setUploadStatus("error");
    }
  };

  const sendQuery = async () => {
    if (!question.trim()) return;
    if (!sessionId) {
      alert("Please upload a document or select a session first.");
      return;
    }

    const userMsg = question;
    
    const chatHistory = messages
      .filter(msg => msg.content !== "Hello! Upload a document or select a past session from the sidebar.")
      .map(msg => ({ role: msg.role, content: msg.content }));

    setMessages(prev => [...prev, { role: "user", content: userMsg }]);
    setQuestion("");
    setIsLoading(true);

    try {
      const res = await axios.post("http://localhost:5000/api/ask", {
        question: userMsg,
        session_id: sessionId,
        chat_history: chatHistory
      });

      setMessages(prev => [
        ...prev,
        { role: "ai", content: res.data.answer, context: res.data.context }
      ]);
    } catch (error) {
      console.error(error);
      setMessages(prev => [
        ...prev,
        { role: "ai", content: "Error communicating with the RAG engine. Make sure the backend is running and you have API keys set." }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="sidebar">
        <div className="brand">
          <Database size={28} color="#60a5fa" />
          WebDoc AI
        </div>

        <div className="upload-section">
          <h3>Knowledge Base</h3>
          <label className="upload-box">
            <UploadCloud size={32} style={{ marginBottom: "12px" }} />
            <p>{file ? file.name : "Click to select a PDF, Word, PPT, or Text file"}</p>
            <input type="file" onChange={handleFileChange} accept=".pdf,.txt,.md,.csv,.docx,.doc,.pptx,.ppt,.xlsx,.xls" />
          </label>
          
          <button 
            className="upload-btn" 
            onClick={uploadFile} 
            disabled={!file || uploadStatus === "uploading"}
          >
            {uploadStatus === "uploading" ? "Indexing..." : uploadStatus === "success" ? "Indexed" : "Upload & Index"}
          </button>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '16px' }}>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>Or enter a Web URL:</p>
            <div style={{ display: 'flex', gap: '8px' }}>
              <input 
                type="text" 
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com"
                style={{ flex: 1, padding: '8px', borderRadius: '4px', border: '1px solid var(--border)', background: 'rgba(0,0,0,0.2)', color: 'white', outline: 'none' }}
              />
              <button 
                className="upload-btn" 
                onClick={uploadUrl}
                disabled={!url || uploadStatus === "uploading_url"}
                style={{ padding: '8px 12px' }}
              >
                {uploadStatus === "uploading_url" ? "..." : "Load"}
              </button>
            </div>
          </div>
        </div>

        <div className="history-section" style={{ marginTop: '32px', flex: 1, overflowY: 'auto' }}>
          <h3 style={{ marginBottom: '12px' }}>Previous Chats</h3>
          {savedSessions.length === 0 && <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>No saved chats yet.</p>}
          <div className="history-list" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {savedSessions.map(session => (
              <div 
                key={session.id} 
                className={`history-item ${activeSessionId === session.id ? 'active' : ''}`}
                onClick={() => setActiveSessionId(session.id)}
              >
                <div style={{ fontSize: '0.9rem', fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {session.name}
                </div>
                <div style={{ fontSize: '0.75rem', opacity: 0.7, marginTop: '4px' }}>
                  {new Date(session.timestamp).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="chat-area">
        <div className="messages">
          {messages.map((msg, i) => (
            <div key={i} className={`message-wrapper ${msg.role}`}>
              <div className="message-bubble">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px', fontWeight: 'bold' }}>
                  {msg.role === "ai" ? <Bot size={18} /> : <User size={18} />}
                  {msg.role === "ai" ? "WebDoc" : "You"}
                </div>
                <div className="markdown-content">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div className="message-wrapper ai">
              <div className="message-bubble" style={{ padding: "12px 24px" }}>
                <div className="typing-indicator">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-area">
          <div className="input-container">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendQuery()}
              placeholder="Ask a question about your documents..."
              disabled={isLoading}
            />
            <button className="send-btn" onClick={sendQuery} disabled={isLoading || !question.trim()}>
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatBox;
