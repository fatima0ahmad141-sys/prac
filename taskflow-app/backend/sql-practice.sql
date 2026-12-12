-- Day 8 homework: ten questions, ten queries on the TaskFlow data (PostgreSQL / Supabase)
-- Tables: users(id, email, name, password_hash)
--         tasks(id, title, priority, status, created_at, user_id -> users.id)

-- 1. All tasks, newest first
SELECT *
FROM tasks
ORDER BY created_at DESC;

-- 2. High-priority tasks that aren't done
SELECT *
FROM tasks
WHERE priority = 'high'
  AND status <> 'done';

-- 3. Tasks with "test" in the title, any case
SELECT *
FROM tasks
WHERE title ILIKE '%test%';

-- 4. The number of tasks per status
SELECT status, COUNT(*) AS task_count
FROM tasks
GROUP BY status;

-- 5. Every user with their task count, even 0
--    LEFT JOIN keeps users without tasks; COUNT(t.id) counts 0 for them
SELECT u.id, u.name, COUNT(t.id) AS task_count
FROM users u
LEFT JOIN tasks t ON t.user_id = u.id
GROUP BY u.id, u.name
ORDER BY task_count DESC;

-- 6. Users with more than 2 open tasks
--    HAVING filters groups, WHERE filters rows
SELECT u.id, u.name, COUNT(*) AS open_tasks
FROM users u
JOIN tasks t ON t.user_id = u.id
WHERE t.status <> 'done'
GROUP BY u.id, u.name
HAVING COUNT(*) > 2;

-- 7. Each user's oldest open task date
SELECT u.id, u.name, MIN(t.created_at) AS oldest_open_task
FROM users u
JOIN tasks t ON t.user_id = u.id
WHERE t.status <> 'done'
GROUP BY u.id, u.name;

-- 8. Mark all of Omar's tasks as done
UPDATE tasks
SET status = 'done'
WHERE user_id = (SELECT id FROM users WHERE name = 'Omar');

-- 9. Delete done tasks older than 30 days
DELETE FROM tasks
WHERE status = 'done'
  AND created_at < NOW() - INTERVAL '30 days';

-- 10. Page 2 of tasks, 5 per page, by id
--     OFFSET = (page - 1) * page_size = (2 - 1) * 5 = 5
SELECT *
FROM tasks
ORDER BY id
LIMIT 5 OFFSET 5;
