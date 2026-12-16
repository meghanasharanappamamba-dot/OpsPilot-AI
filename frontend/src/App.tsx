import { useState } from 'react'

import Login from './pages/LoginPage'
import Dashboard from './pages/Dashboard'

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

    <DashboardLayout
      user={session.user}
      onLogout={handleLogout}
    >

      <Dashboard
        token={session.token}
        role={session.user.role}
      />

    </DashboardLayout>

  )
}

export default App