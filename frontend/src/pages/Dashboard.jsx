import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";
import JobCard from "../components/JobCard";

export default function Dashboard() {
  const navigate = useNavigate();

  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchJobs() {
      try {
        const data = await apiRequest("/jobs/");
        setJobs(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchJobs();
  }, []);

  function handleDeleteJob(jobId) {
  setJobs((previousJobs) =>
    previousJobs.filter((job) => job.id !== jobId)
  );
}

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
            <p>Total saved jobs: {jobs.length}</p>
          </div>

          <div
  className="dashboard-card"
  onClick={() => navigate("/resume")}
  style={{ cursor: "pointer" }}
>
  <h3>Resume</h3>
  <p>Upload and analyse your resume.</p>
</div>

          <div className="dashboard-card">
            <h3>AI Job Matching</h3>
            <p>Find jobs matching your skills.</p>
          </div>
        </div>

        <section className="jobs-section">
          <div className="jobs-header">
            <h2>My Saved Jobs</h2>

            <button
              className="add-job-btn"
              onClick={() => navigate("/jobs/add")}
            >
              + Add Job
            </button>
          </div>

          {loading && <p>Loading jobs...</p>}

          {error && <p className="error">{error}</p>}

          {!loading && !error && jobs.length === 0 && (
            <p>No jobs added yet.</p>
          )}

          <div className="jobs-grid">
            {jobs.map((job) => (
  <JobCard
    key={job.id}
    job={job}
    onDelete={handleDeleteJob}
  />
))}
          </div>
        </section>
      </main>
    </div>
  );
}