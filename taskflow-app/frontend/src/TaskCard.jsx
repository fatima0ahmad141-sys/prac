function TaskCard({ task, onMove, onDelete }) {
  return (
    <article className={`task ${task.priority}`}>
      <h3>{task.title}</h3>
      <p>Priority: {task.priority}</p>
      {task.status !== "done" && (
        <button className="move-btn" onClick={() => onMove(task.id)}>
          Move →
        </button>
      )}
      <button className="delete-btn" onClick={() => onDelete(task.id)}>
        Delete
      </button>
    </article>
  );
}

export default TaskCard;