
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";
import "./TelegramSettings.css";

const BOT_USERNAME = "AIJobCareerQuest_bot";

export default function TelegramSettings() {
  const [status, setStatus] = useState(null);
  const [title, setTitle] = useState("");
  const [location, setLocation] = useState("");
  const [linkCode, setLinkCode] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);

  const theme =
    localStorage.getItem("career_theme") === "grandline"
      ? "grandline"
      : "arise";

  const isArise = theme === "arise";

  useEffect(() => {
    async function loadSettings() {
      try {
        const [connection, preferences] = await Promise.all([
          apiRequest("/telegram/status"),
          apiRequest("/telegram/preferences"),
        ]);

        setStatus(connection);
        setTitle(preferences.job_title || "");
        setLocation(preferences.location || "");
      } catch (err) {
        setError(err.message);
      } finally {
        setBusy(false);
      }
    }

    loadSettings();
  }, []);

  async function runAction(action) {
    setBusy(true);
    setMessage("");
    setError("");

    try {
      await action();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function connectTelegram() {
    runAction(async () => {
      const data = await apiRequest("/telegram/link", {
        method: "POST",
      });

      setLinkCode(data.link_code);

      setMessage(
        "Open Telegram Bot and press Start. Link expires in 10 minutes."
      );
    });
  }

  function refreshStatus() {
    runAction(async () => {
      const data = await apiRequest("/telegram/status");

      setStatus(data);

      if (data.connected) {
        setLinkCode("");
        setMessage("Telegram connected successfully!");
      } else {
        setMessage("Telegram is not connected yet.");
      }
    });
  }

  function savePreferences(event) {
    event.preventDefault();

    runAction(async () => {
      const data = await apiRequest("/telegram/preferences", {
        method: "POST",
        body: JSON.stringify({
          job_title: title.trim(),
          location: location.trim(),
        }),
      });

      setTitle(data.job_title ?? title.trim());
      setLocation(data.location ?? location.trim());
      setMessage(data.message);
    });
  }

  function testNotification() {
    runAction(async () => {
      const data = await apiRequest(
        "/telegram/test-notification",
        {
          method: "POST",
        }
      );

      setMessage(
        `${data.message}. Jobs: ${data.jobs_count}`
      );
    });
  }

  function disconnectTelegram() {
    if (!window.confirm("Disconnect your Telegram account?")) {
      return;
    }

    runAction(async () => {
      const data = await apiRequest("/telegram/disconnect", {
        method: "POST",
      });

      setStatus({
        connected: false,
        enabled: false,
      });

      setLinkCode("");
      setMessage(data.message);
    });
  }

  async function copyCommand() {
    try {
      await navigator.clipboard.writeText(
        `/start ${linkCode}`
      );

      setError("");
      setMessage("Command copied successfully!");
    } catch {
      setError(
        "Copy failed. Please copy the command manually."
      );
    }
  }

  const telegramLink = linkCode
    ? `https://t.me/${BOT_USERNAME}?start=${encodeURIComponent(linkCode)}`
    : `https://t.me/${BOT_USERNAME}`;

  return (
    <main className={`telegram-settings ${theme}`}>
      <div className="tg-container">

        <Link className="tg-back" to="/dashboard">
          ← Back to Headquarters
        </Link>

        {/* Hero Section */}

        <header className="tg-hero">
          <div className="tg-hero-content">

            <span className="tg-label">
              {isArise
                ? "[ SYSTEM COMMUNICATION ]"
                : "— GRAND LINE COMMUNICATION —"}
            </span>

            <h1>Telegram Job Alerts</h1>

            <p>
              {isArise
                ? "Hunter, stay ready for your next opportunity."
                : "Captain, never miss your next adventure."}
            </p>

            <span
              className={`tg-status ${
                status?.connected
                  ? "connected"
                  : "disconnected"
              }`}
            >
              ●{" "}
              {status === null
                ? "Status unknown"
                : status.connected
                ? "Connected"
                : "Not connected"}
            </span>

          </div>

          <img
            className="tg-character"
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
          />

        </header>

        {/* Messages */}

        {message && (
          <div className="tg-message" role="status">
            {message}
          </div>
        )}

        {error && (
          <div className="tg-error" role="alert">
            {error}
          </div>
        )}

        {busy && (
          <p className="tg-loading" role="status">
            Processing request...
          </p>
        )}

        <div className="tg-grid">

          {/* Account Connection */}

          <section className="tg-card">

            <span className="tg-icon">📡</span>

            <h2>Account Connection</h2>

            <p>
              Securely connect your Telegram account to
              your AI Job Assistant profile.
            </p>

            <div className="tg-info">
              <span>Connection status</span>

              <strong>
                {status === null
                  ? "Unknown"
                  : status.connected
                  ? "Connected"
                  : "Not connected"}
              </strong>
            </div>

            <div className="tg-info">
              <span>Alerts enabled</span>

              <strong>
                {status === null
                  ? "Unknown"
                  : status.enabled
                  ? "Yes"
                  : "No"}
              </strong>
            </div>

            {status && !status.connected && (
              <button
                className="tg-primary"
                disabled={busy}
                onClick={connectTelegram}
              >
                {linkCode
                  ? "Generate New Link"
                  : "Connect Telegram"}
              </button>
            )}

            {/* Telegram Deep Linking */}

            {linkCode && !status?.connected && (
              <div className="tg-link-box">

                <h3>Connect Your Telegram</h3>

                <p>
                  Open our Telegram bot and press Start
                  to securely connect your account.
                </p>

                <a
                  className="tg-telegram-link"
                  href={telegramLink}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  ✈ Open Telegram Bot
                </a>

                <small>
                  This private link expires in 10 minutes.
                  Do not share it with anyone.
                </small>

                <details className="tg-manual-link">

                  <summary>
                    Having trouble? Connect manually
                  </summary>

                  <p>
                    Copy this command and send it to
                    @{BOT_USERNAME}.
                  </p>

                  <input
                    aria-label="Telegram linking command"
                    value={`/start ${linkCode}`}
                    readOnly
                  />

                  <button
                    className="tg-secondary"
                    disabled={busy}
                    onClick={copyCommand}
                  >
                    Copy Command
                  </button>

                </details>

              </div>
            )}

            <button
              className="tg-secondary"
              disabled={busy}
              onClick={refreshStatus}
            >
              Refresh Connection Status
            </button>

            {status?.connected && (
              <>
                <a
                  className="tg-telegram-link"
                  href={`https://t.me/${BOT_USERNAME}`}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  ✈ Open Telegram Bot
                </a>

                <button
                  className="tg-danger"
                  disabled={busy}
                  onClick={disconnectTelegram}
                >
                  Disconnect Telegram
                </button>
              </>
            )}

          </section>

          {/* Job Preferences */}

          <section className="tg-card">

            <span className="tg-icon">🎯</span>

            <h2>Job Preferences</h2>

            <p>
              Choose the opportunities you want to discover.
            </p>

            <form onSubmit={savePreferences}>

              <label htmlFor="tg-title">
                Preferred Job Title
              </label>

              <input
                id="tg-title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Python Developer"
                minLength={2}
                maxLength={150}
                required
              />

              <label htmlFor="tg-location">
                Preferred Location
              </label>

              <input
                id="tg-location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="Hyderabad"
                maxLength={150}
              />

              <button
                className="tg-primary"
                disabled={busy}
                type="submit"
              >
                Save Preferences
              </button>

            </form>

          </section>

          {/* Test Notification */}

          <section className="tg-card">

            <span className="tg-icon">🔔</span>

            <h2>Test Notification</h2>

            <p>
              Send a sample job digest to your Telegram bot.
            </p>

            <div className="tg-warning">
              TEST MODE — Demo jobs only.
              Previously notified jobs will not be sent again.
            </div>

            <button
              className="tg-primary"
              disabled={
                busy ||
                !status?.connected ||
                !status?.enabled
              }
              onClick={testNotification}
            >
              Send Test Notification
            </button>

          </section>

          {/* Automatic Alerts */}

          <section className="tg-card">

            <span className="tg-icon">⏰</span>

            <h2>Automatic Alerts</h2>

            <p>
              Planned daily notification schedule (IST).
            </p>

            <div className="tg-schedule">
              <span>10:00 AM</span>
              <span>02:30 PM</span>
              <span>06:00 PM</span>
              <span>10:30 PM</span>
            </div>

            <div className="tg-warning">
              Coming soon — Automatic scheduling is not
              active yet.
            </div>

          </section>

        </div>

        <footer className="tg-footer">
          {isArise
            ? "Stay alert, Hunter. Your next quest awaits."
            : "Keep sailing, Captain. Your treasure awaits."}
        </footer>

      </div>
    </main>
  );
}
