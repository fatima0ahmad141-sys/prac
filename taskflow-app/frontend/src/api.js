// The address of the backend: localhost on the laptop, the real one after deploy
const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function send(path, options) {
  let res;
  try {
    res = await fetch(API + path, options);
  } catch {
    throw new Error("Can't reach the server. Try again in a minute.");
  }
  if (res.ok) return res.status === 204 ? null : res.json();

  // Not ok: show the message that the API sent
  const data = await res.json().catch(() => null);
  const detail = data?.detail;
  const message = Array.isArray(detail) ? detail[0].msg : detail;
  const error = new Error(message ?? `HTTP ${res.status}`);
  error.status = res.status;
  throw error;
}

// Every request after login: adds the token
export async function api(path, method = "GET", body) {
  try {
    return await send(path, {
      method,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${localStorage.getItem("token")}`,
      },
      body: body && JSON.stringify(body),
    });
  } catch (err) {
    if (err.status === 401) {
      // the token expired: go back to the login page
      localStorage.removeItem("token");
      window.location.reload();
    }
    throw err;
  }
}

// Login sends form fields, not JSON, and saves the token
export async function login(email, password) {
  const data = await send("/auth/login", {
    method: "POST",
    body: new URLSearchParams({ username: email, password }),
  });
  localStorage.setItem("token", data.access_token);
}