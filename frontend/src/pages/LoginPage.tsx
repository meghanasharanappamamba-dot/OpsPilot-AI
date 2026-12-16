import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  Activity,
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight
} from 'lucide-react'

import { login, getProfile } from '../services/authService'
import type { User } from '../types/auth'

interface LoginProps {
  onLogin: (user: User, token: string) => void
}

export default function Login({ onLogin }: LoginProps) {

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault()

    setLoading(true)
    setError('')

    try {

      const response = await login(email, password)

      const user = await getProfile(
        response.access_token
      )

      onLogin(user, response.access_token)

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : 'Login failed'
      )

    } finally {

      setLoading(false)

    }
  }

  return (

    <main className="min-h-screen grid lg:grid-cols-2">

      <section className="hidden lg:flex flex-col
        justify-between bg-slate-950 text-white p-16">

        <div className="flex items-center gap-3">

          <Activity className="text-teal-400" size={32} />

          <h1 className="text-2xl font-semibold">
            OpsPilot AI
          </h1>

        </div>

        <div>

          <Activity
            className="text-teal-400 mb-8"
            size={64}
          />

          <h2 className="text-5xl font-semibold
            leading-tight">

            Resolve incidents.
            <br />
            Keep services running.

          </h2>

          <p className="text-slate-400 mt-6
            text-lg max-w-md">

            A centralized workspace for reporting,
            managing and resolving IT incidents.

          </p>

        </div>

        <p className="text-slate-500 text-sm">
          OpsPilot AI
        </p>

      </section>

      <section className="flex items-center
        justify-center p-6 sm:p-12">

        <div className="w-full max-w-md">

          <div className="flex items-center gap-2 mb-10">

            <Activity className="text-teal-600" />

            <span className="font-semibold text-xl">
              OpsPilot AI
            </span>

          </div>

          <h2 className="text-3xl font-bold">
            Welcome back
          </h2>

          <p className="text-slate-500 mt-2 mb-8">
            Sign in to your workspace.
          </p>

          <form
            onSubmit={handleSubmit}
            className="space-y-6"
          >

            <div>

              <label
                htmlFor="email"
                className="block text-sm font-medium mb-2"
              >
                Email address
              </label>

              <div className="relative">

                <Mail className="absolute left-3 top-3
                  text-slate-400" size={20} />

                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  autoComplete="email"
                  required
                  placeholder="name@example.com"
                  className="w-full rounded-lg border
                    border-slate-300 bg-white
                    py-3 pl-11 pr-4
                    focus:outline-2 focus:outline-teal-500"
                />

              </div>

            </div>

            <div>

              <label
                htmlFor="password"
                className="block text-sm font-medium mb-2"
              >
                Password
              </label>

              <div className="relative">

                <Lock className="absolute left-3 top-3
                  text-slate-400" size={20} />

                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  autoComplete="current-password"
                  required
                  placeholder="Enter your password"
                  className="w-full rounded-lg border
                    border-slate-300 bg-white
                    py-3 pl-11 pr-12
                    focus:outline-2 focus:outline-teal-500"
                />

                <button
                  type="button"
                  aria-label={
                    showPassword
                      ? 'Hide password'
                      : 'Show password'
                  }
                  onClick={() =>
                    setShowPassword(!showPassword)
                  }
                  className="absolute right-3 top-3
                    text-slate-500"
                >
                  {showPassword
                    ? <EyeOff size={20} />
                    : <Eye size={20} />
                  }
                </button>

              </div>

            </div>

            {error && (

              <div
                role="alert"
                className="rounded-lg bg-red-50
                  p-3 text-sm text-red-700"
              >
                {error}
              </div>

            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center
                justify-center gap-2 rounded-lg
                bg-teal-600 hover:bg-teal-700
                text-white py-3 font-semibold
                disabled:opacity-50"
            >

              {loading ? 'Signing in...' : 'Sign in'}

              {!loading && <ArrowRight size={18} />}

            </button>

          </form>

        </div>

      </section>

    </main>
  )
}