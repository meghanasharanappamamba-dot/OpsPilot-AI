import { useState, useEffect } from 'react'

import {
  Ticket,
  Clock,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  Timer
} from 'lucide-react'

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer
} from 'recharts'

import StatCard from '../components/StatCard'

import { getDashboard } from
  '../services/analyticsService'

import type { DashboardData } from
  '../types/analytics'

import type { UserRole } from '../types/auth'


interface DashboardProps {
  token: string
  role: UserRole
}


export default function Dashboard({
  token,
  role
}: DashboardProps) {

  const [data, setData] =
    useState<DashboardData | null>(null)

  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)


  useEffect(() => {

    let active = true

    getDashboard(token)

      .then(result => {
        if (active) {
          setData(result)
        }
      })

      .catch(err => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load dashboard'
          )
        }
      })

    return () => {
      active = false
    }

  }, [token, refreshKey])


  function refreshDashboard() {

    setData(null)
    setError('')
    setRefreshKey(current => current + 1)

  }


  if (error) {

    return (

      <div role="alert"
        className="rounded-xl bg-red-50
          p-5 text-red-700">

        <p>{error}</p>

        <button
          onClick={refreshDashboard}
          className="mt-3 underline font-medium"
        >

          Try again

        </button>

      </div>
    )
  }


  if (!data) {

    return (

      <div className="flex items-center
        justify-center p-16 text-slate-500 gap-3">

        <RefreshCw className="animate-spin" />

        Loading dashboard...

      </div>
    )
  }


  const statusData = Object.entries(
    data.by_status
  ).map(([name, count]) => ({

    name: name.replaceAll('_', ' '),
    count

  }))


  const priorityData = Object.entries(
    data.by_priority
  ).map(([name, count]) => ({

    name,
    count

  }))


  const dashboardTitle = {
    admin: 'Organization overview',
    engineer: 'Engineer overview',
    employee: 'My incident overview'
  }[role]


  return (

    <div className="space-y-6">

      <div className="flex items-center
        justify-between flex-wrap gap-4">

        <div>

          <h1 className="text-2xl font-bold
            text-slate-900">

            {dashboardTitle}

          </h1>

          <p className="text-slate-500 mt-1">

            Incident status and SLA performance

          </p>

        </div>

        <button
          onClick={refreshDashboard}
          className="flex items-center gap-2
            rounded-lg border border-slate-200
            bg-white px-4 py-2 text-sm"
        >

          <RefreshCw size={16} />

          Refresh

        </button>

      </div>


      <div className="grid grid-cols-1
        sm:grid-cols-2 xl:grid-cols-4 gap-4">

        <StatCard
          title="Total incidents"
          value={data.total_incidents}
          icon={Ticket}
          color="text-blue-600"
        />

        <StatCard
          title="Active incidents"
          value={data.active_incidents}
          icon={Clock}
          color="text-amber-600"
        />

        <StatCard
          title="Completed"
          value={data.completed_incidents}
          icon={CheckCircle2}
          color="text-green-600"
        />

        <StatCard
          title="Overdue"
          value={data.overdue_incidents}
          icon={AlertTriangle}
          color="text-red-600"
        />

      </div>


      <div className="grid grid-cols-1
        xl:grid-cols-2 gap-6">

        <div className="rounded-xl border
          border-slate-200 bg-white p-5 min-w-0">

          <h2 className="font-semibold mb-5">
            Incidents by status
          </h2>

          <ResponsiveContainer
            width="100%"
            height={280}
          >

            <BarChart data={statusData}>

              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="name"
                tick={{ fontSize: 11 }}
              />

              <YAxis allowDecimals={false} />

              <Tooltip />

              <Bar
                dataKey="count"
                fill="#0d9488"
                radius={[5, 5, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </div>


        <div className="rounded-xl border
          border-slate-200 bg-white p-5 min-w-0">

          <h2 className="font-semibold mb-5">
            Incidents by priority
          </h2>

          <ResponsiveContainer
            width="100%"
            height={280}
          >

            <BarChart data={priorityData}>

              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis dataKey="name" />

              <YAxis allowDecimals={false} />

              <Tooltip />

              <Bar
                dataKey="count"
                fill="#475569"
                radius={[5, 5, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </div>

      </div>


      <div className="grid grid-cols-1
        md:grid-cols-3 gap-4">

        <div className="rounded-xl border
          border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            SLA compliance
          </p>

          <p className="text-3xl font-bold
            text-teal-700 mt-4">

            {data.sla_compliance_rate === null
              ? 'N/A'
              : `${data.sla_compliance_rate}%`
            }

          </p>

          <div className="mt-4 h-2 rounded-full
            bg-slate-100 overflow-hidden">

            <div
              className="h-full bg-teal-600"
              style={{
                width:
                  `${data.sla_compliance_rate ?? 0}%`
              }}
            />

          </div>

        </div>


        <StatCard
          title="Average resolution time"
          value={
            data.average_resolution_hours === null
              ? 'N/A'
              : `${data.average_resolution_hours} hrs`
          }
          icon={Timer}
          color="text-teal-600"
        />

        <StatCard
          title="Due soon"
          value={data.due_soon_incidents}
          icon={AlertTriangle}
          color="text-amber-600"
        />

      </div>


      <div className="rounded-xl border
        border-slate-200 bg-white p-5">

        <h2 className="font-semibold mb-5">
          Incidents by category
        </h2>

        {data.by_category.length === 0 ? (

          <p className="text-sm text-slate-500">
            No incidents recorded yet.
          </p>

        ) : (

          <div className="space-y-4">

            {data.by_category.map(category => (

              <div key={category.category}>

                <div className="flex justify-between
                  text-sm mb-2">

                  <span>{category.category}</span>

                  <span className="font-medium">
                    {category.count}
                  </span>

                </div>

                <div className="h-2 rounded-full
                  bg-slate-100 overflow-hidden">

                  <div
                    className="h-full bg-teal-600"
                    style={{
                      width: `${
                        data.total_incidents > 0
                          ? category.count /
                            data.total_incidents * 100
                          : 0
                      }%`
                    }}
                  />

                </div>

              </div>

            ))}

          </div>

        )}

      </div>

    </div>
  )
}