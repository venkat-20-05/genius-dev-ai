
function Navbar() {
  return (
    <header className="navbar">
      <div className="navbar-left">
        <h2>Developer Workspace</h2>
        <p>Build smarter. Code better.</p>
      </div>

      <div className="navbar-right">
        <input
          type="text"
          placeholder="Search anything..."
          className="navbar-search"
        />

        <button className="notification-button">
          🔔
        </button>

        <div className="user-profile">
          <div className="user-avatar">V</div>
          <span>Developer</span>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
