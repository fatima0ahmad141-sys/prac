import { useState } from "react";
import { api } from "./api";

// React only talks to our API -- never to Groq. The key stays on the server.
function AiSummary({ disabled }) {
  const [summary, setSummary] = useState(null);
  const [thinking, setThinking] = useState(false);
  const [error, setError] = useState("");

  async function summarize() {
    setThinking(true);
    setError("");
    try {
      setSummary(await api("/ai/summary", "POST"));
    } catch (err) {
      setError(err.message);
    } finally {
      setThinking(false); // on success and on error
    }
  }

  return (
    <section className="ai-summary">
      <button
        type="button"
        className="btn"
        onClick={summarize}
        disabled={thinking || disabled}
      >
        {thinking ? "Thinking..." : "Summarize my board"}
      </button>
      {error && <p className="error">{error}</p>}
      {summary && (
        // Shown as text, never as HTML
        <div className="ai-answer">
          <p>{summary.summary}</p>
          <p>
            <strong>Do next:</strong> {summary.next_task}
          </p>
          {summary.tips.length > 0 && (
            <ul>
              {summary.tips.map((tip) => (
                <li key={tip}>{tip}</li>
              ))}
            </ul>
          )}
          <p className="ai-note">Written by AI -- check it before you trust it.</p>
        </div>
      )}
    </section>
  );
}

export default AiSummary;
