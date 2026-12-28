
import { useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function CodeReviewer() {
  const [language, setLanguage] = useState("Python");
  const [code, setCode] = useState("");
  const [review, setReview] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleReview() {
    if (!code.trim()) {
      setError("Please enter some code before starting the review.");
      setReview(null);
      return;
    }

    setIsLoading(true);
    setError("");
    setReview(null);

    try {
      const response = await fetch(`${API_BASE_URL}/review`, {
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
            : "Code review failed."
        );
      }

      if (
        !data.review ||
        !Array.isArray(data.review.findings) ||
        !data.review.summary
      ) {
        throw new Error("Invalid review response received.");
      }

      setReview(data.review);
    } catch (err) {
      setError(`Unable to review code: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  }

  function clearResults() {
    setReview(null);
    setError("");
    setCode("");
  }

  function handleLanguageChange(event) {
    setLanguage(event.target.value);
    setReview(null);
    setError("");
  }

  const summary = review?.summary || {
    high: 0,
    medium: 0,
    low: 0,
  };

  const qualityScore = review
    ? Math.max(
        0,
        100 -
          summary.high * 20 -
          summary.medium * 10 -
          summary.low * 5
      )
    : 0;

  // Fallback suggestions for older backend responses
  function getSuggestedFix(finding) {
    if (finding.suggestion) {
      return finding.suggestion;
    }

    const suggestions = {
      Security:
        "Move sensitive credentials into environment variables or a secure secret manager. Review unsafe operations carefully.",

      Debugging:
        "Remove unnecessary debugging statements or replace them with an appropriate logging mechanism.",

      "Error Handling":
        "Catch a specific exception type and handle the error explicitly.",

      Readability:
        "Break long statements into smaller, clearly structured lines.",

      Maintainability:
        "Review unfinished comments and make imported dependencies explicit.",

      "Code Quality":
        "Review the comparison or declaration and follow the appropriate language conventions.",

      Performance:
        "Review this operation and consider a more efficient implementation.",
    };

    return (
      suggestions[finding.category] ||
      "Review this code section and consider a clearer, safer implementation."
    );
  }

  return (
    <div className="dashboard review-page">
      <h1>🔍 AI Code Reviewer</h1>

      <p>
        Analyze your source code and identify potential
        security, quality and maintainability issues.
      </p>

      <div className="activity-section">
        <h2>Code Review Workspace</h2>

        <label htmlFor="review-language">
          Programming Language
        </label>

        <select
          id="review-language"
          value={language}
          onChange={handleLanguageChange}
          disabled={isLoading}
        >
          <option value="Python">Python</option>
          <option value="Java">Java</option>
          <option value="C">C</option>
          <option value="C++">C++</option>
          <option value="JavaScript">JavaScript</option>
        </select>

        <label htmlFor="review-code">
          Your Source Code
        </label>

        <textarea
          id="review-code"
          className="code-editor"
          value={code}
          onChange={(event) => setCode(event.target.value)}
          placeholder="Paste your programming code here..."
          rows={14}
          disabled={isLoading}
        />

        <p>Characters entered: {code.length}</p>

        <button
          className="explain-button"
          onClick={handleReview}
          disabled={isLoading}
        >
          {isLoading ? "Reviewing Code..." : "🔍 Review Code"}
        </button>
      </div>

      {error && (
        <div className="explanation-box">
          <p>{error}</p>
        </div>
      )}

      {review && (
        <>
          <div className="review-stats-grid">
            <div className="review-stat-card total">
              <h3>Total Issues</h3>
              <strong>{review.total_issues}</strong>
            </div>

            <div className="review-stat-card high">
              <h3>🔴 High Severity</h3>
              <strong>{summary.high}</strong>
            </div>

            <div className="review-stat-card medium">
              <h3>🟠 Medium Severity</h3>
              <strong>{summary.medium}</strong>
            </div>

            <div className="review-stat-card low">
              <h3>🟢 Low Severity</h3>
              <strong>{summary.low}</strong>
            </div>
          </div>

          <div className="quality-score-card">
            <div className="quality-score-header">
              <h3>Code Quality Score</h3>
              <strong>{qualityScore}/100</strong>
            </div>

            <div
              className="quality-score-track"
              role="progressbar"
              aria-label="Code quality score"
              aria-valuenow={qualityScore}
              aria-valuemin="0"
              aria-valuemax="100"
            >
              <div
                className="quality-score-fill"
                style={{ width: `${qualityScore}%` }}
              />
            </div>

            <p>
              This is an indicative score based on detected
              issues, not a complete measure of code quality.
            </p>
          </div>

          <div className="review-findings-section">
            <div className="review-finding-top">
              <h2>Detailed Findings</h2>

              <button
                className="clear-review-button"
                onClick={clearResults}
                disabled={isLoading}
              >
                Clear Results
              </button>
            </div>

            {review.findings.length === 0 ? (
              <p>
                No issues detected by the current review rules.
              </p>
            ) : (
              review.findings.map((finding, index) => (
                <div
                  className={`review-finding-card ${finding.severity}`}
                  key={`${finding.line}-${finding.category}-${index}`}
                >
                  <div className="review-finding-top">
                    <span
                      className={`review-severity ${finding.severity}`}
                    >
                      {finding.severity}
                    </span>

                    <span className="review-line-number">
                      Line {finding.line}
                    </span>
                  </div>

                  <h4>{finding.category}</h4>

                  <p>{finding.message}</p>

                  <p>
                    <strong>Suggested improvement:</strong>{" "}
                    {getSuggestedFix(finding)}
                  </p>
                </div>
              ))
            )}

            <p>
              <strong>Review mode:</strong> Static,
              rule-based analysis. These checks do not
              guarantee that code is free from bugs or
              security vulnerabilities.
            </p>
          </div>
        </>
      )}
    </div>
  );
}

export default CodeReviewer;
