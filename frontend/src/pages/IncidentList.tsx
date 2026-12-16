import { useEffect, useState } from 'react'

import { Link } from 'react-router-dom'

import {
  Plus,
  Search,
  ChevronLeft,
  ChevronRight
} from 'lucide-react'

import { getIncidents } from
  '../services/incidentService'

import {
  PriorityBadge,
  StatusBadge
} from '../components/IncidentBadges'

import type { Incident } from
  '../types/incidents'


const PAGE_SIZE = 10


export default function IncidentList({
  token
}: {
  token: string
}) {

  const [incidents, setIncidents] =
    useState<Incident[] | null>(null)

  const [search, setSearch] = useState('')
  const [priority, setPriority] = useState('')
  const [status, setStatus] = useState('')

  const [page, setPage] = useState(0)

  const [error, setError] = useState('')


  useEffect(() => {

    let active = true

    getIncidents(
      token,
      page * PAGE_SIZE,
      PAGE_SIZE + 1,
      search,
      status,
      priority
    )

      .then(data => {

        if (active) {
          setIncidents(data)
          setError('')
        }

      })

      .catch(err => {

        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load incidents'
          )
        }

      })

    return () => {
      active = false
    }

  }, [token, page, search, status, priority])


  function resetPage() {
    setPage(0)
    setIncidents(null)
    setError('')
  }


  return (

    <div className="space-y-6">

      <div className="flex justify-between
        items-center flex-wrap gap-4">

        <div>

          <h1 className="text-2xl font-bold">
            Incidents
          </h1>

          <p className="text-slate-500">
            Report, view and track incidents
          </p>

        </div>

        <Link
          to="/incidents/new"
          className="flex items-center gap-2
            rounded-lg bg-teal-600 text-white
            px-4 py-3 hover:bg-teal-700"
        >

          <Plus size={18} />

          Report incident

        </Link>

      </div>


      <div className="flex flex-wrap gap-3">

        <div className="relative flex-1 min-w-48">

          <Search
            size={18}
            className="absolute left-3 top-3
              text-slate-400"
          />

          <input
            aria-label="Search incidents"
            placeholder="Search incidents..."
            value={search}
            onChange={e => {

              setSearch(e.target.value)

              resetPage()

            }}
            className="w-full border border-slate-200
              rounded-lg bg-white py-2.5 pl-10 pr-3"
          />

        </div>


        <select
          aria-label="Filter by priority"
          value={priority}
          onChange={e => {

            setPriority(e.target.value)

            resetPage()

          }}
          className="border border-slate-200
            rounded-lg bg-white px-3 py-2"
        >

          <option value="">All priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>

        </select>


        <select
          aria-label="Filter by status"
          value={status}
          onChange={e => {

            setStatus(e.target.value)

            resetPage()

          }}
          className="border border-slate-200
            rounded-lg bg-white px-3 py-2"
        >

          <option value="">All statuses</option>
          <option value="open">Open</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>

        </select>

      </div>


      {error ? (

        <p role="alert" className="text-red-600">
          {error}
        </p>

      ) : !incidents ? (

        <p className="text-slate-500">
          Loading incidents...
        </p>

      ) : (

        <div className="overflow-x-auto rounded-xl
          border border-slate-200 bg-white">

          <table className="w-full text-sm
            text-left whitespace-nowrap">

            <thead className="bg-slate-50
              text-slate-600">

              <tr>

                <th className="p-4">ID</th>
                <th className="p-4">Incident</th>
                <th className="p-4">Priority</th>
                <th className="p-4">Status</th>
                <th className="p-4">Created</th>

              </tr>

            </thead>

            <tbody>

              {incidents.slice(0, PAGE_SIZE).map(
                incident => (

                  <tr
                    key={incident.id}
                    className="border-t border-slate-100
                      hover:bg-slate-50"
                  >

                    <td className="p-4 text-slate-500">

                      INC-{String(incident.id).padStart(3, '0')}

                    </td>

                    <td className="p-4">

                      <Link
                        to={`/incidents/${incident.id}`}
                        className="font-medium
                          text-teal-700 hover:underline"
                      >

                        {incident.title}

                      </Link>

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

                      {new Date(
                        incident.created_at
                      ).toLocaleDateString()}

                    </td>

                  </tr>

                )
              )}

              {incidents.length === 0 && (

                <tr>

                  <td
                    colSpan={5}
                    className="text-center p-10
                      text-slate-500"
                  >

                    No matching incidents found.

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
  )
}