import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";
import "./Profile.css";

const fields = [
  ["first_name", "First name"], ["last_name", "Last name"],
  ["email", "Application email", "email"], ["phone", "Phone with country code", "tel"],
  ["phone_country", "Phone country", ["India"]],
  ["city", "Current city, state and country"],
  ["school", "School or university"], ["degree", "Degree"],
  ["discipline", "Field of study"], ["skills", "Skills, separated by commas"],
  ["linkedin", "LinkedIn", "url"], ["github", "GitHub", "url"],
  ["website", "Portfolio", "url"],
];

const choices = ["Yes", "No"];
const preferences = [
  ["experience_years", "Total years of experience", "years"],
  ["notice_days", "Notice period in days", "days"],
  ["expected_salary", "Expected salary with currency and period"],
  ["relocate", "Willing to relocate?", choices],
  ["india_authorized", "Authorized to work in India?", choices],
  ["india_sponsorship", "Need visa sponsorship in India now or later?", choices],
  ["us_authorized", "Authorized to work in the US?", choices],
  ["us_sponsorship", "Need visa sponsorship in the US now or later?", choices],
];

function profileField([key, label, type], details) {
  const props = { name: key, defaultValue: details[key] || "" };
  const numeric = type === "years" || type === "days";
  return <label key={key}>{label}
    {Array.isArray(type) ? (
      <select {...props}>
        <option value="">{key === "phone_country" ? "Use +91 if present" : "Leave unanswered"}</option>
        {type.map(value => <option key={value}>{value}</option>)}
      </select>
    ) : (
      <input {...props} type={numeric ? "number" : type || "text"}
        min={numeric ? 0 : undefined} max={type === "days" ? 999 : type === "years" ? 99 : undefined}
        step={type === "years" ? "0.01" : undefined}
        placeholder={key === "city" ? "City, State, Country" : undefined}
        required={["first_name", "email"].includes(key)} />
    )}
  </label>;
}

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
    const details = Object.fromEntries([...fields, ...preferences].map(([key, , type]) => [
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
        {fields.map(field => profileField(field, profile.details))}
        <h2>Optional job preferences</h2>
        <p>Save only answers you want reused on matching forms. Work eligibility and
          sponsorship need a matching country in the question. Review every answer before submitting.</p>
        {preferences.map(field => profileField(field, profile.details))}
        <h2>Resume</h2>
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
