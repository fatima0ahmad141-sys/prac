import { useState } from "react";
import { api, login } from "./api";

function Login({ onLogin }) {
  const [isNew, setIsNew] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (isNew) await api("/auth/register", "POST", { name, email, password });
      await login(email, password);
      onLogin();
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  }

  return (
    <main className="login">
      <h1>TaskFlow</h1>

      <form onSubmit={handleSubmit}>
        <h2>{isNew ? "Create an account" : "Log in"}</h2>

        {isNew && (
          <>
            <label htmlFor="name">Name</label>
            <input
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={50}
              required
            />
          </>
        )}

        <label htmlFor="email">Email</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={8}
          required
        />

        {error && <p className="error">{error}</p>}

        <button type="submit" disabled={loading}>
          {loading ? "Please wait…" : isNew ? "Create account" : "Log in"}
        </button>
      </form>

      <button type="button" className="link-btn" onClick={() => setIsNew(!isNew)}>
        {isNew ? "I already have an account" : "I'm new here, create an account"}
      </button>
    </main>
  );
}

export default Login;