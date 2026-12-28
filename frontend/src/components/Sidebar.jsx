
import { NavLink } from "react-router-dom";

function Sidebar() {
  return (
    <aside className="sidebar">
      <h2 className="sidebar-logo">⚡ Genius Dev AI</h2>

      <nav className="sidebar-nav">

        <NavLink to="/" end>
          🏠 Dashboard
        </NavLink>

        <NavLink to="/code-explainer">
          💻 Code Explainer
        </NavLink>

        <NavLink to="/code-reviewer">
          🔍 Code Reviewer
        </NavLink>

        <a href="#">📂 GitHub Analyzer</a>

        <a href="#">📄 Resume Analyzer</a>

        <a href="#">🎯 Interview Prep</a>

      </nav>

      <div className="sidebar-bottom">
        <p>Version 1.0.0</p>
        <p>Built for developers ❤️</p>
      </div>
    </aside>
  );
}

export default Sidebar;
