import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";
import "./Profile.css";

const fields = [
  ["first_name", "First name"], ["last_name", "Last name"],
  ["email", "Application email", "email"], ["phone", "Phone with country code", "tel"],
  ["school", "School or university"], ["degree", "Degree"],
  ["discipline", "Field of study"], ["skills", "Skills, separated by commas"],
  ["linkedin", "LinkedIn", "url"], ["github", "GitHub", "url"],
  ["website", "Portfolio", "url"],
];

export default function Profile() {
  const [profile, setProfile] = useState(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    apiRequest("/profile").then(setProfile).catch(err => setMessage(err.message));
  }, []);

  async function save(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const details = Object.fromEntries(fields.map(([key, , type]) => [
      key, form.get(key).trim() || (type === "url" ? null : ""),
    ]));
    const file = form.get("resume");
    setBusy(true);
    setMessage("");
    try {
      if (file.name) {
        const body = new FormData();
        body.append("file", file);
        const result = await apiRequest("/resume/upload", { method: "POST", body });
        if (!details.skills) details.skills = result.skills.join(", ");
        setProfile(old => ({ ...old, filename: result.filename, has_pdf: true }));
      }
      await apiRequest("/profile", { method: "PUT", body: JSON.stringify(details) });
      setProfile(await apiRequest("/profile"));
      setMessage("Profile saved. Review each application before submitting.");
    } catch (err) {
      setMessage(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="cq-profile">
      <Link to="/dashboard">← Dashboard</Link>
      <h1>Application profile</h1>
      <p>Apply on supported Greenhouse forms with the CareerQuest extension.
        You review and submit. Your login email stays the same.</p>
      {profile && <form onSubmit={save} key={JSON.stringify(profile)}>
        {fields.map(([key, label, type]) => (
          <label key={key}>{label}
            <input name={key} type={type || "text"} defaultValue={profile.details[key] || ""}
              required={["first_name", "email"].includes(key)} />
          </label>
        ))}
        <label>Resume · PDF up to 5 MB
          <input type="file" name="resume" accept=".pdf,application/pdf" />
        </label>
        <p>{profile.has_pdf ? profile.filename : "Upload your PDF to enable attachments."}
          {" "}Matching uses skills extracted from the PDF. The skills field is for autofill.</p>
        <button disabled={busy}>{busy ? "Saving…" : "Save profile"}</button>
      </form>}
      <p role="status">{message || (!profile && "Loading profile…")}</p>
      <Link to="/discover">Discover jobs →</Link>
    </main>
  );
}
