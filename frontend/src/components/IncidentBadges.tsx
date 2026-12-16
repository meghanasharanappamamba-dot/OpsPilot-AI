import type {
  Priority,
  IncidentStatus
} from '../types/incidents'


const priorityStyles: Record<Priority, string> = {

  low: 'bg-green-100 text-green-700',

  medium: 'bg-yellow-100 text-yellow-700',

  high: 'bg-orange-100 text-orange-700',

  critical: 'bg-red-100 text-red-700'
}


const statusStyles: Record<IncidentStatus, string> = {

  open: 'bg-blue-100 text-blue-700',

  assigned: 'bg-purple-100 text-purple-700',

  in_progress: 'bg-amber-100 text-amber-700',

  resolved: 'bg-green-100 text-green-700',

  closed: 'bg-slate-200 text-slate-700'
}


export function PriorityBadge({
  priority
}: {
  priority: Priority
}) {

  return (

    <span
      className={`rounded-full px-3 py-1
        text-xs font-medium capitalize
        ${priorityStyles[priority]}`}
    >

      {priority}

    </span>

  )
}


export function StatusBadge({
  status
}: {
  status: IncidentStatus
}) {

  return (

    <span
      className={`rounded-full px-3 py-1
        text-xs font-medium capitalize
        ${statusStyles[status]}`}
    >

      {status.replaceAll('_', ' ')}

    </span>

  )
}