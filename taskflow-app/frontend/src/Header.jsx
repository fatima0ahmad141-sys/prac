function Header({ name, count, onLogout }) {
  return (
    <header className="site-header">
      <span className="logo">TaskFlow</span>
      <span>
        {name && `Hello, ${name} · `}
        {count} {count === 1 ? "task" : "tasks"}
        <button type="button" className="logout-btn" onClick={onLogout}>
          Log out
        </button>
      </span>
    </header>
  );
}

export default Header;