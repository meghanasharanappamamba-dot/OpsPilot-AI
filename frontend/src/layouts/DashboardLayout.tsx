import {
  Activity,
  LayoutDashboard,
  LogOut,
  UserCircle
} from 'lucide-react'

import type { ReactNode } from 'react'
import type { User } from '../types/auth'
import { NavLink } from 'react-router-dom'
import { Ticket, PlusCircle } from 'lucide-react'
import { Users } from 'lucide-react'
import { Timer } from 'lucide-react'

interface DashboardLayoutProps {
  user: User
  onLogout: () => void
  children: ReactNode
}

export default function DashboardLayout({
  user,
  onLogout,
  children
}: DashboardLayoutProps) {

  return (

    <div className="min-h-screen bg-slate-50
      md:flex">

      <aside className="bg-slate-950 text-white
        w-full md:w-64 md:sticky md:top-0
        md:h-screen p-5 flex flex-col">

        <div className="flex items-center
          gap-3 mb-8">

          <Activity
            className="text-teal-400"
            size={30}
          />

          <span className="text-xl font-semibold">
            OpsPilot AI
          </span>

        </div>

        <nav className="flex-1 space-y-2">

  {[
  {
    to: '/',
    label: 'Overview',
    icon: LayoutDashboard
  },
  {
    to: '/incidents',
    label: 'Incidents',
    icon: Ticket
  },
  {
    to: '/incidents/new',
    label: 'Report incident',
    icon: PlusCircle
  },
  {
  to: '/sla',
  label: 'SLA Monitoring',
  icon: Timer
},
  ...(user.role === 'admin'
    ? [
        {
          to: '/engineers',
          label: 'Engineers',
          icon: Users
        }
      ]
    : [])
].map(item => (

    <NavLink
      key={item.to}
      to={item.to}
      end={item.to === '/'}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-lg
        px-4 py-3 font-medium ${
          isActive
            ? 'bg-slate-800 text-teal-400'
            : 'text-slate-300 hover:bg-slate-800'
        }`
      }
    >

      <item.icon size={20} />

      {item.label}

    </NavLink>

  ))}

</nav>

        <div className="mt-6 border-t
          border-slate-800 pt-5">

          <div className="flex gap-3 items-center">

            <UserCircle
              size={32}
              className="text-slate-400"
            />

            <div className="min-w-0">

              <p className="font-medium truncate">
                {user.name}
              </p>

              <p className="text-sm text-slate-400
                capitalize">

                {user.role}

              </p>

            </div>

          </div>

          <button
            onClick={onLogout}
            className="mt-5 w-full flex items-center
              gap-3 rounded-lg px-4 py-3
              text-slate-300 hover:bg-slate-800"
          >

            <LogOut size={18} />
            Logout

          </button>

        </div>

      </aside>

      <div className="flex-1 min-w-0">

        <header className="bg-white border-b
          border-slate-200 px-6 py-4">

          <div className="flex justify-between
            items-center gap-3">

            <h2 className="font-semibold text-lg">
              Dashboard
            </h2>

            <span className="rounded-full
              bg-teal-50 text-teal-700
              px-3 py-1 text-sm capitalize">

              {user.role}

            </span>

          </div>

        </header>

        <main className="p-4 md:p-8">

          {children}

        </main>

      </div>

    </div>
  )
}