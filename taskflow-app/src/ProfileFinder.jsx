import { useState } from "react";

function ProfileFinder() {
  const [query, setQuery] = useState("");
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    const name = query.trim();
    if (!name) return;
    setLoading(true);
    setError("");
    setUser(null);
    try {
      const res = await fetch(`https://api.github.com/users/${name}`);
      if (res.status === 404) throw new Error("No such user");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setUser(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>GitHub Profile Finder</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="username">GitHub username</label>
        <input
          id="username"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit">Search</button>
      </form>

      {loading && <p>Loading…</p>}
      {error && <p>{error}</p>}
      {user && (
        <article>
          <img src={user.avatar_url} alt={user.login} width="100" />
          <h3>{user.name || user.login}</h3>
          <p>Public repos: {user.public_repos}</p>
          <a href={user.html_url}>View profile on GitHub</a>
        </article>
      )}
    </section>
  );
}

export default ProfileFinder;
