import { useState, useEffect } from 'react'

import {
  UserPlus,
  Play,
  CheckCircle2,
  CheckCheck
} from 'lucide-react'

import {
  getEngineers,
  assignIncident,
  updateIncidentStatus
} from '../services/incidentService'

import type { User } from '../types/auth'

import type { Incident } from '../types/incidents'

import EngineerRecommendations from
  './EngineerRecommendations'


interface IncidentActionsProps {

  incident: Incident
  user: User
  token: string
  onUpdated: (incident: Incident) => void

}


export default function IncidentActions({
  incident,
  user,
  token,
  onUpdated
}: IncidentActionsProps) {

  const [engineers, setEngineers] =
    useState<User[]>([])

  const [engineerId, setEngineerId] =
    useState('')

  const [resolution, setResolution] =
    useState('')

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState('')

  const [success, setSuccess] =
    useState('')


  const isAdmin = user.role === 'admin'

  const isAssignedEngineer =
    user.role === 'engineer' &&
    incident.assigned_to === user.id

  const isReporter =
    incident.reported_by === user.id


  const canAssign =
    isAdmin &&
    (
      incident.status === 'open' ||
      incident.status === 'assigned'
    )


  const canStart =
    (isAdmin || isAssignedEngineer) &&
    incident.status === 'assigned'


  const canResolve =
    (isAdmin || isAssignedEngineer) &&
    incident.status === 'in_progress'


  const canClose =
    (isAdmin || isReporter) &&
    incident.status === 'resolved'


  useEffect(() => {

    if (!canAssign) return

    let active = true

    getEngineers(token)

      .then(data => {

        if (active) {
          setEngineers(data)
        }

      })

      .catch(err => {

        if (active) {

          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load engineers'
          )

        }

      })

    return () => {
      active = false
    }

  }, [token, canAssign])


  async function handleAssignment() {

    if (!engineerId) {

      setError('Please select an engineer')
      return

    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {

      const updated = await assignIncident(
        incident.id,
        Number(engineerId),
        token
      )

      setSuccess(
        'Incident assigned successfully'
      )

      setEngineerId('')

      onUpdated(updated)

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : 'Assignment failed'
      )

    } finally {

      setLoading(false)

    }

  }


  async function handleStatus(
    status: 'in_progress' | 'resolved' | 'closed'
  ) {

    if (
      status === 'resolved' &&
      resolution.trim().length < 10
    ) {

      setError(
        'Provide resolution notes of at least 10 characters'
      )

      return
    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {

      const updated = await updateIncidentStatus(
        incident.id,
        status,
        token,
        status === 'resolved'
          ? resolution.trim()
          : undefined
      )

      setSuccess(
        'Incident status updated successfully'
      )

      setResolution('')

      onUpdated(updated)

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : 'Status update failed'
      )

    } finally {

      setLoading(false)

    }

  }


  if (
    !canAssign &&
    !canStart &&
    !canResolve &&
    !canClose &&
    !success
  ) {

    return null

  }


  return (

    <div className="rounded-xl border
      border-slate-200 bg-white p-6 space-y-5">

      <h2 className="font-semibold text-lg">

        Incident actions

      </h2>


      {error && (

        <div
          role="alert"
          className="rounded-lg bg-red-50
            text-red-700 p-3 text-sm"
        >

          {error}

        </div>

      )}


      {success && (

        <div
          role="status"
          className="rounded-lg bg-green-50
            text-green-700 p-3 text-sm"
        >

          {success}

        </div>

      )}


      {canAssign && (

        <div className="space-y-3">

            <EngineerRecommendations

  key={`recommend-${incident.id}-${incident.assigned_to}`}

  incidentId={incident.id}

  token={token}

  selectedEngineerId={engineerId}

  disabled={loading}

  onSelect={id => setEngineerId(String(id))}

/>

          <h3 className="font-medium">

            Assign engineer

          </h3>

          <select
            aria-label="Select engineer"
            value={engineerId}
            onChange={e =>
              setEngineerId(e.target.value)
            }
            className="w-full rounded-lg border
              border-slate-300 bg-white p-3"
          >

            <option value="">

              Select an engineer

            </option>

            {engineers.map(engineer => (

              <option
                key={engineer.id}
                value={engineer.id}
              >

                {engineer.name} ({engineer.email})

              </option>

            ))}

          </select>


          <button
            onClick={handleAssignment}
            disabled={loading || !engineerId}
            className="flex items-center gap-2
              rounded-lg bg-teal-600
              hover:bg-teal-700 text-white
              px-5 py-3 disabled:opacity-50"
          >

            <UserPlus size={18} />

            {loading
              ? 'Processing...'
              : 'Assign incident'}

          </button>

        </div>

      )}


      {canStart && (

        <div className="space-y-3">

          <p className="text-sm text-slate-500">

            Begin investigating the assigned incident.

          </p>

          <button
            disabled={loading}
            onClick={() =>
              handleStatus('in_progress')
            }
            className="flex items-center gap-2
              rounded-lg bg-blue-600
              hover:bg-blue-700 text-white
              px-5 py-3 disabled:opacity-50"
          >

            <Play size={18} />

            Start investigation

          </button>

        </div>

      )}


      {canResolve && (

        <div className="space-y-3">

          <label
            htmlFor="resolution"
            className="font-medium"
          >

            Resolution notes

          </label>

          <textarea
            id="resolution"
            rows={5}
            maxLength={5000}
            value={resolution}
            onChange={e =>
              setResolution(e.target.value)
            }
            placeholder="Describe the root cause and the steps taken to resolve the incident."
            className="w-full rounded-lg border
              border-slate-300 p-3"
          />

          <button
            disabled={
              loading ||
              resolution.trim().length < 10
            }
            onClick={() =>
              handleStatus('resolved')
            }
            className="flex items-center gap-2
              rounded-lg bg-green-600
              hover:bg-green-700 text-white
              px-5 py-3 disabled:opacity-50"
          >

            <CheckCircle2 size={18} />

            Mark as resolved

          </button>

        </div>

      )}


      {canClose && (

        <div className="space-y-3">

          <p className="text-sm text-slate-500">

            Confirm that the issue has been resolved
            before closing this incident.

          </p>

          <button
            disabled={loading}
            onClick={() =>
              handleStatus('closed')
            }
            className="flex items-center gap-2
              rounded-lg bg-slate-800
              hover:bg-slate-900 text-white
              px-5 py-3 disabled:opacity-50"
          >

            <CheckCheck size={18} />

            Confirm and close incident

          </button>

        </div>

      )}

    </div>

  )
}