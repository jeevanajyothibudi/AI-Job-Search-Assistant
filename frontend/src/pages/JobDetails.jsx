import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { apiRequest } from "../api";

export default function JobDetails() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [match, setMatch] = useState(null);
  const [matching, setMatching] = useState(false);
  const [matchError, setMatchError] = useState("");

  useEffect(() => {
    async function fetchJob() {
      setLoading(true);
      setError("");
      setMatch(null);
      setMatchError("");

      try {
        const data = await apiRequest(`/jobs/${id}`);
        setJob(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchJob();
  }, [id]);

  async function handleMatch() {
    setMatching(true);
    setMatchError("");
    setMatch(null);

    try {
      const data = await apiRequest(`/jobs/${id}/match`);
      setMatch(data);
    } catch (err) {
      setMatchError(err.message);
    } finally {
      setMatching(false);
    }
  }

  if (loading) return <p>Loading job details...</p>;
  if (error) return <p>{error}</p>;
  if (!job) return <p>Job not found.</p>;

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>{job.job_title}</h1>

        <p>
          <strong>Company:</strong> {job.company_name}
        </p>

        <p>
          <strong>Location:</strong> {job.location}
        </p>

        <p>
          <strong>Status:</strong> {job.status}
        </p>

        <h3>Job Description</h3>

        <p style={{ whiteSpace: "pre-wrap" }}>
          {job.job_description || "No description available."}
        </p>

        <button
          onClick={handleMatch}
          disabled={matching || !job.job_description?.trim()}
        >
          {matching ? "Analyzing..." : "Check Resume Match"}
        </button>

        {matchError && (
          <p className="error">{matchError}</p>
        )}

        {match && (
          <div className="match-result">
            <h3>Resume Match Score</h3>

            <h1>{match.match_score}%</h1>

            <h3>Matched Skills</h3>

            <div className="skills-container">
              {match.matched_skills?.map((skill, index) => (
                <span className="matched-skill" key={index}>
                  {skill}
                </span>
              ))}
            </div>

            {!match.matched_skills?.length && (
              <p>No matching skills found.</p>
            )}

            <h3>Missing Skills</h3>

            <div className="skills-container">
              {match.missing_skills?.map((skill, index) => (
                <span className="missing-skill" key={index}>
                  {skill}
                </span>
              ))}
            </div>

            {!match.missing_skills?.length && (
              <p>No missing skills detected.</p>
            )}
          </div>
        )}

        <button onClick={() => navigate(`/jobs/${id}/edit`)}>
          Edit Job
        </button>

        <button onClick={() => navigate("/dashboard")}>
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}