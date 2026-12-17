
import { Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import CodeExplainer from "./pages/CodeExplainer";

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
        </Routes>

      </main>

    </div>
  );
}

export default App;
