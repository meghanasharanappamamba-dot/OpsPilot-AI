import type { LucideIcon } from 'lucide-react'

interface StatCardProps {
  title: string
  value: number | string
  icon: LucideIcon
  color: string
}

export default function StatCard({
  title,
  value,
  icon: Icon,
  color
}: StatCardProps) {

  return (

    <div className="rounded-xl border
      border-slate-200 bg-white p-5">

      <div className="flex items-center
        justify-between">

        <p className="text-sm font-medium
          text-slate-500">

          {title}

        </p>

        <Icon size={22} className={color} />

      </div>

      <p className="mt-4 text-3xl font-bold
        text-slate-900">

        {value}

      </p>

    </div>
  )
}
