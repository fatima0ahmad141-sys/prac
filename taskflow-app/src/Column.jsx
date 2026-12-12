import TaskCard from "./TaskCard";

function Column({ title, tasks, onMove, onDelete }) {
  return (
    <section className="column">
      <h2>{title} ({tasks.length})</h2>
      {tasks.length === 0 && <p className="empty">Nothing here yet</p>}
      {tasks.map((task) => (
        <TaskCard key={task.id} task={task} onMove={onMove} onDelete={onDelete} />
      ))}
    </section>
  );
}

export default Column;