
import { useEffect, useState } from 'react'
import {
  NavLink,
  Routes,
  Route,
  Outlet,
  Navigate,
} from 'react-router-dom'

import Dashboard from './pages/Dashboard'
import StudyAssistant from './pages/StudyAssistant'
import CareerGuide from './pages/CareerGuide'
import CollegeEnquiry from './pages/CollegeEnquiry'

import Login from './auth/Login'
import Register from './auth/Register'
import ProtectedRoute from './auth/ProtectedRoute'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function Profile() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchProfile = async () => {
      const token = localStorage.getItem('smart_study_companion_token')

      if (!token) {
        setError('Please log in again to view your profile.')
        setLoading(false)
        return
      }

      try {
        const response = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            typeof data.detail === 'string'
              ? data.detail
              : 'Unable to load your profile.'
          )
        }

        setUser(data.user || data)
      } catch (err) {
        setError(err.message || 'Unable to connect to the server.')
      } finally {
        setLoading(false)
      }
    }

    fetchProfile()
  }, [])

  const excludedFields = [
    'password',
    'hashed_password',
    'access_token',
    'token',
  ]

  const displayFields = user
    ? Object.entries(user).filter(
        ([key, value]) =>
          !excludedFields.includes(key.toLowerCase()) &&
          value !== null &&
          value !== undefined &&
          typeof value !== 'object'
      )
    : []

  return (
    <main className="min-h-screen bg-slate-50 p-6 md:p-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900">
          My Profile
        </h1>

        <p className="mt-2 text-slate-500">
          View your account information.
        </p>
      </div>

      <section className="max-w-3xl rounded-2xl border bg-white p-6 shadow-sm">
        <div className="mb-6 flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-blue-100 text-3xl">
            ðŸ‘¤
          </div>

          <div>
            <h2 className="text-xl font-bold text-slate-900">
              Account Details
            </h2>
            <p className="text-sm text-slate-500">
              Your registered information
            </p>
          </div>
        </div>

        {loading && (
          <p className="text-slate-500">
            Loading your profile...
          </p>
        )}

        {error && (
          <p className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </p>
        )}

        {!loading && !error && displayFields.length > 0 && (
          <div className="space-y-4">
            {displayFields.map(([key, value]) => (
              <div
                key={key}
                className="rounded-lg border border-slate-200 p-4"
              >
                <p className="text-sm font-medium capitalize text-slate-500">
                  {key.replace(/_/g, ' ')}
                </p>

                <p className="mt-1 break-words font-semibold text-slate-800">
                  {String(value)}
                </p>
              </div>
            ))}
          </div>
        )}

        {!loading && !error && displayFields.length === 0 && (
          <p className="text-slate-500">
            No account details were returned by the server.
          </p>
        )}
      </section>
    </main>
  )
}

function AppLayout() {
  const navigationItems = [
    { name: 'Dashboard', path: '/', icon: 'ðŸ ' },
    { name: 'Study Assistant', path: '/study', icon: 'ðŸ“š' },
    { name: 'Resume & Career', path: '/career', icon: 'ðŸ’¼' },
    { name: 'College Enquiry', path: '/college', icon: 'ðŸŽ“' },
    { name: 'My Profile', path: '/profile', icon: 'ðŸ‘¤' },
  ]

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 md:flex-row">
      <aside className="w-full shrink-0 bg-slate-900 p-5 text-white md:min-h-screen md:w-64">
        <div className="mb-10">
          <h1 className="text-xl font-bold">
            Smart Study
            <span className="block text-blue-400">Companion</span>
          </h1>

          <p className="mt-2 text-xs text-slate-400">
            Learn Smarter, Grow Faster
          </p>
        </div>

        <nav className="space-y-2">
          {navigationItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <span>{item.icon}</span>
              <span>{item.name}</span>
            </NavLink>
          ))}
        </nav>

        <div className="mt-10 rounded-xl bg-slate-800 p-4">
          <p className="text-sm font-semibold">
            Your AI Learning Partner
          </p>

          <p className="mt-2 text-xs leading-5 text-slate-400">
            Learn, improve and achieve your goals with AI.
          </p>
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        <Outlet />
      </div>
    </div>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="study" element={<StudyAssistant />} />
          <Route path="career" element={<CareerGuide />} />
          <Route path="college" element={<CollegeEnquiry />} />
          <Route path="profile" element={<Profile />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
