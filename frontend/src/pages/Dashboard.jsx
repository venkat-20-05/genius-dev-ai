import RecentActivity from "../components/RecentActivity";
import StatsCard from "../components/StatsCard";
import FeatureCard from "../components/FeatureCard";

function Dashboard() {
  return (
    <div className="dashboard">

      <h1>Welcome to Genius Dev AI</h1>

      <p>Your intelligent development companion.</p>

<div className="stats-grid">

  <StatsCard
    icon="📁"
    title="Total Projects"
    value="12"
    description="Projects created"
  />

  <StatsCard
    icon="⚡"
    title="Code Analyses"
    value="48"
    description="Code reviews completed"
  />

  <StatsCard
    icon="🐙"
    title="GitHub Repositories"
    value="08"
    description="Repositories analyzed"
  />

  <StatsCard
    icon="🎯"
    title="Interview Sessions"
    value="15"
    description="Practice sessions"
  />

</div>


      <div className="feature-grid">

        <FeatureCard
          icon="💻"
          title="Code Explainer"
          description="Understand complex code easily."
        />

        <FeatureCard
          icon="🔍"
          title="Code Reviewer"
          description="Find bugs and improve code quality."
        />

        <FeatureCard
          icon="📄"
          title="Resume Analyzer"
          description="Improve your resume for placements."
        />

        <FeatureCard
          icon="🎯"
          title="Interview Preparation"
          description="Practice technical interview questions."
        />

      </div>
<RecentActivity />
    </div>
  );
}

export default Dashboard;
