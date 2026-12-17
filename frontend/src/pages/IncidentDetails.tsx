import { useEffect, useState } from 'react'

import { Link, useParams } from
  'react-router-dom'

import {
  getIncident,
  getIncidentUpdates
} from '../services/incidentService'

import {
  PriorityBadge,
  StatusBadge
} from '../components/IncidentBadges'

import type {
  Incident,
  IncidentUpdate
} from '../types/incidents'
import IncidentActions from '../components/IncidentActions'

import type { User } from '../types/auth'

import ResolutionAssistant from
  '../components/ResolutionAssistant'


export default function IncidentDetails({
  token,
  user
}: {
  token: string
  user: User
}) {

  const { id } = useParams()

  const [incident, setIncident] =
    useState<Incident | null>(null)

  const [updates, setUpdates] =
    useState<IncidentUpdate[]>([])

  const [error, setError] = useState('')

  const [refreshKey, setRefreshKey] = useState(0)


  useEffect(() => {

    let active = true

    Promise.all([

      getIncident(Number(id), token),

      getIncidentUpdates(Number(id), token)

    ])

      .then(([incidentData, updateData]) => {

        if (active) {

          setIncident(incidentData)
          setUpdates(updateData)
          setError('')

        }

      })

      .catch(err => {

        if (active) {

          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load incident'
          )

        }

      })

    return () => {
      active = false
    }

  }, [id, token, refreshKey])

  function handleIncidentUpdated(
  updatedIncident: Incident
) {

  setIncident(updatedIncident)

  setRefreshKey(current => current + 1)

}


  if (error) {

    return (
      <p role="alert" className="text-red-600">
        {error}
      </p>
    )
  }


  if (!incident || incident.id !== Number(id)) {

    return (
      <p>Loading incident...</p>
    )
  }

  const canViewRecommendations =

  (
    user.role === 'admin' ||

    (
      user.role === 'engineer' &&
      incident.assigned_to === user.id
    )
  )

  &&

  (
    incident.status !== 'resolved' &&
    incident.status !== 'closed'
  )


  return (

    <div className="space-y-6">

      <Link
        to="/incidents"
        className="text-sm text-teal-700"
      >

        Back to incidents

      </Link>


      <div className="bg-white border
        border-slate-200 rounded-xl p-6">

        <p className="text-sm text-slate-500">

          INC-{String(incident.id).padStart(3, '0')}

        </p>

        <h1 className="text-2xl font-bold mt-2">

          {incident.title}

        </h1>


        <div className="flex gap-3 mt-4">

          <PriorityBadge priority={incident.priority} />

          <StatusBadge status={incident.status} />

        </div>


        <h2 className="font-semibold mt-8 mb-2">

          Description

        </h2>

        <p className="text-slate-600 whitespace-pre-wrap">

          {incident.description}

        </p>


        {incident.resolution && (

          <div className="mt-6 rounded-lg
            bg-green-50 p-4">

            <h2 className="text-green-800
              font-semibold mb-2">

              Resolution

            </h2>

            <p className="text-slate-700
              whitespace-pre-wrap">

              {incident.resolution}

            </p>

          </div>

        )}

      </div>

      <IncidentActions
      key={incident.id}
      incident={incident}
      user={user}
      token={token}
      onUpdated={handleIncidentUpdated}
      />

      {canViewRecommendations && (

  <ResolutionAssistant

    key={`resolution-${incident.id}`}

    incidentId={incident.id}

    token={token}

  />

)}


      <div className="grid md:grid-cols-2 gap-6">

        <div className="rounded-xl border
          border-slate-200 bg-white p-6">

          <h2 className="font-semibold mb-5">

            Incident information

          </h2>

          <div className="space-y-4 text-sm">

            <p>
              Reporter ID: {incident.reported_by}
            </p>

            <p>
              Assigned engineer: {
                incident.assigned_to ?? 'Unassigned'
              }
            </p>

            <p>
              Created: {
                new Date(
                  incident.created_at
                ).toLocaleString()
              }
            </p>

            <p>
              SLA deadline: {
                incident.deadline
                  ? new Date(
                    incident.deadline
                  ).toLocaleString()
                  : 'N/A'
              }
            </p>

            <p>
              Resolved: {
                incident.resolved_at
                  ? new Date(
                    incident.resolved_at
                  ).toLocaleString()
                  : 'Not resolved'
              }
            </p>

          </div>

        </div>


        <div className="rounded-xl border
          border-slate-200 bg-white p-6">

          <h2 className="font-semibold mb-5">

            Activity history

          </h2>


          {updates.length === 0 && (

            <p className="text-slate-500 text-sm">
              No activity recorded.
            </p>

          )}


          {updates.map(update => (

            <div
              key={update.id}
              className="border-l-2
                border-teal-500 pl-4 pb-6"
            >

              <p className="font-medium capitalize">

                {update.action.replaceAll('_', ' ')}

              </p>

              <p className="text-sm text-slate-600 mt-1">

                {update.message}

              </p>

              <p className="text-xs text-slate-400 mt-2">

                {new Date(
                  update.created_at
                ).toLocaleString()}

              </p>

            </div>

          ))}

        </div>

      </div>

    </div>

  )
}