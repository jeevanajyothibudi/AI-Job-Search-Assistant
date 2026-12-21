import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { apiRequest } from "../api";
import SystemNotification from "../components/SystemNotification";
import "./JobForm.css";

export default function JobForm() {
  const navigate = useNavigate();
  const { id } = useParams();
  const isEditing = Boolean(id);

  const theme =
    localStorage.getItem("career_theme") === "grandline"
      ? "grandline"
      : "arise";

  const isArise = theme === "arise";

  const [form, setForm] = useState({
    company_name: "",
    job_title: "",
    location: "",
    job_description: "",
    status: "Applied",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(isEditing);
  const [fetchFailed, setFetchFailed] = useState(false);

  const [showNotification, setShowNotification] =
    useState(false);

  useEffect(() => {
    if (!id) return;

    async function fetchJob() {
      try {
        const data = await apiRequest(`/jobs/${id}`);

        setForm({
          company_name: data.company_name || "",
          job_title: data.job_title || "",
          location: data.location || "",
          job_description: data.job_description || "",
          status: data.status || "Applied",
        });
      } catch (err) {
        setError(err.message);
        setFetchFailed(true);
      } finally {
        setFetching(false);
      }
    }

    fetchJob();
  }, [id]);

  function handleChange(e) {
    const { name, value } = e.target;

    setForm((previousForm) => ({
      ...previousForm,
      [name]: value,
    }));
  }

  async function handleSubmit(e) {
    e.preventDefault();

    if (loading || showNotification || fetchFailed) return;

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

      setShowNotification(true);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleNotificationClose() {
    setShowNotification(false);
    navigate("/dashboard", { replace: true });
  }

  if (fetching) {
    return (
      <div className={`anime-job-page ${theme}`}>
        <p className="anime-job-loading">
          {isArise
            ? "SYSTEM LOADING QUEST..."
            : "RETRIEVING MISSION DETAILS..."}
        </p>
      </div>
    );
  }

  return (
    <div className={`anime-job-page ${theme}`}>

      <div className="anime-job-card">

        {/* Anime Header */}

        <header className="anime-job-header">

          <span className="anime-job-label">
            {isArise
              ? "[ HUNTER SYSTEM ]"
              : "— CAPTAIN'S LOG —"}
          </span>

          <h1>
            {isEditing
              ? isArise
                ? "⚔ Quest Update"
                : "⚓ Mission Update"
              : isArise
                ? "⚔ Quest Registration"
                : "⚓ Mission Registration"}
          </h1>

          <p>
            {isEditing
              ? isArise
                ? "Update your existing quest information."
                : "Update your adventure log, Captain."
              : isArise
                ? "Hunter, register your next career quest."
                : "Captain, your next adventure awaits!"}
          </p>

        </header>

        <div className="anime-job-divider" />

        {/* Error Message */}

        {error && (
          <p className="anime-job-error" role="alert">
            {error}
          </p>
        )}

        {/* Registration Form */}

        <form
          className="anime-job-form"
          onSubmit={handleSubmit}
        >

          <label htmlFor="company_name">
            Company Name
          </label>

          <input
            id="company_name"
            name="company_name"
            value={form.company_name}
            onChange={handleChange}
            placeholder="Enter company name"
            disabled={loading || showNotification || fetchFailed}
            required
          />

          <label htmlFor="job_title">
            {isArise ? "Quest Title" : "Mission Title"}
          </label>

          <input
            id="job_title"
            name="job_title"
            value={form.job_title}
            onChange={handleChange}
            placeholder="Enter job title"
            disabled={loading || showNotification || fetchFailed}
            required
          />

          <label htmlFor="location">
            {isArise ? "Location" : "Destination"}
          </label>

          <input
            id="location"
            name="location"
            value={form.location}
            onChange={handleChange}
            placeholder="Enter job location"
            disabled={loading || showNotification || fetchFailed}
          />

          <label htmlFor="job_description">
            {isArise ? "Quest Details" : "Mission Details"}
          </label>

          <textarea
            id="job_description"
            name="job_description"
            value={form.job_description}
            onChange={handleChange}
            rows={5}
            placeholder="Paste the job description here..."
            disabled={loading || showNotification || fetchFailed}
          />

          <label htmlFor="status">
            {isArise ? "Quest Status" : "Mission Status"}
          </label>

          <select
            id="status"
            name="status"
            value={form.status}
            onChange={handleChange}
            disabled={loading || showNotification || fetchFailed}
          >
            <option value="Saved">Saved</option>
            <option value="Applied">Applied</option>
            <option value="Interview">Interview</option>
            <option value="Offered">Offered</option>
            <option value="Rejected">Rejected</option>
          </select>

          {/* Submit Button */}

          <button
            type="submit"
            className="anime-job-submit"
            disabled={
              loading || fetchFailed || showNotification
            }
          >
            {loading
              ? isArise
                ? "REGISTERING QUEST..."
                : "RECORDING MISSION..."
              : isEditing
                ? isArise
                  ? "UPDATE QUEST"
                  : "UPDATE MISSION"
                : isArise
                  ? "⚔ ACCEPT QUEST"
                  : "⚓ SET SAIL"}
          </button>

          {/* Cancel Button */}

          <button
            type="button"
            className="anime-job-cancel"
            disabled={loading || showNotification}
            onClick={() => navigate("/dashboard")}
          >
            {isArise
              ? "← RETURN TO HEADQUARTERS"
              : "← RETURN TO SHIP"}
          </button>

        </form>

      </div>

      {/* Anime Success Notification */}

      {showNotification && (
        <SystemNotification
          isArise={isArise}
          title={
            isEditing
              ? isArise
                ? "QUEST UPDATED"
                : "MISSION UPDATED"
              : isArise
                ? "QUEST ACCEPTED"
                : "MISSION ACCEPTED"
          }
          message={
            isEditing
              ? `${form.job_title} at ${form.company_name} has been successfully updated.`
              : isArise
                ? `Hunter, your new quest at ${form.company_name} for ${form.job_title} has been registered.`
                : `Captain, a new adventure awaits! Your ${form.job_title} mission at ${form.company_name} has been registered.`
          }
          onClose={handleNotificationClose}
        />
      )}

    </div>
  );
}