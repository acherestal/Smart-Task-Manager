import { Link, Routes, Route, Navigate, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { apiFetch } from './api'
import Login from './Login.jsx'
import Signup from './Signup.jsx'
import Dashboard from './Dashboard.jsx'
import Projects from './Projects.jsx'

export default function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    (async () => {
      try {
        const me = await apiFetch('/api/me')
        setUser(me)
      } catch {
        setUser(null)
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  async function logout() {
    await apiFetch('/api/logout', { method: 'DELETE' })
    setUser(null)
    navigate('/login')
  }

  if (loading) return <div style={{ padding: 24 }}>Loading...</div>

  return (
    <div>
      <div style={{ padding: 16, borderBottom: '1px solid #ddd', display: 'flex', gap: 12, alignItems: 'center' }}>
        <Link to="/" style={{ fontWeight: 800, textDecoration: 'none' }}>Smart Task Manager</Link>
        {user && <Link to="/projects">Projects</Link>}
        <div style={{ marginLeft: 'auto' }}>
          {user ? (
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <span>Hi, {user.username}</span>
              <button onClick={logout}>Logout</button>
            </div>
          ) : (
            <div style={{ display: 'flex', gap: 10 }}>
              <Link to="/login">Login</Link>
              <Link to="/signup">Signup</Link>
            </div>
          )}
        </div>
      </div>

      <Routes>
        <Route path="/" element={user ? <Dashboard /> : <Navigate to="/login" replace />} />
        <Route path="/projects" element={user ? <Projects /> : <Navigate to="/login" replace />} />
        <Route path="/login" element={user ? <Navigate to="/" replace /> : <Login setUser={setUser} />} />
        <Route path="/signup" element={user ? <Navigate to="/" replace /> : <Signup setUser={setUser} />} />
      </Routes>
    </div>
  )
}
