
import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";

function CodeExplainer() {

  const [language, setLanguage] = useState("Python");
  const [code, setCode] = useState("");
  const [explanation, setExplanation] = useState("");
  const [backendStatus, setBackendStatus] = useState(
  "Checking backend connection..."
);

useEffect(() => {
  async function checkBackend() {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/health"
      );

      if (!response.ok) {
        throw new Error("Backend request failed");
      }

      const data = await response.json();

      setBackendStatus(data.status);
    } catch (error) {
      setBackendStatus("Backend disconnected");
      console.error("Backend connection error:", error);
    }
  }

  checkBackend();
}, []);

 

async function handleExplain() {

  if (!code.trim()) {
    setExplanation("Please enter some code first.");
    return;
  }

  try {
    setExplanation("Generating explanation...");

    const response = await fetch(
      "http://127.0.0.1:8000/explain",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          language: language,
          code: code
        })
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Backend request failed");
    }

    setExplanation(
      data.explanation
    );

    console.log("Explanation mode:", data.mode);

  } catch (error) {
    console.error("Explanation error:", error);
    setExplanation(
      "Unable to generate explanation. Please try again."
    );
  }
}


  return (
    <div className="dashboard">

      <h1>💻 AI Code Explainer</h1>

      <p>Understand your programming code with AI.</p>

      <div className="activity-section">

        <h2>Code Explanation Workspace</h2>
        <p>
  Backend Status: {backendStatus}
</p>

        <label>Programming Language</label>

        <select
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

        <label>Your Source Code</label>

        <textarea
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
        >
          ✨ Explain Code
        </button>

        {explanation && (
          <div className="explanation-box">
            <h3>AI Explanation</h3>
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
