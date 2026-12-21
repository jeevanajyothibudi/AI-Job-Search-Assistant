import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { apiRequest } from "../api";

export default function JobForm() {
  const navigate = useNavigate();
  const { id } = useParams();
  const isEditing = Boolean(id);

  const [form, setForm] = useState({
    company_name: "",
    job_title: "",
    location: "",
    description: "",
    status: "Applied",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(isEditing);

  useEffect(() => {
    if (!id) return;

    async function fetchJob() {
      try {
        const data = await apiRequest(`/jobs/${id}`);

        setForm({
          company_name: data.company_name || "",
          job_title: data.job_title || "",
          location: data.location || "",
          description: data.description || "",
          status: data.status || "Applied",
        });
      } catch (err) {
        setError(err.message);
      } finally {
        setFetching(false);
      }
    }

    fetchJob();
  }, [id]);

  function handleChange(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await apiRequest(
        isEditing ? `/jobs/${id}` : "/jobs/",
        {
          method: isEditing ? "PATCH" : "POST",
          body: JSON.stringify(form),
        }
      );

      navigate("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  if (fetching) return <p>Loading job...</p>;

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>{isEditing ? "Edit Job" : "Add New Job"}</h1>

        <p>
          {isEditing
            ? "Update your job information."
            : "Save a new job opportunity."}
        </p>

        {error && <p className="error">{error}</p>}

        <form onSubmit={handleSubmit}>
          <label>Company Name</label>
          <input
            name="company_name"
            value={form.company_name}
            onChange={handleChange}
            required
          />

          <label>Job Title</label>
          <input
            name="job_title"
            value={form.job_title}
            onChange={handleChange}
            required
          />

          <label>Location</label>
          <input
            name="location"
            value={form.location}
            onChange={handleChange}
          />

          <label>Job Description</label>
          <textarea
            name="description"
            value={form.description}
            onChange={handleChange}
            rows={5}
          />

          <label>Application Status</label>
          <input
            name="status"
            value={form.status}
            onChange={handleChange}
          />

          <button type="submit" disabled={loading}>
            {loading
              ? "Saving..."
              : isEditing
                ? "Update Job"
                : "Save Job"}
          </button>

          <button
            type="button"
            onClick={() => navigate("/dashboard")}
          >
            Cancel
          </button>
        </form>
      </div>
    </div>
  );
}