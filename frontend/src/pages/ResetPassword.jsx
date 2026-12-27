
import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { apiRequest } from "../api";

export default function ResetPassword() {
  const location = useLocation();
  const navigate = useNavigate();

  const [token, setToken] = useState(
    () => new URLSearchParams(location.search).get("token") || ""
  );

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const validToken = /^[A-Za-z0-9_-]{43}$/.test(token);

  // Remove the sensitive token from the address bar
  useEffect(() => {
    if (location.search) {
      navigate("/reset-password", { replace: true });
    }
  }, [location.search, navigate]);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    if (!validToken) {
      setError("Invalid password reset link.");
      return;
    }

    if ([...password].length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    if (new TextEncoder().encode(password).length > 72) {
      setError("Password must not exceed 72 bytes.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      const data = await apiRequest(
        "/auth/reset-password",
        {
          method: "POST",
          body: JSON.stringify({
            token: token,
            new_password: password,
          }),
        }
      );

      localStorage.removeItem("access_token");

      setMessage(data.message);
      setPassword("");
      setConfirmPassword("");
      setToken("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Reset Password</h1>

        <p>Create a new password for your CareerQuest account.</p>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {message ? (
          <div className="reset-success" role="status">
            <h3>Password Reset Successful!</h3>

            <p>{message}</p>

            <Link className="reset-login-link" to="/login">
              Back to Login
            </Link>
          </div>
        ) : !validToken ? (
          <div>
            <p className="error">
              Invalid or missing password reset link.
            </p>

            <p>
              <Link to="/forgot-password">
                Request a new reset link
              </Link>
            </p>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <label htmlFor="new-password">
              New Password
            </label>

            <div className="password-field">
              <input
                id="new-password"
                type={showPassword ? "text" : "password"}
                placeholder="Enter new password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="new-password"
                required
              />

              <button
                type="button"
                className="eye-btn"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={
                  showPassword ? "Hide passwords" : "Show passwords"
                }
              >
                {showPassword ? "🙈" : "👁️"}
              </button>
            </div>

            <label htmlFor="confirm-password">
              Confirm Password
            </label>

            <input
              id="confirm-password"
              type={showPassword ? "text" : "password"}
              placeholder="Confirm new password"
              value={confirmPassword}
              onChange={(e) =>
                setConfirmPassword(e.target.value)
              }
              autoComplete="new-password"
              required
            />

            <small className="password-hint">
              Use at least 8 characters and no more than 72 bytes.
            </small>

            <button type="submit" disabled={loading}>
              {loading
                ? "Resetting password..."
                : "Reset Password"}
            </button>

            <Link
              className="forgot-password-link"
              to="/forgot-password"
            >
              Request a new reset link
            </Link>
          </form>
        )}

        {!message && (
          <p className="auth-back-link">
            <Link to="/login">Back to Login</Link>
          </p>
        )}
      </div>
    </div>
  );
}
