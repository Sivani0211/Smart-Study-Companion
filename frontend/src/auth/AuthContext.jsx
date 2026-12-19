
import { createContext, useContext, useEffect, useState } from 'react'

const AuthContext = createContext(null)

const API_URL = (
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')

const TOKEN_KEY = 'smart_study_companion_token'
const USER_KEY = 'smart_study_companion_user'

function getCachedUser() {
  try {
    const cachedUser = localStorage.getItem(USER_KEY)
    return cachedUser ? JSON.parse(cachedUser) : null
  } catch {
    return null
  }
}

async function readResponse(response) {
  try {
    return await response.json()
  } catch {
    return {}
  }
}

function getErrorMessage(data, fallback) {
  if (typeof data?.detail === 'string') {
    return data.detail
  }

  if (Array.isArray(data?.detail)) {
    return data.detail
      .map((item) => item.msg)
      .filter(Boolean)
      .join(', ') || fallback
  }

  return fallback
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getCachedUser)

  const [token, setToken] = useState(
    () => localStorage.getItem(TOKEN_KEY)
  )

  const [loading, setLoading] = useState(true)

  // Restore the existing login session.
  useEffect(() => {
    let cancelled = false

    async function restoreSession() {
      if (!token) {
        localStorage.removeItem(USER_KEY)

        if (!cancelled) {
          setUser(null)
          setLoading(false)
        }

        return
      }

      setLoading(true)

      try {
        const response = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        const data = await readResponse(response)

        if (!response.ok) {
          if (response.status === 401 || response.status === 403) {
            localStorage.removeItem(TOKEN_KEY)
            localStorage.removeItem(USER_KEY)

            if (!cancelled) {
              setToken(null)
              setUser(null)
            }

            return
          }

          throw new Error(
            getErrorMessage(
              data,
              'Unable to verify your login session.'
            )
          )
        }

        localStorage.setItem(USER_KEY, JSON.stringify(data))

        if (!cancelled) {
          setUser(data)
        }
      } catch (error) {
        console.error('Session restoration failed:', error)

        // Keep the cached user and token during temporary network failures.
        if (!cancelled) {
          setUser(getCachedUser())
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    restoreSession()

    return () => {
      cancelled = true
    }
  }, [token])

  // Register a new student.
  async function register(formData) {
    let response

    try {
      response = await fetch(`${API_URL}/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      })
    } catch {
      throw new Error(
        'Unable to connect to the server. Please check your internet connection and try again.'
      )
    }

    const data = await readResponse(response)

    if (!response.ok) {
      throw new Error(
        getErrorMessage(
          data,
          'Registration failed. Please check your details.'
        )
      )
    }

    return data
  }

  // Login an existing student.
  async function login(email, password) {
    let response

    try {
      response = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      })
    } catch {
      throw new Error(
        'Unable to connect to the server. Please check your internet connection and try again.'
      )
    }

    const data = await readResponse(response)

    if (!response.ok) {
      throw new Error(
        getErrorMessage(
          data,
          'Login failed. Please check your email and password.'
        )
      )
    }

    if (!data.access_token || !data.user) {
      throw new Error('The server returned an invalid login response.')
    }

    localStorage.setItem(TOKEN_KEY, data.access_token)
    localStorage.setItem(USER_KEY, JSON.stringify(data.user))

    setUser(data.user)
    setToken(data.access_token)

    return data
  }

  // Logout the current student.
  function logout() {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)

    setToken(null)
    setUser(null)
    setLoading(false)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        register,
        login,
        logout,
        isAuthenticated: Boolean(token),
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

// Access authentication details from any component.
export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider.')
  }

  return context
}
