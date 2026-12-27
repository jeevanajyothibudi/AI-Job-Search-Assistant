
import { useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();

    setError("");
    setMessage("");
    setLoading(true);

    try {
      const data = await apiRequest(
        "/auth/forgot-password",
        {
          method: "POST",
          body: JSON.stringify({
            email: email.trim(),
          }),
        }
      );

      setMessage(data.message);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Forgot Password?</h1>

        <p>
          Enter your registered email address to
          receive a password reset link.
        </p>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {message ? (
          <div className="reset-success" role="status">
            <h3>Check your email</h3>

            <p>{message}</p>

            <p>
              Check your inbox and spam folder.
              The reset link expires in 15 minutes.
            </p>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <label htmlFor="email">Email</label>

            <input
              id="email"
              type="email"
              name="email"
              placeholder="Enter your registered email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />

            <button type="submit" disabled={loading}>
              {loading
                ? "Sending reset link..."
                : "Send Reset Link"}
            </button>
          </form>
        )}

        <p>
          Remember your password?{" "}
          <Link to="/login">Back to Login</Link>
        </p>
      </div>
    </div>
  );
}
