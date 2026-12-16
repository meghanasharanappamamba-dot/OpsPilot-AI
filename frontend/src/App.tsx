import { useState } from 'react'

import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from 'react-router-dom'

import Login from './pages/LoginPage'
import Dashboard from './pages/Dashboard'

import IncidentList from './pages/IncidentList'
import ReportIncident from './pages/ReportIncident'
import IncidentDetails from './pages/IncidentDetails'

import DashboardLayout from
  './layouts/DashboardLayout'

import type { User } from './types/auth'


interface Session {

  user: User
  token: string

}


function App() {

  const [session, setSession] =
    useState<Session | null>(null)


  function handleLogin(
    user: User,
    token: string
  ) {

    setSession({ user, token })

  }


  function handleLogout() {

    setSession(null)

  }


  if (!session) {

    return <Login onLogin={handleLogin} />

  }


  return (

    <BrowserRouter>

      <DashboardLayout
        user={session.user}
        onLogout={handleLogout}
      >

        <Routes>

          <Route
            path="/"
            element={
              <Dashboard
                token={session.token}
                role={session.user.role}
              />
            }
          />

          <Route
            path="/incidents"
            element={
              <IncidentList token={session.token} />
            }
          />

          <Route
            path="/incidents/new"
            element={
              <ReportIncident token={session.token} />
            }
          />

          <Route
            path="/incidents/:id"
            element={
              <IncidentDetails token={session.token} />
            }
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />

        </Routes>

      </DashboardLayout>

    </BrowserRouter>

  )
}

export default App