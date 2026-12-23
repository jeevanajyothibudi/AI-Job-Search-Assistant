import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api";
import JobCard from "../components/JobCard";
import CharacterStatus from "../components/CharacterStatus";
import "./Dashboard.css";

export default function Dashboard() {
  const navigate = useNavigate();

  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [theme, setTheme] = useState(() =>
    localStorage.getItem("career_theme") === "grandline"
      ? "grandline"
      : "arise"
  );

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");

  const isArise = theme === "arise";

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

  useEffect(() => {
    localStorage.setItem("career_theme", theme);
  }, [theme]);

  function handleDeleteJob(jobId) {
    setJobs((previousJobs) =>
      previousJobs.filter((job) => job.id !== jobId)
    );
  }

  function handleLogout() {
    localStorage.removeItem("access_token");
    navigate("/login", { replace: true });
  }

  function scrollToCharacter() {
    document
      .getElementById("character-status")
      ?.scrollIntoView({ behavior: "smooth" });
  }

  const totalJobs = jobs.length;

  const appliedJobs = jobs.filter(
    (job) => job.status === "Applied"
  ).length;

  const interviews = jobs.filter(
    (job) => job.status === "Interview"
  ).length;

  const offers = jobs.filter(
    (job) => job.status === "Offered"
  ).length;

  const filteredJobs = jobs.filter((job) => {
    const query = search.trim().toLowerCase();

    const matchesSearch = [
      job.job_title,
      job.company_name,
      job.location,
    ].some((value) =>
      (value || "").toLowerCase().includes(query)
    );

    const matchesStatus =
      statusFilter === "All" ||
      job.status === statusFilter;

    return matchesSearch && matchesStatus;
  });

  const stats = [
    {
      icon: isArise ? "⚔️" : "🗺️",
      title: isArise ? "Total Quests" : "Total Missions",
      subtitle: "All jobs",
      value: totalJobs,
    },
    {
      icon: isArise ? "📜" : "⛵",
      title: isArise ? "Active Quests" : "Voyages",
      subtitle: "Applied jobs",
      value: appliedJobs,
    },
    {
      icon: isArise ? "🐉" : "⚓",
      title: "Boss Battles",
      subtitle: "Interviews",
      value: interviews,
    },
    {
      icon: isArise ? "🏆" : "💰",
      title: isArise ? "Victories" : "Treasure",
      subtitle: "Job offers",
      value: offers,
    },
  ];

  return (
    <div className={`anime-dashboard ${theme}`}>

      {/* Navigation Sidebar */}

      <aside className="anime-sidebar">

        <div className="anime-brand">
          <span className="brand-icon">
            {isArise ? "⚔️" : "🏴‍☠️"}
          </span>

          <h2>{isArise ? "ARISE" : "GRAND LINE"}</h2>

          <p>AI Career System</p>
        </div>

        <div className="theme-switcher">
          <p>SELECT YOUR WORLD</p>

          <button
            className={isArise ? "theme-active" : ""}
            onClick={() => setTheme("arise")}
            aria-pressed={isArise}
          >
            ⚔️ Arise Mode
          </button>

          <button
            className={!isArise ? "theme-active" : ""}
            onClick={() => setTheme("grandline")}
            aria-pressed={!isArise}
          >
            🏴‍☠️ Grand Line
          </button>
        </div>

        <nav className="anime-nav">

          <button
            className="nav-active"
            onClick={() => navigate("/dashboard")}
          >
            ◈ Headquarters
          </button>

          <button
            onClick={() =>
              document
                .getElementById("mission-board")
                ?.scrollIntoView({ behavior: "smooth" })
            }
          >
            📜 {isArise ? "Quest Board" : "Mission Board"}
          </button>

          <button onClick={scrollToCharacter}>
            {isArise
              ? "⚔ Hunter Status"
              : "☠ Pirate Status"}
          </button>

          <button onClick={() => navigate("/resume")}>
            👤 Character Profile
          </button>

          <button onClick={() => navigate("/jobs/add")}>
            ＋ {isArise ? "New Quest" : "New Mission"}
          </button>

          <button onClick={() => navigate("/discover")}>
               Discover jobs

          </button>


        </nav>

        <div className="sidebar-footer">
          <button onClick={handleLogout}>
            ↪ Logout
          </button>
        </div>

      </aside>

      {/* Main Dashboard */}

      <main className="anime-main">

        <header className="anime-topbar">
          <div>
            <span className="system-indicator">
              ● {isArise ? "SYSTEM ONLINE" : "READY TO SAIL"}
            </span>

            <h2>Career Headquarters</h2>
          </div>

          <button
            className="profile-button"
            onClick={() => navigate("/resume")}
          >
            👤 My Resume
          </button>
        </header>

        {/* Hero Banner */}

        <section className="anime-hero">

          <div className="hero-decoration">
            <img
              src={
                isArise
                  ? "/anime/jinwoo.jpeg"
                  : "/anime/luffy.png"
              }
              alt={
                isArise
                  ? "Sung Jinwoo"
                  : "Monkey D. Luffy"
              }
              className="anime-character"
            />
          </div>

          <div className="hero-content">

            <span className="hero-label">
              {isArise
                ? "[ SYSTEM NOTIFICATION ]"
                : "— THE GRAND LINE AWAITS —"}
            </span>

            <h1>
              {isArise
                ? "Arise, Hunter."
                : "Set Sail, Captain!"}
            </h1>

            <p>
              {isArise
                ? "Every quest brings you closer to your next level."
                : "Your dream job is your One Piece. Begin your adventure."}
            </p>

            <div className="hero-actions">

              <button
                className="anime-primary-btn"
                onClick={() => navigate("/jobs/add")}
              >
                {isArise
                  ? "⚔ Accept New Quest"
                  : "⚓ Begin New Mission"}
              </button>

              <button
                className="anime-secondary-btn"
                onClick={() => navigate("/resume")}
              >
                View Character Profile
              </button>

            </div>
          </div>

        </section>

        {/* Real Job Statistics */}

        <section className="anime-stats">

          {stats.map((stat) => (
            <article
              className="anime-stat-card"
              key={stat.title}
            >
              <span className="stat-icon">
                {stat.icon}
              </span>

              <h3>{stat.title}</h3>

              <strong>
                {loading || error ? "—" : stat.value}
              </strong>

              <p>{stat.subtitle}</p>
            </article>
          ))}

        </section>

        {/* Character Leveling System */}

        <div id="character-status">
          <CharacterStatus isArise={isArise} />
        </div>

        {/* Resume and Future Discovery */}

        <section className="anime-feature-grid">

          <button
            className="anime-feature-card"
            onClick={() => navigate("/resume")}
          >
            <span>👤</span>

            <div>
              <h3>Character Profile</h3>
              <p>
                Upload your resume and unlock your skill profile.
              </p>
            </div>

            <span>→</span>
          </button>

<article className="anime-feature-card">
  <span>🔮</span>

  <div>
    <h3>AI Job Discovery</h3>
    <p>
      Discover opportunities matching your skills.
    </p>
    <button
  className="anime-feature-card"
  onClick={() => navigate("/discover")}
>
  <span>🔮</span>
  <div>
    <h3>AI Job Discovery</h3>
    <p>Discover opportunities matching your skills.</p>
  </div>
  <span>→</span>
</button>
  </div>
</article>

        </section>

        {/* Job Management */}

        <section
          className="anime-missions"
          id="mission-board"
        >

          <div className="mission-header">

            <div>
              <span className="section-label">
                {isArise
                  ? "[ QUEST LOG ]"
                  : "— ADVENTURE LOG —"}
              </span>

              <h2>
                {isArise ? "Quest Board" : "Mission Board"}
              </h2>

              <p>Manage your saved job opportunities.</p>
            </div>

            <button
              className="anime-primary-btn"
              onClick={() => navigate("/jobs/add")}
            >
              ＋ Add Job
            </button>

          </div>

          {/* Search and Status Filter */}

          <div className="mission-filters">

            <input
              type="search"
              aria-label="Search jobs"
              placeholder="Search jobs, companies, locations..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />

            <select
              aria-label="Filter by application status"
              value={statusFilter}
              onChange={(e) =>
                setStatusFilter(e.target.value)
              }
            >
              <option value="All">All Statuses</option>
              <option value="Saved">Saved</option>
              <option value="Applied">Applied</option>
              <option value="Interview">Interview</option>
              <option value="Offered">Offered</option>
              <option value="Rejected">Rejected</option>
            </select>

          </div>

          {loading && (
            <p className="anime-message">
              Loading your missions...
            </p>
          )}

          {error && (
            <p className="anime-error">{error}</p>
          )}

          {!loading && !error && jobs.length === 0 && (
            <div className="anime-empty">
              <h3>No missions yet</h3>
              <p>Your adventure begins with your first job.</p>

              <button
                className="anime-primary-btn"
                onClick={() => navigate("/jobs/add")}
              >
                Add Your First Job
              </button>
            </div>
          )}

          {!loading &&
            !error &&
            jobs.length > 0 &&
            filteredJobs.length === 0 && (
              <p className="anime-message">
                No jobs match your search or filter.
              </p>
            )}

          <div className="anime-jobs-grid">

            {filteredJobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                onDelete={handleDeleteJob}
              />
            ))}

          </div>

        </section>

        <footer className="anime-footer">
          {isArise
            ? "Keep leveling up. Your journey has just begun."
            : "Never give up on your dream. Keep sailing."}
        </footer>

      </main>

    </div>
  );
}