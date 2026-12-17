import { useState } from 'react'

import { Link } from 'react-router-dom'

import {
  Sparkles,
  Search,
  ExternalLink,
  AlertCircle,
  LoaderCircle
} from 'lucide-react'

import { getSimilarResolutions } from
  '../services/incidentService'

import type {
  ResolutionRecommendationResponse
} from '../types/incidents'


interface ResolutionAssistantProps {

  incidentId: number

  token: string

}


export default function ResolutionAssistant({

  incidentId,

  token

}: ResolutionAssistantProps) {


  const [result, setResult] =
    useState<ResolutionRecommendationResponse | null>(
      null
    )

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState('')


  async function handleSearch() {

    setLoading(true)

    setError('')

    setResult(null)


    try {

      const data = await getSimilarResolutions(

        incidentId,

        token

      )

      setResult(data)

    } catch (err) {

      setError(

        err instanceof Error

          ? err.message

          : 'Unable to retrieve similar incidents'

      )

    } finally {

      setLoading(false)

    }

  }


  return (

    <section className="rounded-xl border
      border-teal-200 bg-white p-6 space-y-5">


      <div className="flex items-center
        justify-between flex-wrap gap-3">

        <div className="flex items-center gap-3">

          <div className="rounded-lg
            bg-teal-50 p-3">

            <Sparkles
              size={24}
              className="text-teal-600"
            />

          </div>


          <div>

            <h2 className="text-lg font-semibold">

              AI Resolution Assistant

            </h2>

            <p className="text-sm text-slate-500 mt-1">

              Discover relevant historical solutions

            </p>

          </div>

        </div>

      </div>


      <button

        type="button"

        onClick={handleSearch}

        disabled={loading}

        className="flex items-center gap-2
          rounded-lg bg-teal-600
          hover:bg-teal-700 text-white
          px-5 py-3 font-medium
          disabled:opacity-50"

      >

        {loading ? (

          <LoaderCircle
            size={18}
            className="animate-spin"
          />

        ) : (

          <Search size={18} />

        )}


        {loading

          ? 'Analyzing previous incidents...'

          : 'Find similar resolutions'}

      </button>


      {error && (

        <div

          role="alert"

          className="rounded-lg bg-red-50
            text-red-700 p-4 text-sm"

        >

          {error}

        </div>

      )}


      {result && (

        <div className="space-y-4">


          <p className="text-sm text-slate-500">

            Analyzed {result.searched_count}
            {' '}historical incidents.
            {' '}Found {result.matches.length}
            {' '}similar resolutions.

          </p>


          {result.matches.length === 0 && (

            <div className="rounded-lg
              bg-slate-50 border
              border-slate-200 p-5">

              <p className="font-medium">

                No matching incidents found

              </p>

              <p className="text-sm
                text-slate-500 mt-2">

                {result.message}

              </p>

            </div>

          )}


          {result.matches.map((match, index) => (

            <article

              key={match.incident_id}

              className="rounded-xl border
                border-slate-200 p-5
                space-y-4"


            >

              <div className="flex items-center
                justify-between gap-3 flex-wrap">


                {index === 0 ? (

                  <span className="rounded-full
                    bg-green-100 text-green-700
                    px-3 py-1 text-xs font-medium">

                    Best match

                  </span>

                ) : (

                  <span className="text-xs
                    text-slate-500">

                    Match {index + 1}

                  </span>

                )}


                <span className="rounded-full
                  bg-teal-50 text-teal-700
                  px-3 py-1 text-sm font-medium">

                  Similarity: {
                    match.similarity.toFixed(2)
                  }

                </span>

              </div>


              <div>

                <h3 className="font-semibold
                  text-slate-900">

                  {match.title}

                </h3>

                <p className="text-xs
                  text-slate-500 mt-1">

                  INC-{
                    String(match.incident_id)
                      .padStart(3, '0')
                  }

                  {' '}· Previously resolved

                </p>

              </div>


              <div className="h-2
                bg-slate-100 rounded-full
                overflow-hidden">

                <div

                  className="h-full
                    bg-teal-500 rounded-full"

                  style={{

                    width: `${
                      Math.max(
                        0,
                        Math.min(1, match.similarity)
                      ) * 100
                    }%`

                  }}

                />

              </div>


              <div className="rounded-lg
                bg-slate-50 p-4">

                <h4 className="text-sm
                  font-medium mb-2">

                  Previous resolution

                </h4>

                <p className="text-sm
                  text-slate-700
                  whitespace-pre-wrap">

                  {match.resolution}

                </p>

              </div>


              <Link

                to={`/incidents/${match.incident_id}`}

                className="inline-flex
                  items-center gap-2
                  text-sm text-teal-700
                  hover:underline"

              >

                View original incident

                <ExternalLink size={14} />

              </Link>

            </article>

          ))}


          <div className="flex items-start
            gap-2 rounded-lg
            bg-amber-50 p-4">

            <AlertCircle
              size={18}
              className="text-amber-600
                shrink-0"
            />

            <p className="text-sm
              text-amber-800">

              These recommendations are based
              on historical incidents. Verify
              their relevance before applying
              any solution.

            </p>

          </div>


        </div>

      )}

    </section>

  )

}