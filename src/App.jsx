import { useState } from "react";
import Login from "./Login";
import TasksPage from "./TasksPage";

function App() {
  // if there is a token, the user is logged in
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));

  function logout() {
    localStorage.removeItem("token");
    setLoggedIn(false);
  }

  if (!loggedIn) return <Login onLogin={() => setLoggedIn(true)} />;
  return <TasksPage onLogout={logout} />;
}

export default App;