import { useEffect, useState } from "react";
import { api } from "./api";
import AiSummary from "./AiSummary";
import Board from "./Board";
import Header from "./Header";
import TaskForm from "./TaskForm";

const NEXT = { todo: "doing", doing: "done" };

function TasksPage({ onLogout }) {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [error, setError] = useState("");

  // [] = run once, when the page opens
  useEffect(() => {
    const showError = (err) => setError(err.message);
    api("/auth/me").then(setUser).catch(showError);
    api("/tasks").then(setTasks).catch(showError);
  }, []);

  // Runs an action, and shows its error if there is one
  async function run(action) {
    setError("");
    try {
      await action();
    } catch (err) {
      setError(err.message);
    }
  }

  const addTask = (title, priority) =>
    run(async () => {
      const task = await api("/tasks", "POST", { title, priority });
      setTasks((old) => [...old, task]);
    });

  const moveTask = (id) =>
    run(async () => {
      const status = NEXT[tasks.find((t) => t.id === id).status];
      const updated = await api(`/tasks/${id}`, "PATCH", { status });
      setTasks((old) => old.map((t) => (t.id === id ? updated : t)));
    });

  const deleteTask = (id) =>
    run(async () => {
      await api(`/tasks/${id}`, "DELETE");
      setTasks((old) => old.filter((t) => t.id !== id));
    });

  return (
    <>
      <Header name={user?.name} count={tasks.length} onLogout={onLogout} />
      {error && <p className="error">{error}</p>}
      <TaskForm onAdd={addTask} />
      <AiSummary disabled={tasks.length === 0} />
      <Board tasks={tasks} onMove={moveTask} onDelete={deleteTask} />
    </>
  );
}

export default TasksPage;