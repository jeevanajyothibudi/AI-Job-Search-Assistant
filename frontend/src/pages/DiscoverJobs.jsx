import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";
import "./DiscoverJobs.css";
import { useState, useEffect } from "react";

const jobKey = (job) => JSON.stringify([job.source, String(job.external_id)]);

const experienceLabels = {
  entry_level: "Entry Level",
  one_year_required: "1 Year Required",
  experienced: "Experienced",
  unknown: "Not Specified",
};

export default function DiscoverJobs() {
  const navigate = useNavigate();

  const [title, setTitle] = useState("");
  const [location, setLocation] = useState("");
  const [remoteIndia, setRemoteIndia] = useState(false);
  const [experience, setExperience] = useState("all");
  const [limit, setLimit] = useState("10");
  const [freshness, setFreshness] = useState("all");
  const [mockMode, setMockMode] = useState(false);
  const [jobs, setJobs] = useState([]);
  const [totalFetched, setTotalFetched] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);
  const [hasResume, setHasResume] = useState(false);
  const [hasResumeSkills, setHasResumeSkills] = useState(false);
  const [applyingId, setApplyingId] = useState(null);
  const [appliedJobs, setAppliedJobs] = useState({});

  const theme =
    localStorage.getItem("career_theme") || "arise";
useEffect(() => {
  let cancelled = false;

  async function loadApplicationStatuses() {
    try {
      const savedJobs = await apiRequest("/jobs/");

      const statuses = {};

      savedJobs.forEach((job) => {
        if (
          job.source &&
          job.external_id &&
          job.status !== "Saved"
        ) {
          statuses[jobKey(job)] = job.status;
        }
      });

      if (!cancelled) {
        setAppliedJobs((previous) => ({
          ...statuses,
          ...previous,
        }));
      }
    } catch (err) {
      if (!cancelled) {
        setError(
          err.message || "Unable to load application statuses."
        );
      }
    }
  }

  loadApplicationStatuses();

  return () => {
    cancelled = true;
  };
}, []);
  async function handleSearch(event) {
    event.preventDefault();

    if (loading) return;

    setError("");

    if (title.trim().length < 2) {
      setError("Please enter a valid job title.");
      return;
    }

    setLoading(true);
    setJobs([]);
    setTotalFetched(0);
    setSearched(false);

    try {
      const params = new URLSearchParams({
        title: title.trim(),
        location: remoteIndia ? "Remote India" : location.trim(),
        experience_level: experience,
        freshness,
        limit,
      });

      const data = await apiRequest(
        `/discover/jobs?${params.toString()}`
      );

      setJobs(data.jobs || []);
      setMockMode(data.mock_mode === true);
      setTotalFetched(data.total_fetched || 0);
      setHasResume(data.has_resume === true);
      setHasResumeSkills(data.has_resume_skills === true);
      setSearched(true);
    } catch (err) {
      setError(err.message || "Unable to fetch jobs.");
    } finally {
      setLoading(false);
    }
  }
  async function handleMarkApplied(job) {
  if (mockMode || job.source === "Mock") {
    setError("Demo jobs cannot be marked as applied.");
    return;
  }
  if (applyingId !== null) return;

  if (!job.external_id) {
    setError("External job ID is unavailable.");
    return;
  }

  const confirmed = window.confirm(
    "Have you already submitted your application for this job?"
  );

  if (!confirmed) return;

  const externalId = String(job.external_id);

  setApplyingId(jobKey(job));
  setError("");

  try {
    const savedJob = await apiRequest("/jobs/", {
      method: "POST",
      body: JSON.stringify({
        company_name: (
          job.company_name || "Unknown Company"
        ).slice(0, 150),
        job_title: (
          job.job_title || "Unknown Job"
        ).slice(0, 150),
        location: job.location?.slice(0, 150) || null,
        job_description: job.job_description || null,
        job_url: job.job_url || null,
        source: job.source,
        external_id: externalId,
        status: "Applied",
      }),
    });

    setAppliedJobs((previous) => ({
      ...previous,
      [jobKey(job)]: savedJob.status,
    }));
  } catch (err) {
    setError(err.message || "Unable to save application.");
  } finally {
    setApplyingId(null);
  }
}

  function getMatchColor(score) {
    if (score >= 75) return "#4ade80";
    if (score >= 40) return "#fbbf24";
    return "#f87171";
  }

  return (
    <div className={`discover-page ${theme}`}>
      <div className="discover-header">
        <button
          className="back-button"
          onClick={() => navigate("/dashboard")}
        >
          ← Back to Dashboard
        </button>

        <p className="discover-label">
          CAREER DISCOVERY SYSTEM
        </p>

        <h1>Discover Jobs</h1>

        <p>
          Find opportunities and begin your next career quest.
        </p>
      </div>

      <form
        className="discover-search"
        onSubmit={handleSearch}
      >
        <input
          type="text"
          placeholder="Job title"
          aria-label="Job title"
          value={title}
          maxLength={100}
          required
          onChange={(e) => setTitle(e.target.value)}
        />

        <select
          aria-label="Work location"
          value={remoteIndia ? "remote" : "any"}
          onChange={(e) => setRemoteIndia(e.target.value === "remote")}
        >
          <option value="any">Any / city</option>
          <option value="remote">Remote — India / APAC</option>
        </select>

        <input
          type="text"
          placeholder={remoteIndia ? "India / APAC" : "City or country"}
          aria-label="Location"
          disabled={remoteIndia}
          value={remoteIndia ? "" : location}
          maxLength={100}
          onChange={(e) => setLocation(e.target.value)}
        />

        <select
          aria-label="Experience level"
          value={experience}
          onChange={(e) => setExperience(e.target.value)}
        >
          <option value="all">All Experience Levels</option>
          <option value="entry_level">Entry Level</option>
          <option value="one_year_required">
            1 Year Required
          </option>
          <option value="experienced">Experienced</option>
          <option value="unknown">Not Specified</option>
        </select>

        <select
          aria-label="Number of job posts"
          value={limit}
          onChange={(e) => setLimit(e.target.value)}
        >
          <option value="10">10 posts</option>
          <option value="20">20 posts</option>
          <option value="50">50 posts</option>
        </select>

        <select
          aria-label="Date Posted"
          value={freshness}
          onChange={(e) => setFreshness(e.target.value)}
        >
          <option value="all">Any time</option>
          <option value="1h">Last 1 hour</option>
          <option value="24h">Last 24 hours</option>
          <option value="7d">Last 7 days</option>
        </select>

        <button type="submit" disabled={loading}>
          {loading ? "Searching..." : "Search Jobs"}
        </button>
      </form>

      {error && (
        <div className="discover-error" role="alert">
          {error}
        </div>
      )}

      {loading && (
        <div className="discover-empty">
          Searching for career opportunities...
        </div>
      )}

      {!searched && !loading && !error && (
        <div className="discover-empty">
          Enter a job title and start your search.
        </div>
      )}

      {searched && (
        <div className="discover-results">
          <h2>{jobs.length} Opportunities Found</h2>

          <p>
            Showing {jobs.length} of {totalFetched} fetched jobs
          </p>

          <p>{mockMode ? "Demo mode — fictional jobs for testing only." : "Greenhouse, Lever, Ashby, Jobicy and Himalayas · Apply opens the original listing or employer form. Autofill supports Greenhouse only. Review and submit yourself."}</p>

          {freshness !== "all" && !mockMode && (
            <p>Choose Any time to include Lever and Himalayas jobs. Jobicy has a publication delay.</p>
          )}

          {!mockMode && jobs.some((job) => job.source === "Jobicy" || job.source === "Himalayas") && (
            <p>Remote listings are sourced from <a href="https://jobicy.com" target="_blank" rel="noreferrer">Jobicy</a> and <a href="https://himalayas.app" target="_blank" rel="noreferrer">Himalayas</a>. Confirm country and timezone eligibility before applying.</p>
          )}

          <p>
            Skill scores are based on detected keywords,
            not hiring probability.
          </p>

          {!hasResume && (
            <div className="skill-match-panel">
              <p>
                Upload your resume to unlock skill matching.
              </p>

              <button
                className="open-job-button"
                onClick={() => navigate("/resume")}
              >
                Upload Resume
              </button>
            </div>
          )}

          {hasResume && !hasResumeSkills && (
            <div className="skill-match-panel">
              <p>
                No recognized skills were found in your resume.
                Check your resume and upload it again.
              </p>
            </div>
          )}
        </div>
      )}

      <div className="discover-grid">
        {jobs.map((job, index) => (
          <article
            className="discover-card"
            key={job.external_id ? jobKey(job) : index}
          >
            <span
              className={`experience-badge ${
                job.experience_level || "unknown"
              }`}
            >
              {experienceLabels[job.experience_level] ||
                "Not Specified"}
            </span>

            <h2>{job.job_title}</h2>

            <h3>
              {job.company_name || "Company not specified"}
            </h3>

            <p>
              📍 {job.location || "Location not specified"}
            </p>

            {job.posted_at
              ? <small>{job.source === "Ashby" ? "Last published" : "Posted"} {new Date(job.posted_at).toLocaleString()}</small>
              : job.updated_at
                ? <small>Last updated {new Date(job.updated_at).toLocaleString()} (publication date unavailable)</small>
                : <small>Publication date unavailable</small>}
            <p className="job-description">
              {job.job_description ||
                "Description not available."}
            </p>

            {/* Skill Matching Panel */}

            <div className="skill-match-panel">
              <p className="match-label">
                {theme === "arise"
                  ? "⚔ Combat Compatibility"
                  : "⚓ Crew Compatibility"}
              </p>

              {typeof job.match_score === "number" ? (
                <>
                  <div className="match-heading">
                    <span>Skill Match</span>

                    <strong
                      style={{
                        color: getMatchColor(job.match_score),
                      }}
                    >
                      {job.match_score}%
                    </strong>
                  </div>

                  <div
                    className="match-track"
                    role="progressbar"
                    aria-label="Skill match"
                    aria-valuenow={job.match_score}
                    aria-valuemin={0}
                    aria-valuemax={100}
                  >
                    <div
                      className="match-fill"
                      style={{
                        width: `${job.match_score}%`,
                        background: getMatchColor(
                          job.match_score
                        ),
                      }}
                    />
                  </div>

                  <h4 className="matched-title">
                    ✓ Matched Skills
                  </h4>

                  <div className="skill-tags">
                    {job.matched_skills?.length ? (
                      job.matched_skills.map((skill) => (
                        <span
                          key={skill}
                          className="matched-tag"
                        >
                          {skill}
                        </span>
                      ))
                    ) : (
                      <small>No matched skills detected</small>
                    )}
                  </div>

                  <h4 className="missing-title">
                    ✗ Missing Skills
                  </h4>

                  <div className="skill-tags">
                    {job.missing_skills?.length ? (
                      job.missing_skills.map((skill) => (
                        <span
                          key={skill}
                          className="missing-tag"
                        >
                          {skill}
                        </span>
                      ))
                    ) : (
                      <small>No missing skills detected</small>
                    )}
                  </div>
                </>
              ) : (
                <p>
                  {!hasResume
                    ? "Upload a resume to unlock matching."
                    : !hasResumeSkills
                    ? "No recognized resume skills available."
                    : "No recognized skills in this job description."}
                </p>
              )}
            </div>

            <small>
              Source: {job.source_url && /^https:\/\//i.test(job.source_url)
                ? <a href={job.source_url} target="_blank" rel="noopener noreferrer">{job.source === "Jobicy" ? "Jobs powered by Jobicy" : job.source}</a>
                : job.source || "Unknown"}
            </small>

            <div className="discover-actions">
  {!mockMode && job.source !== "Mock" && job.job_url &&
    /^https?:\/\//i.test(job.job_url) && (
      <a
        href={job.job_url}
        data-careerquest-apply={job.source === "Greenhouse" ? "true" : undefined}
        target="_blank"
        rel="noopener noreferrer"
        className="open-job-button"
      >
        Apply ↗
      </a>
    )}

  <button
    type="button"
    className="mark-applied-button"
    disabled={
      mockMode || job.source === "Mock" ||
      applyingId !== null ||
      !job.external_id ||
      Boolean(appliedJobs[jobKey(job)])
    }
    onClick={() => handleMarkApplied(job)}
  >
    {appliedJobs[jobKey(job)]
      ? `✓ ${appliedJobs[jobKey(job)]}`
      : applyingId === jobKey(job)
      ? "Saving..."
      : "✓ Mark as Applied"}
  </button>
</div>
          </article>
        ))}
      </div>

      {searched && jobs.length === 0 && (
        <div className="discover-empty">
          No matching jobs in these results.
          Try different search filters.
        </div>
      )}
    </div>
  );
}
