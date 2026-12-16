import { useState, useEffect } from 'react'

import type { FormEvent } from 'react'

import { Link, useNavigate } from
  'react-router-dom'

import {
  createIncident,
  getCategories
} from '../services/incidentService'

import type {
  Category,
  IncidentCreate,
  ImpactLevel
} from '../types/incidents'


export default function ReportIncident({
  token
}: {
  token: string
}) {

  const navigate = useNavigate()

  const [categories, setCategories] =
    useState<Category[]>([])

  const [loading, setLoading] = useState(false)

  const [error, setError] = useState('')

  const [form, setForm] = useState<IncidentCreate>({

    title: '',
    description: '',
    category_id: null,
    impact: 'medium',
    urgency: 'medium'

  })


  useEffect(() => {

    let active = true

    getCategories(token)

      .then(data => {
        if (active) setCategories(data)
      })

      .catch(() => {

        if (active) {
          setError('Unable to load categories')
        }

      })

    return () => {
      active = false
    }

  }, [token])


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault()

    setLoading(true)
    setError('')

    try {

      const incident = await createIncident(
        form,
        token
      )

      navigate(`/incidents/${incident.id}`)

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : 'Unable to create incident'
      )

    } finally {

      setLoading(false)

    }
  }


  const fieldClass =
    'w-full rounded-lg border border-slate-300 p-3 bg-white'


  return (

    <div className="max-w-3xl mx-auto">

      <Link
        to="/incidents"
        className="text-teal-700 text-sm"
      >

        Back to incidents

      </Link>

      <h1 className="text-2xl font-bold mt-4 mb-6">

        Report an incident

      </h1>


      <form
        onSubmit={handleSubmit}
        className="rounded-xl bg-white border
          border-slate-200 p-6 space-y-6"
      >

        <div>

          <label className="block font-medium mb-2">

            Incident title

          </label>

          <input
            required
            minLength={5}
            maxLength={200}
            value={form.title}
            onChange={e => setForm({
              ...form,
              title: e.target.value
            })}
            placeholder="Example: Payment service unavailable"
            className={fieldClass}
          />

        </div>


        <div>

          <label className="block font-medium mb-2">

            Description

          </label>

          <textarea
            required
            minLength={10}
            maxLength={5000}
            rows={5}
            value={form.description}
            onChange={e => setForm({
              ...form,
              description: e.target.value
            })}
            placeholder="Describe the issue and how it affects you"
            className={fieldClass}
          />

        </div>


        <div>

          <label className="block font-medium mb-2">

            Category

          </label>

          <select
            value={form.category_id ?? ''}
            onChange={e => setForm({
              ...form,
              category_id: e.target.value
                ? Number(e.target.value)
                : null
            })}
            className={fieldClass}
          >

            <option value="">Not sure</option>

            {categories.map(category => (

              <option
                key={category.id}
                value={category.id}
              >

                {category.name}

              </option>

            ))}

          </select>

        </div>


        <div className="grid sm:grid-cols-2 gap-4">

          <div>

            <label className="block font-medium mb-2">

              Business impact

            </label>

            <select
              value={form.impact}
              onChange={e => setForm({
                ...form,
                impact: e.target.value as ImpactLevel
              })}
              className={fieldClass}
            >

              <option value="low">
                Low — Individual affected
              </option>

              <option value="medium">
                Medium — Multiple users affected
              </option>

              <option value="high">
                High — Major service affected
              </option>

            </select>

          </div>


          <div>

            <label className="block font-medium mb-2">

              Urgency

            </label>

            <select
              value={form.urgency}
              onChange={e => setForm({
                ...form,
                urgency: e.target.value as ImpactLevel
              })}
              className={fieldClass}
            >

              <option value="low">Low</option>

              <option value="medium">Medium</option>

              <option value="high">High</option>

            </select>

          </div>

        </div>


        <p className="rounded-lg bg-teal-50
          text-teal-800 p-4 text-sm">

          Priority and resolution deadline will be
          calculated automatically based on impact
          and urgency.

        </p>


        {error && (

          <p
            role="alert"
            className="text-red-600 text-sm"
          >

            {error}

          </p>

        )}


        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-teal-600
            hover:bg-teal-700 text-white
            px-6 py-3 font-medium
            disabled:opacity-50"
        >

          {loading
            ? 'Submitting...'
            : 'Submit incident'}

        </button>

      </form>

    </div>

  )
}