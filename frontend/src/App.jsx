
import { Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import CodeExplainer from "./pages/CodeExplainer";
import CodeReviewer from "./pages/CodeReviewer";

import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";

import "./App.css";

function App() {
  return (
    <div className="app-layout">
      <Sidebar />

      <main className="main-content">
        <Navbar />

        <Routes>
          <Route path="/" element={<Dashboard />} />

          <Route
            path="/code-explainer"
            element={<CodeExplainer />}
          />

          <Route
            path="/code-reviewer"
            element={<CodeReviewer />}
          />
        </Routes>
      </main>
    </div>
  );
}

export default App;
