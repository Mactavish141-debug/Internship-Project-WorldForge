import { ListChecks } from 'lucide-react'

function ActivityLog({ activity, totalActionCount }) {
  return (
    <section className="panel rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4">
        <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">
          Session
        </div>
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-sm font-semibold text-slate-100">Activity Log</h2>
          <span className="text-[10px] text-slate-600">{totalActionCount} total</span>
        </div>
      </div>
      {activity.length === 0 ? (
        <div className="flex min-h-[180px] flex-col items-center justify-center rounded-xl border border-dashed border-white/[0.07] bg-[#0b1220] px-5 text-center">
          <span className="mb-3 flex size-10 items-center justify-center rounded-xl border border-white/[0.06] bg-white/[0.025] text-slate-600">
            <ListChecks size={18} strokeWidth={1.7} />
          </span>
          <p className="text-xs font-medium text-slate-400">No actions have been performed</p>
          <p className="mt-1.5 max-w-[230px] text-[10px] leading-relaxed text-slate-600">
            Local control selections will appear here. No simulation is generated.
          </p>
        </div>
      ) : (
        <ul className="max-h-[250px] divide-y divide-white/[0.055] overflow-y-auto">
          {activity.map((entry) => (
            <li key={entry.id} className="flex items-center gap-3 py-3 first:pt-1">
              <span className="size-1.5 shrink-0 rounded-full bg-cyan-300" />
              <div className="min-w-0 flex-1">
                <div className="truncate font-mono text-xs font-medium text-slate-200">
                  {entry.action}
                </div>
              </div>
              <time className="shrink-0 font-mono text-[10px] text-slate-500">
                {entry.timestamp}
              </time>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default ActivityLog
