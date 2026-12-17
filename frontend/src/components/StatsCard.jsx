
function StatsCard({ icon, title, value, description }) {
  return (
    <div className="stats-card">
      <div className="stats-card-top">
        <span className="stats-icon">{icon}</span>
        <span className="stats-value">{value}</span>
      </div>

      <h3>{title}</h3>

      <p>{description}</p>
    </div>
  );
}

export default StatsCard;
