import { useNavigate } from "react-router-dom";

export default function Dashboard() {
  const navigate = useNavigate();

  function handleLogout() {
    localStorage.removeItem("access_token");
    navigate("/login", { replace: true });
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h2>AI Job Search Assistant</h2>
        <button onClick={handleLogout}>Logout</button>
      </header>

      <main>
        <h1>Welcome to your Dashboard</h1>
        <p>Find, manage and apply for jobs smarter.</p>

        <div className="dashboard-grid">
          <div className="dashboard-card">
            <h3>Find Jobs</h3>
            <p>Discover relevant job opportunities.</p>
          </div>

          <div className="dashboard-card">
            <h3>My Applications</h3>
            <p>Track your job applications.</p>
          </div>

          <div className="dashboard-card">
            <h3>Resume</h3>
            <p>Upload and analyse your resume.</p>
          </div>

          <div className="dashboard-card">
            <h3>AI Job Matching</h3>
            <p>Find jobs matching your skills.</p>
          </div>
        </div>
      </main>
    </div>
  );
}