import Column from "./Column";

const COLUMNS = [
  { status: "todo", title: "To Do" },
  { status: "doing", title: "Doing" },
  { status: "done", title: "Done" },
];

function Board({ tasks, onMove, onDelete }) {
  return (
    <div className="board">
      {COLUMNS.map((col) => (
        <Column
          key={col.status}
          title={col.title}
          tasks={tasks.filter((t) => t.status === col.status)}
          onMove={onMove}
          onDelete={onDelete}
        />
      ))}
    </div>
  );
}

export default Board;