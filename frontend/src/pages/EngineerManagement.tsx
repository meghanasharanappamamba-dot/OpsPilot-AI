import { useState, useEffect } from 'react'

import type { FormEvent } from 'react'

import {
  Users,
  UserPlus,
  Ticket,
  X,
  RefreshCw
} from 'lucide-react'

import StatCard from '../components/StatCard'

import {
  createEngineer,
  getEngineerWorkload
} from '../services/engineerService'

import type {
  EngineerCreate,
  EngineerWorkload
} from '../types/auth'


export default function EngineerManagement({
  token
}: {
  token: string
}) {

  const [engineers, setEngineers] =
    useState<EngineerWorkload[] | null>(null)

  const [showForm, setShowForm] = useState(false)

  const [loading, setLoading] = useState(false)

  const [listError, setListError] = useState('')
  const [formError, setFormError] = useState('')
  const [success, setSuccess] = useState('')

  const [refreshKey, setRefreshKey] = useState(0)

  const [form, setForm] =
    useState<EngineerCreate>({

      name: '',
      email: '',
      password: ''

    })


  useEffect(() => {

    let active = true

    getEngineerWorkload(token)

      .then(data => {

        if (active) {

          setEngineers(data)
          setListError('')

        }

      })

      .catch(err => {

        if (active) {

          setListError(
            err instanceof Error
              ? err.message
              : 'Unable to load engineers'
          )

        }

      })

    return () => {
      active = false
    }

  }, [token, refreshKey])


  function refreshEngineers() {

    setEngineers(null)
    setListError('')
    setRefreshKey(current => current + 1)

  }


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault()

    setLoading(true)
    setFormError('')
    setSuccess('')

    try {

      await createEngineer(form, token)

      setSuccess(
        'Engineer account created successfully'
      )

      setForm({
        name: '',
        email: '',
        password: ''
      })

      setShowForm(false)

      refreshEngineers()

    } catch (err) {

      setFormError(
        err instanceof Error
          ? err.message
          : 'Unable to create engineer'
      )

    } finally {

      setLoading(false)

    }

  }


  function cancelForm() {

    setShowForm(false)

    setForm({
      name: '',
      email: '',
      password: ''
    })

    setFormError('')

  }


  const totalWorkload = engineers?.reduce(
    (sum, engineer) =>
      sum + engineer.active_incidents,
    0
  )


  const inputClass =
    'w-full rounded-lg border border-slate-300 p-3'


  function getWorkloadLabel(count: number) {

    if (count === 0) {
      return {
        label: 'No active incidents',
        style: 'bg-green-100 text-green-700'
      }
    }

    if (count < 4) {
      return {
        label: 'Moderate',
        style: 'bg-blue-100 text-blue-700'
      }
    }

    return {
      label: 'High',
      style: 'bg-orange-100 text-orange-700'
    }

  }


  return (

    <div className="space-y-6">

      <div className="flex items-center
        justify-between flex-wrap gap-4">

        <div>

          <h1 className="text-2xl font-bold">
            Engineers
          </h1>

          <p className="text-slate-500">
            Manage engineers and monitor workloads
          </p>

        </div>

        <div className="flex gap-3">

          <button
            onClick={refreshEngineers}
            className="flex items-center gap-2
              border border-slate-200 rounded-lg
              bg-white px-4 py-3"
          >

            <RefreshCw size={18} />
            Refresh

          </button>

          <button
            onClick={() => {

              setShowForm(true)
              setSuccess('')

            }}
            disabled={showForm}
            className="flex items-center gap-2
              rounded-lg bg-teal-600
              text-white px-4 py-3
              hover:bg-teal-700 disabled:opacity-50"
          >

            <UserPlus size={18} />
            Add engineer

          </button>

        </div>

      </div>


      {success && (

        <div
          role="status"
          className="rounded-lg bg-green-50
            text-green-700 p-4"
        >

          {success}

        </div>

      )}


      <div className="grid sm:grid-cols-2 gap-4">

        <StatCard
          title="Active engineers"
          value={engineers?.length ?? '—'}
          icon={Users}
          color="text-teal-600"
        />

        <StatCard
          title="Assigned active incidents"
          value={totalWorkload ?? '—'}
          icon={Ticket}
          color="text-blue-600"
        />

      </div>


      {showForm && (

        <div className="rounded-xl border
          border-slate-200 bg-white p-6">

          <div className="flex justify-between
            items-center mb-6">

            <h2 className="text-lg font-semibold">
              Create engineer account
            </h2>

            <button
              aria-label="Close form"
              disabled={loading}
              onClick={cancelForm}
            >
              <X size={20} />
            </button>

          </div>


          <form
            onSubmit={handleSubmit}
            className="space-y-5"
          >

            <div>

              <label
                htmlFor="engineer-name"
                className="block font-medium mb-2"
              >
                Full name
              </label>

              <input
                id="engineer-name"
                required
                minLength={2}
                maxLength={100}
                value={form.name}
                onChange={e => setForm({
                  ...form,
                  name: e.target.value
                })}
                placeholder="Enter engineer name"
                className={inputClass}
              />

            </div>


            <div>

              <label
                htmlFor="engineer-email"
                className="block font-medium mb-2"
              >
                Email address
              </label>

              <input
                id="engineer-email"
                type="email"
                required
                value={form.email}
                onChange={e => setForm({
                  ...form,
                  email: e.target.value
                })}
                placeholder="engineer@example.com"
                className={inputClass}
              />

            </div>


            <div>

              <label
                htmlFor="engineer-password"
                className="block font-medium mb-2"
              >
                Password
              </label>

              <input
                id="engineer-password"
                type="password"
                autoComplete="new-password"
                required
                minLength={12}
                maxLength={128}
                value={form.password}
                onChange={e => setForm({
                  ...form,
                  password: e.target.value
                })}
                placeholder="At least 12 characters"
                className={inputClass}
              />

            </div>


            {formError && (

              <p
                role="alert"
                className="text-red-600 text-sm"
              >
                {formError}
              </p>

            )}


            <div className="flex gap-3">

              <button
                type="submit"
                disabled={loading}
                className="rounded-lg bg-teal-600
                  text-white px-5 py-3
                  disabled:opacity-50"
              >

                {loading
                  ? 'Creating...'
                  : 'Create engineer'}

              </button>

              <button
                type="button"
                disabled={loading}
                onClick={cancelForm}
                className="rounded-lg border
                  border-slate-300 px-5 py-3"
              >

                Cancel

              </button>

            </div>

          </form>

        </div>

      )}


      <div className="rounded-xl border
        border-slate-200 bg-white overflow-x-auto">

        <h2 className="font-semibold p-5">
          Engineer workload
        </h2>

        {listError ? (

          <p role="alert"
            className="text-red-600 p-5">
            {listError}
          </p>

        ) : engineers === null ? (

          <p className="text-slate-500 p-5">
            Loading engineers...
          </p>

        ) : (

          <table className="w-full text-sm
            text-left whitespace-nowrap">

            <thead className="bg-slate-50
              text-slate-600">

              <tr>

                <th className="p-4">ID</th>
                <th className="p-4">Engineer</th>
                <th className="p-4">Email</th>
                <th className="p-4">Active incidents</th>
                <th className="p-4">Workload</th>

              </tr>

            </thead>

            <tbody>

              {engineers.map(engineer => {

                const workload = getWorkloadLabel(
                  engineer.active_incidents
                )

                return (

                  <tr
                    key={engineer.engineer_id}
                    className="border-t
                      border-slate-100
                      hover:bg-slate-50"
                  >

                    <td className="p-4">

                      {engineer.engineer_id}

                    </td>

                    <td className="p-4 font-medium">

                      {engineer.name}

                    </td>

                    <td className="p-4 text-slate-600">

                      {engineer.email}

                    </td>

                    <td className="p-4">

                      {engineer.active_incidents}

                    </td>

                    <td className="p-4">

                      <span
                        className={`rounded-full
                          px-3 py-1 text-xs
                          font-medium ${workload.style}`}
                      >

                        {workload.label}

                      </span>

                    </td>

                  </tr>

                )

              })}


              {engineers.length === 0 && (

                <tr>

                  <td
                    colSpan={5}
                    className="p-10 text-center
                      text-slate-500"
                  >

                    No active engineers found.

                  </td>

                </tr>

              )}

            </tbody>

          </table>

        )}

      </div>

    </div>

  )
}