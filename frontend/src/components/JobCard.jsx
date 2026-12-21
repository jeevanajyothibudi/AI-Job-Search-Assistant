import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";

export default function JobCard({ job, onDelete }) {
  const navigate = useNavigate();
  const [deleting, setDeleting] = useState(false);

  async function handleDelete() {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${job.job_title}?`
    );

    if (!confirmed) return;

    setDeleting(true);

    try {
      await apiRequest(`/jobs/${job.id}`, {
        method: "DELETE",
      });

      onDelete(job.id);
    } catch (err) {
      alert(err.message);
    } finally {
      setDeleting(false);
    }
  }

  return (
    <div className="job-card">
      <h3>{job.job_title}</h3>

      <p>
        <strong>Company:</strong> {job.company_name}
      </p>

      <p>
        <strong>Location:</strong> {job.location || "Not specified"}
      </p>

      <p>
        <strong>Status:</strong> {job.status || "Not specified"}
      </p>

      <div className="job-actions">
        <button
          className="add-job-btn"
          onClick={() => navigate(`/jobs/${job.id}`)}
        >
          View Details
        </button>

        <button
          className="add-job-btn"
          onClick={() => navigate(`/jobs/${job.id}/edit`)}
        >
          Edit
        </button>

        <button
          className="delete-job-btn"
          onClick={handleDelete}
          disabled={deleting}
        >
          {deleting ? "Deleting..." : "Delete"}
        </button>
      </div>
    </div>
  );
}