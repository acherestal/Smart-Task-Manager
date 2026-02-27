import { useEffect, useState } from 'react'
import { apiFetch } from './api'

export default function Dashboard() {
  const [tasks, setTasks] = useState([])
  const [projects, setProjects] = useState([])
  const [title, setTitle] = useState('')
  const [deadline, setDeadline] = useState('')
  const [importance, setImportance] = useState(3)
  const [projectId, setProjectId] = useState('')
  const [error, setError] = useState('')

  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)

  async function loadProjects() {
    try {
      const data = await apiFetch('/api/projects')
      setProjects(data)
    } catch {
      setProjects([])
    }
  }

  async function loadTasks(newPage = page) {
    setError('')
    try {
      const data = await apiFetch(`/api/tasks?page=${newPage}&per_page=10`)
      setTasks(data.items || [])
      setPage(data.page)
      setPages(data.pages || 1)
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => {
    loadProjects()
    loadTasks(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function addTask(e) {
    e.preventDefault()
    setError('')
    try {
      await apiFetch('/api/tasks', {
        method: 'POST',
        body: JSON.stringify({
          title,
          deadline: deadline || null,
          importance_level: Number(importance),
          project_id: projectId ? Number(projectId) : null,
        }),
      })
      setTitle('')
      setDeadline('')
      setImportance(3)
      setProjectId('')
      await loadTasks(1)
    } catch (e) {
      setError(e.message)
    }
  }

  async function toggleComplete(task) {
    await apiFetch(`/api/tasks/${task.id}`, { method: 'PATCH', body: JSON.stringify({ completed: !task.completed }) })
    loadTasks(page)
  }

  async function deleteTask(task) {
    await apiFetch(`/api/tasks/${task.id}`, { method: 'DELETE' })
    loadTasks(page)
  }

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto' }}>
      <h2>Dashboard</h2>
      {error && <div style={{ color: 'crimson', margin: '10px 0' }}>{error}</div>}

      <div style={{ border: '1px solid #ddd', padding: 16, borderRadius: 8, marginBottom: 16 }}>
        <h3>Create Task</h3>
        <form onSubmit={addTask} style={{ display: 'grid', gap: 10 }}>
          <input placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
          <input type="date" value={deadline} onChange={(e) => setDeadline(e.target.value)} />
          <label style={{ display: 'grid', gap: 6 }}>
            Project (optional)
            <select value={projectId} onChange={(e) => setProjectId(e.target.value)}>
              <option value="">— None —</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </label>
          <label style={{ display: 'grid', gap: 6 }}>
            Importance (1-5)
            <input type="number" min="1" max="5" value={importance} onChange={(e) => setImportance(e.target.value)} />
          </label>
          <button>Add</button>
        </form>
      </div>

      <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 10 }}>
        <button disabled={page <= 1} onClick={() => loadTasks(page - 1)}>Prev</button>
        <span>Page {page} of {pages}</span>
        <button disabled={page >= pages} onClick={() => loadTasks(page + 1)}>Next</button>
      </div>

      <div style={{ display: 'grid', gap: 10 }}>
        {tasks.map((t) => (
          <div key={t.id} style={{ border: '1px solid #ddd', padding: 14, borderRadius: 8 }}>
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <strong style={{ textDecoration: t.completed ? 'line-through' : 'none' }}>{t.title}</strong>
              <span style={{ marginLeft: 'auto' }}>Score: {t.smart_priority_score}</span>
            </div>
            <div style={{ fontSize: 13, opacity: 0.8 }}>
              Deadline: {t.deadline || '—'} · Importance: {t.importance_level}
            </div>
            <div style={{ display: 'flex', gap: 10, marginTop: 8 }}>
              <button onClick={() => toggleComplete(t)}>{t.completed ? 'Mark Incomplete' : 'Mark Complete'}</button>
              <button onClick={() => deleteTask(t)}>Delete</button>
            </div>
          </div>
        ))}
        {!tasks.length && <div>No tasks yet.</div>}
      </div>
    </div>
  )
}
