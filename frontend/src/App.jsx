import ReactMarkdown from "react-markdown";
import { useState, useRef, useEffect } from "react";
import "./App.css";

const welcomeMessage = {
  role: "assistant",
  text: "Hi! I'm Himanshu's AI Assistant. Ask me anything about his education, technical skills, projects, or experience."
};

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([welcomeMessage]);
  const [loading, setLoading] = useState(false);

  const messagesEndRef = useRef(null);

  // AUTO SCROLL
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading]);

  // CLEAR CHAT
  const clearChat = () => {
    setMessages([welcomeMessage]);
    setQuestion("");
  };

  // SEND MESSAGE
  const sendMessage = async (e, suggestedQuestion = null) => {
    if (e) e.preventDefault();

    if (!(suggestedQuestion || question).trim() || loading) return;

    const userQuestion = (suggestedQuestion || question).trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userQuestion }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            question: userQuestion
          })
        }
      );

      if (!response.ok) {
        throw new Error("Backend request failed");
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer }
      ]);

    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Sorry, I couldn't connect to the server. Please check whether the backend is running."
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">

      {/* HEADER */}
      <header className="header">

        <div className="brand">
          <div className="brand-icon">H</div>

          <div>
            <h2>Himanshu AI</h2>
            <span>Personal AI Assistant</span>
          </div>
        </div>

        <div className="header-actions">
          <div className="status">
            <span className="status-dot"></span>
            AI Assistant
          </div>

          <button
            className="clear-button"
            onClick={clearChat}
            title="Clear conversation"
          >
            <span>↻</span> Clear Chat
          </button>
        </div>

      </header>

      {/* MAIN */}
      <main className="chat-container">

        <div className="welcome">
          <div className="avatar">H</div>

          <h1>Meet Himanshu's AI Assistant</h1>

          <p>
            Explore Himanshu's technical skills, education,
            projects and professional experience.
          </p>
        </div>

        {/* CHAT MESSAGES */}
        <div className="messages">

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role}`}
            >
              <div className="message-avatar">
                {message.role === "user" ? "You" : "AI"}
              </div>

              <div className="message-text">
                <ReactMarkdown>{message.text}</ReactMarkdown>
              </div>
            </div>
          ))}

          {/* TYPING INDICATOR */}
          {loading && (
            <div className="message assistant">
              <div className="message-avatar">AI</div>

              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
                <small>AI is thinking...</small>
              </div>
            </div>
          )}

          <div ref={messagesEndRef}></div>

        </div>

        {/* SUGGESTED QUESTIONS */}
        <div className="suggestions">

          <button
            onClick={() => sendMessage(null, "Tell me about Himanshu.")}
          >
            👤 About Himanshu
          </button>

          <button
            onClick={() => sendMessage(null, "Explain his technical skills.")}
          >
            💻 Technical Skills
          </button>

          <button
            onClick={() => sendMessage(null, "Explain his projects.")}
          >
            🚀 Projects
          </button>

          <button
            onClick={() => sendMessage(null, "Tell me about his experience.")}
          >
            📚 Experience
          </button>
          <button
            onClick={() => sendMessage(null, "Tell me about all of Himanshu's achievements and recognitions.")}
          >
           🏆 Achievements & Awards
          </button>
          <button
            onClick={() => sendMessage(null, "Tell me about Himanshu's educational background, degree, college and specialization.")}
          >
            🎓 Education
          </button>

        </div>

        {/* INPUT */}
        <form className="input-area" onSubmit={sendMessage}>

          <input
            type="text"
            placeholder="Ask anything about Himanshu..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />

          <button
            type="submit"
            disabled={loading || !question.trim()}
          >
            {loading ? "Thinking..." : "Send ➤"}
          </button>

        </form>

        <p className="footer-text">
          ✨ Powered by FastAPI and Groq AI
        </p>

      </main>
    </div>
  );
}

export default App;
