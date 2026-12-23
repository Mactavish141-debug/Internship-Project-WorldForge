import { Activity, Layers3, ListOrdered, Radio, Waypoints } from 'lucide-react'

function SimulationInfo({
  currentAction,
  simulationStatus,
  currentFrameIndex,
  totalFrames,
  totalActionCount,
}) {
  const information = [
    {
      label: 'Current action',
      value: currentAction || 'None',
      icon: Waypoints,
    },
    {
      label: 'Simulation status',
      value: simulationStatus,
      icon: Activity,
    },
    {
      label: 'Current frame',
      value: currentFrameIndex === null ? '--' : `${currentFrameIndex + 1} / ${totalFrames}`,
      icon: Layers3,
    },
    {
      label: 'Available frames',
      value: totalFrames,
      icon: Radio,
    },
    {
      label: 'Actions performed',
      value: totalActionCount,
      icon: ListOrdered,
    },
  ]

  return (
    <section className="rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4">
        <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">
          Session state
        </div>
        <h2 className="text-sm font-semibold text-slate-100">Simulation Information</h2>
      </div>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-5">
        {information.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="flex min-h-[82px] items-start gap-3 rounded-xl border border-white/[0.055] bg-[#0b1220] p-3.5"
          >
            <span className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-lg border border-white/[0.06] bg-white/[0.025] text-slate-500">
              <Icon size={15} strokeWidth={1.8} />
            </span>
            <div className="min-w-0">
              <div className="text-[10px] font-medium uppercase tracking-[0.1em] text-slate-500">
                {label}
              </div>
              <div className="mt-1 truncate text-xs font-semibold text-slate-200">{value}</div>
            </div>
          </div>
        ))}
      </div>
      <p className="mt-3 text-[10px] text-slate-600">
        Frame count includes demonstration frames; no backend stream is connected.
      </p>
    </section>
  )
}

export default SimulationInfo
