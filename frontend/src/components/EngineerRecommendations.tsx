import { useState } from 'react'

import {
  Sparkles,
  UserCheck,
  Users,
  LoaderCircle
} from 'lucide-react'

import {
  getEngineerRecommendations
} from '../services/engineerService'

import type {
  EngineerRecommendationResponse
} from '../types/auth'


interface EngineerRecommendationsProps {

  incidentId: number

  token: string

  selectedEngineerId: string

  disabled: boolean

  onSelect: (engineerId: number) => void

}


export default function EngineerRecommendations({

  incidentId,

  token,

  selectedEngineerId,

  disabled,

  onSelect

}: EngineerRecommendationsProps) {


  const [result, setResult] =
    useState<EngineerRecommendationResponse | null>(
      null
    )

  const [loading, setLoading] = useState(false)

  const [error, setError] = useState('')


  async function handleRecommend() {

    setLoading(true)

    setResult(null)

    setError('')


    try {

      const data = await getEngineerRecommendations(

        incidentId,

        token

      )

      setResult(data)

    } catch (err) {

      setError(

        err instanceof Error

          ? err.message

          : 'Unable to recommend engineers'

      )

    } finally {

      setLoading(false)

    }

  }


  return (

    <div className="rounded-xl
      border border-teal-200
      bg-teal-50/40 p-5 space-y-4">


      <div className="flex items-center gap-3">

        <Sparkles
          className="text-teal-600"
          size={24}
        />

        <div>

          <h3 className="font-semibold">

            Intelligent engineer recommendation

          </h3>

          <p className="text-sm text-slate-500">

            Rank engineers using experience
            and current workload

          </p>

        </div>

      </div>


      <button

        type="button"

        onClick={handleRecommend}

        disabled={loading || disabled}

        className="flex items-center gap-2
          rounded-lg bg-teal-600
          hover:bg-teal-700
          text-white px-4 py-3
          disabled:opacity-50"

      >

        {loading ? (

          <LoaderCircle
            size={18}
            className="animate-spin"
          />

        ) : (

          <Sparkles size={18} />

        )}

        {loading

          ? 'Analyzing engineers...'

          : 'Recommend engineers'}

      </button>


      {error && (

        <div

          role="alert"

          className="rounded-lg bg-red-50
            text-red-700 p-3 text-sm"

        >

          {error}

        </div>

      )}


      {result && (

        <div className="space-y-4">


          <div className="text-sm text-slate-600">

            <p>

              Category: {

                result.category_name
                ?? 'Uncategorized'

              }

            </p>

            <p className="mt-1">

              Ranking basis: {

                result.ranking_basis ===
                'workload_only'

                  ? 'Current workload only'

                  : 'Relevant experience and workload'

              }

            </p>

          </div>


          {result.ranking_basis ===
            'workload_only' && (

            <p className="text-sm
              rounded-lg bg-amber-50
              text-amber-800 p-3">

              No relevant resolution history
              is available for the active engineers.
              Recommendations are based on
              current workload.

            </p>

          )}


          {result.recommendations.length === 0 && (

            <div className="rounded-lg
              bg-white border border-slate-200
              p-5 text-slate-500">

              No active engineers available.

            </div>

          )}


          {result.recommendations.map(
            (engineer, index) => {

              const selected =
                selectedEngineerId ===
                String(engineer.engineer_id)


              return (

                <article

                  key={engineer.engineer_id}

                  className={`rounded-xl
                    border bg-white p-4
                    space-y-4 ${
                      selected

                        ? 'border-teal-500'

                        : 'border-slate-200'
                    }`}

                >


                  <div className="flex
                    items-center justify-between
                    gap-3 flex-wrap">

                    <div className="flex
                      items-center gap-3">

                      <div className="rounded-full
                        bg-slate-100 p-3">

                        <Users
                          size={20}
                          className="text-slate-600"
                        />

                      </div>


                      <div>

                        <h4 className="font-semibold">

                          {engineer.name}

                        </h4>


                        {index === 0 && (

                          <span className="text-xs
                            text-green-700">

                            Top recommendation

                          </span>

                        )}

                      </div>

                    </div>


                    <div className="text-right">

                      <p className="text-xl
                        font-bold text-teal-700">

                        {engineer.score.toFixed(2)}

                      </p>

                      <p className="text-xs
                        text-slate-500">

                        Score out of 100

                      </p>

                    </div>

                  </div>


                  <div className="h-2
                    rounded-full bg-slate-100
                    overflow-hidden">

                    <div

                      className="h-full
                        rounded-full bg-teal-500"

                      style={{

                        width: `${
                          Math.max(
                            0,
                            Math.min(100, engineer.score)
                          )
                        }%`

                      }}

                    />

                  </div>


                  <div className="grid
                    grid-cols-2 gap-3">

                    <div className="rounded-lg
                      bg-slate-50 p-3">

                      <p className="text-xs
                        text-slate-500">

                        Relevant resolutions

                      </p>

                      <p className="text-xl
                        font-semibold mt-1">

                        {engineer.category_resolutions}

                      </p>

                    </div>


                    <div className="rounded-lg
                      bg-slate-50 p-3">

                      <p className="text-xs
                        text-slate-500">

                        Active incidents

                      </p>

                      <p className="text-xl
                        font-semibold mt-1">

                        {engineer.active_incidents}

                      </p>

                    </div>

                  </div>


                  <button

                    type="button"

                    disabled={disabled || selected}

                    onClick={() =>
                      onSelect(engineer.engineer_id)
                    }

                    className={`flex items-center
                      justify-center gap-2
                      w-full border rounded-lg
                      py-2 font-medium ${
                        selected

                          ? 'bg-teal-50 border-teal-500 text-teal-700'

                          : 'border-slate-300 text-slate-700 hover:bg-slate-50'
                      } disabled:opacity-70`}

                  >

                    <UserCheck size={18} />

                    {selected
                      ? 'Engineer selected'
                      : 'Select engineer'}

                  </button>


                </article>

              )

            }
          )}


          <p className="text-xs text-slate-500">

            Scores are calculated using a weighted
            recommendation algorithm. The final
            assignment must be confirmed by an
            administrator.

          </p>


        </div>

      )}

    </div>

  )

}