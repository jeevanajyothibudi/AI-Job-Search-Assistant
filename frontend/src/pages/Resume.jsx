import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";

export default function Resume() {
  const navigate = useNavigate();

  const [file, setFile] = useState(null);
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(true);
  const [error, setError] = useState("");

  // Fetch previously uploaded resume
  useEffect(() => {
    async function fetchResume() {
      try {
        const data = await apiRequest("/resume/me");
        setResume(data);
      } catch (err) {
        console.error("Could not fetch resume:", err.message);
      } finally {
        setFetching(false);
      }
    }

    fetchResume();
  }, []);

  // Upload new resume
  async function handleUpload(e) {
    e.preventDefault();
    setError("");

    if (!file) {
      setError("Please select a PDF resume.");
      return;
    }

    if (file.type !== "application/pdf") {
      setError("Only PDF files are allowed.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setError("File size must not exceed 5 MB.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);

    try {
      const data = await apiRequest("/resume/upload", {
        method: "POST",
        body: formData,
      });

      setResume(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>My Resume</h1>

        <p>Upload your resume to discover matching jobs.</p>

        {error && <p className="error">{error}</p>}

        <form onSubmit={handleUpload}>
          <label>Upload PDF Resume</label>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => setFile(e.target.files[0])}
          />

          <button type="submit" disabled={loading || fetching}>
            {loading ? "Uploading..." : "Upload Resume"}
          </button>
        </form>

        {fetching && <p>Loading saved resume...</p>}

        {resume && (
          <div className="resume-result">
            <h3>Your Saved Resume</h3>

            <p>
              <strong>File:</strong> {resume.filename}
            </p>

            <h3>Extracted Skills</h3>

            <p>Total skills: {resume.skills?.length || 0}</p>

            <div className="skills-container">
              {resume.skills?.map((skill, index) => (
                <span className="skill-tag" key={index}>
                  {skill}
                </span>
              ))}
            </div>

            {!resume.skills?.length && (
              <p>No skills detected.</p>
            )}
          </div>
        )}

        <button onClick={() => navigate("/dashboard")}>
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}