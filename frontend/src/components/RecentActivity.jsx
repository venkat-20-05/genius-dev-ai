
function RecentActivity() {
  return (
    <section className="activity-section">
      <h2>Recent Activity</h2>
      <p className="activity-subtitle">
        Your latest developer activities
      </p>

      <div className="activity-list">

        <div className="activity-item">
          <span className="activity-icon">💻</span>
          <div>
            <h4>Code Explanation</h4>
            <p>Analyzed a Python program</p>
          </div>
          <span className="activity-time">Today</span>
        </div>

        <div className="activity-item">
          <span className="activity-icon">🔍</span>
          <div>
            <h4>Code Review</h4>
            <p>Reviewed Java code</p>
          </div>
          <span className="activity-time">Yesterday</span>
        </div>

        <div className="activity-item">
          <span className="activity-icon">📄</span>
          <div>
            <h4>Resume Analysis</h4>
            <p>Resume analysis completed</p>
          </div>
          <span className="activity-time">2 days ago</span>
        </div>

      </div>
    </section>
  );
}

export default RecentActivity;
