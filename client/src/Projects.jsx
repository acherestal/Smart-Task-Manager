import { useEffect, useState } from 'react'
import { apiFetch } from './api'

export default function Projects() {
  const [projects, setProjects] = useState([])
  const [name, setName] = useState('')
  const [error, setError] = useState('')

  async function load() {
    setError('')
    try {
      const data = await apiFetch('/api/projects')
      setProjects(data)
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => { load() }, [])

  async function add(e) {
    e.preventDefault()
    setError('')
    try {
      await apiFetch('/api/projects', { method: 'POST', body: JSON.stringify({ name }) })
      setName('')
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  async function rename(p) {
    const newName = prompt('New project name:', p.name)
    if (newName === null) return
    await apiFetch(`/api/projects/${p.id}`, { method: 'PATCH', body: JSON.stringify({ name: newName }) })
    load()
  }

  async function remove(p) {
    await apiFetch(`/api/projects/${p.id}`, { method: 'DELETE' })
    load()
  }

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto' }}>
      <h2>Projects</h2>
      {error && <div style={{ color: 'crimson', margin: '10px 0' }}>{error}</div>}

      <div style={{ border: '1px solid #ddd', padding: 16, borderRadius: 8, marginBottom: 16 }}>
        <h3>Create Project</h3>
        <form onSubmit={add} style={{ display: 'flex', gap: 10 }}>
          <input placeholder="Project name" value={name} onChange={(e) => setName(e.target.value)} />
          <button>Add</button>
        </form>
      </div>

      <div style={{ display: 'grid', gap: 10 }}>
        {projects.map((p) => (
          <div key={p.id} style={{ border: '1px solid #ddd', padding: 14, borderRadius: 8, display: 'flex', gap: 10, alignItems: 'center' }}>
            <strong>{p.name}</strong>
            <div style={{ marginLeft: 'auto', display: 'flex', gap: 10 }}>
              <button onClick={() => rename(p)}>Rename</button>
              <button onClick={() => remove(p)}>Delete</button>
            </div>
          </div>
        ))}
        {!projects.length && <div>No projects yet.</div>}
      </div>
    </div>
  )
}
