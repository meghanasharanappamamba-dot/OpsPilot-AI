import { useState, useEffect } from 'react'

import { Link } from 'react-router-dom'

import {
  AlertTriangle,
  Clock,
  CheckCircle2,
  Timer,
  RefreshCw,
  ChevronLeft,
  ChevronRight
} from 'lucide-react'

import StatCard from '../components/StatCard'

import {
  PriorityBadge,
  StatusBadge
} from '../components/IncidentBadges'

import {
  getDashboard,
  getSlaIncidents
} from '../services/analyticsService'

import type { DashboardData } from
  '../types/analytics'

import type { Incident } from
  '../types/incidents'


const PAGE_SIZE = 10


export default function SLAMonitoring({
  token
}: {
  token: string
}) {

  const [dashboard, setDashboard] =
    useState<DashboardData | null>(null)

  const [incidents, setIncidents] =
    useState<Incident[] | null>(null)

  const [mode, setMode] =
    useState<'overdue' | 'due-soon'>('overdue')

  const [page, setPage] = useState(0)

  const [error, setError] = useState('')

  const [refreshKey, setRefreshKey] =
    useState(0)

  const [checkedAt, setCheckedAt] =
    useState<number | null>(null)


  useEffect(() => {

    let active = true

    Promise.all([

      getDashboard(token),

      getSlaIncidents(
        token,
        mode,
        page * PAGE_SIZE,
        PAGE_SIZE + 1
      )

    ])

      .then(([stats, records]) => {

        if (active) {

          setDashboard(stats)
          setIncidents(records)
          setCheckedAt(Date.now())
          setError('')

        }

      })

      .catch(err => {

        if (active) {

          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load SLA data'
          )

        }

      })

    return () => {
      active = false
    }

  }, [token, mode, page, refreshKey])


  function refreshData() {

    setDashboard(null)
    setIncidents(null)
    setError('')
    setPage(0)

    setRefreshKey(current => current + 1)

  }


  function changeMode(
    newMode: 'overdue' | 'due-soon'
  ) {

    if (mode === newMode) return

    setMode(newMode)
    setPage(0)
    setIncidents(null)
    setError('')

  }


  function getTimeRemaining(
    deadline: string | null
  ) {

    if (!deadline || checkedAt === null) {
      return 'N/A'
    }

    const difference =
      new Date(deadline).getTime() - checkedAt

    const totalMinutes = Math.floor(
      Math.abs(difference) / 60000
    )

    const days = Math.floor(
      totalMinutes / 1440
    )

    const hours = Math.floor(
      (totalMinutes % 1440) / 60
    )

    const minutes = totalMinutes % 60

    const duration = [
      days > 0 ? `${days}d` : '',
      hours > 0 ? `${hours}h` : '',
      `${minutes}m`
    ].filter(Boolean).join(' ')

    return difference < 0
      ? `${duration} overdue`
      : `${duration} remaining`

  }


  return (

    <div className="space-y-6">

      <div className="flex items-center
        justify-between flex-wrap gap-4">

        <div>

          <h1 className="text-2xl font-bold">
            SLA Monitoring
          </h1>

          <p className="text-slate-500 mt-1">
            Track incident deadlines and
            resolution performance
          </p>

          {checkedAt !== null && (

            <p className="text-xs text-slate-400 mt-2">

              Last updated: {
                new Date(checkedAt).toLocaleTimeString()
              }

            </p>

          )}

        </div>

        <button
          onClick={refreshData}
          className="flex items-center gap-2
            rounded-lg border border-slate-200
            bg-white px-4 py-3"
        >

          <RefreshCw size={18} />

          Refresh

        </button>

      </div>


      <div className="grid sm:grid-cols-2
        xl:grid-cols-4 gap-4">

        <StatCard
          title="Overdue incidents"
          value={dashboard?.overdue_incidents ?? '—'}
          icon={AlertTriangle}
          color="text-red-600"
        />

        <StatCard
          title="Due within 4 hours"
          value={dashboard?.due_soon_incidents ?? '—'}
          icon={Clock}
          color="text-amber-600"
        />

        <StatCard
          title="SLA compliance"
          value={
            dashboard?.sla_compliance_rate == null
              ? 'N/A'
              : `${dashboard.sla_compliance_rate}%`
          }
          icon={CheckCircle2}
          color="text-green-600"
        />

        <StatCard
          title="Average resolution time"
          value={
            dashboard?.average_resolution_hours == null
              ? 'N/A'
              : `${dashboard.average_resolution_hours} hrs`
          }
          icon={Timer}
          color="text-teal-600"
        />

      </div>


      <div className="rounded-xl border
        border-slate-200 bg-white p-6">

        <h2 className="font-semibold mb-5">
          SLA resolution performance
        </h2>

        <div className="grid sm:grid-cols-2 gap-4">

          <div className="bg-green-50
            rounded-lg p-5">

            <p className="text-sm text-green-700">
              Resolved within SLA
            </p>

            <p className="mt-3 text-3xl
              font-bold text-green-800">

              {dashboard?.resolved_within_sla ?? '—'}

            </p>

          </div>

          <div className="bg-red-50
            rounded-lg p-5">

            <p className="text-sm text-red-700">
              Resolved after SLA
            </p>

            <p className="mt-3 text-3xl
              font-bold text-red-800">

              {dashboard?.resolved_after_sla ?? '—'}

            </p>

          </div>

        </div>

      </div>


      <div className="rounded-xl border
        border-slate-200 bg-white">

        <div className="flex gap-3 flex-wrap
          p-5 border-b border-slate-200">

          <button
            onClick={() => changeMode('overdue')}
            className={`rounded-lg px-4 py-2
              text-sm font-medium ${
                mode === 'overdue'
                  ? 'bg-teal-600 text-white'
                  : 'bg-slate-100 text-slate-600'
              }`}
          >

            Overdue incidents

          </button>

          <button
            onClick={() => changeMode('due-soon')}
            className={`rounded-lg px-4 py-2
              text-sm font-medium ${
                mode === 'due-soon'
                  ? 'bg-teal-600 text-white'
                  : 'bg-slate-100 text-slate-600'
              }`}
          >

            Due soon

          </button>

        </div>


        {error ? (

          <div role="alert"
            className="p-5 text-red-600">
            {error}
          </div>

        ) : incidents === null ? (

          <p className="p-10 text-center
            text-slate-500">

            Loading SLA data...

          </p>

        ) : (

          <div className="overflow-x-auto">

            <table className="w-full text-sm
              text-left whitespace-nowrap">

              <thead className="bg-slate-50
                text-slate-600">

                <tr>

                  <th className="p-4">Incident</th>
                  <th className="p-4">Priority</th>
                  <th className="p-4">Status</th>
                  <th className="p-4">Deadline</th>
                  <th className="p-4">SLA condition</th>

                </tr>

              </thead>

              <tbody>

                {incidents.slice(0, PAGE_SIZE).map(
                  incident => (

                    <tr
                      key={incident.id}
                      className="border-t
                        border-slate-100
                        hover:bg-slate-50"
                    >

                      <td className="p-4">

                        <Link
                          to={`/incidents/${incident.id}`}
                          className="font-medium
                            text-teal-700 hover:underline"
                        >

                          {incident.title}

                        </Link>

                        <p className="text-xs
                          text-slate-500 mt-1">

                          INC-{
                            String(incident.id)
                              .padStart(3, '0')
                          }

                        </p>

                      </td>

                      <td className="p-4">

                        <PriorityBadge
                          priority={incident.priority}
                        />

                      </td>

                      <td className="p-4">

                        <StatusBadge
                          status={incident.status}
                        />

                      </td>

                      <td className="p-4">

                        {incident.deadline

                          ? new Date(
                            incident.deadline
                          ).toLocaleString()

                          : 'N/A'}

                      </td>

                      <td className={`p-4 font-medium ${
                        incident.deadline &&
                        checkedAt !== null &&
                        new Date(
                          incident.deadline
                        ).getTime() < checkedAt
                          ? 'text-red-600'
                          : 'text-amber-600'
                      }`}>

                        {getTimeRemaining(
                          incident.deadline
                        )}

                      </td>

                    </tr>

                  )
                )}


                {incidents.length === 0 && (

                  <tr>

                    <td
                      colSpan={5}
                      className="p-12 text-center
                        text-slate-500"
                    >

                      <CheckCircle2
                        size={40}
                        className="mx-auto mb-3
                          text-green-500"
                      />

                      {mode === 'overdue'
                        ? 'No overdue incidents found.'
                        : 'No incidents due soon.'}

                    </td>

                  </tr>

                )}

              </tbody>

            </table>


            <div className="flex items-center
              justify-end gap-3 border-t
              border-slate-200 p-4">

              <button
                aria-label="Previous page"
                disabled={page === 0}
                onClick={() => {

                  setIncidents(null)
                  setPage(p => p - 1)

                }}
                className="rounded border p-2
                  disabled:opacity-30"
              >

                <ChevronLeft size={18} />

              </button>

              <span>Page {page + 1}</span>

              <button
                aria-label="Next page"
                disabled={incidents.length <= PAGE_SIZE}
                onClick={() => {

                  setIncidents(null)
                  setPage(p => p + 1)

                }}
                className="rounded border p-2
                  disabled:opacity-30"
              >

                <ChevronRight size={18} />

              </button>

            </div>

          </div>

        )}

      </div>

    </div>

  )
}