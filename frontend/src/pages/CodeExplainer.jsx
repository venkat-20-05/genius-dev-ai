
import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function CodeExplainer() {
  const [language, setLanguage] = useState("Python");
  const [code, setCode] = useState("");
  const [explanation, setExplanation] = useState("");
  const [backendStatus, setBackendStatus] = useState(
    "Checking backend connection..."
  );
  const [isLoading, setIsLoading] = useState(false);

  // Check backend connection when the page loads
  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch(`${API_BASE_URL}/health`);

        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();
        setBackendStatus(data.status || "Connected");
      } catch (error) {
        setBackendStatus("Backend disconnected");
        console.error("Backend connection error:", error);
      }
    }

    checkBackend();
  }, []);

  // Send code to backend for explanation
  async function handleExplain() {
    if (!code.trim()) {
      setExplanation("Please enter some code first.");
      return;
    }

    setIsLoading(true);
    setExplanation("");

    try {
      const response = await fetch(`${API_BASE_URL}/explain`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          language,
          code,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Backend request failed."
        );
      }

      setExplanation(
        data.explanation || "No explanation was returned."
      );

      console.log("Explanation mode:", data.mode);
    } catch (error) {
      console.error("Explanation error:", error);

      setExplanation(
        `Unable to generate explanation: ${error.message}`
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="dashboard">
      <h1>💻 AI Code Explainer</h1>

      <p>Understand your programming code with AI.</p>

      <div className="activity-section">
        <h2>Code Explanation Workspace</h2>

        <p>
          Backend Status: <strong>{backendStatus}</strong>
        </p>

        <label htmlFor="language">
          Programming Language
        </label>

        <select
          id="language"
          value={language}
          onChange={(event) => setLanguage(event.target.value)}
        >
          <option value="Python">Python</option>
          <option value="Java">Java</option>
          <option value="C">C</option>
          <option value="C++">C++</option>
          <option value="JavaScript">JavaScript</option>
        </select>

        <p>Selected language: {language}</p>

        <label htmlFor="code">Your Source Code</label>

        <textarea
          id="code"
          className="code-editor"
          value={code}
          onChange={(event) => setCode(event.target.value)}
          placeholder="Paste your programming code here..."
          rows={12}
        />

        <p>Characters entered: {code.length}</p>

        <button
          className="explain-button"
          onClick={handleExplain}
          disabled={isLoading}
        >
          {isLoading ? "Analyzing Code..." : "✨ Explain Code"}
        </button>

        {explanation && (
          <div className="explanation-box">
            <h3>Code Explanation</h3>

            <div className="explanation-text">
              <ReactMarkdown>{explanation}</ReactMarkdown>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default CodeExplainer;
