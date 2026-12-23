import { Activity, Clock3, Layers3, Radio } from 'lucide-react'

function PerformancePanel({
  fps = null,
  generationLatencyMs = null,
  totalFrames = 0,
  webrtcStatus = 'DISCONNECTED',
}) {
  const metrics = [
    {
      label: 'FPS',
      value: fps === null ? '--' : `${fps} FPS`,
      detail: fps === null ? 'Awaiting backend integration' : 'Live metric',
      icon: Activity,
    },
    {
      label: 'Generation latency',
      value: generationLatencyMs === null ? '--' : `${generationLatencyMs} ms`,
      detail:
        generationLatencyMs === null ? 'Awaiting backend integration' : 'Live metric',
      icon: Clock3,
    },
    {
      label: 'Total frames',
      value: totalFrames,
      detail: 'Frames available in the viewer · demos included',
      icon: Layers3,
    },
    {
      label: 'WebRTC connection',
      value: webrtcStatus,
      detail: 'Awaiting backend integration',
      icon: Radio,
    },
  ]

  return (
    <section className="panel rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4">
        <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">
          Runtime
        </div>
        <h2 className="text-sm font-semibold text-slate-100">Performance</h2>
        <p className="mt-1 text-[11px] text-slate-500">
          Live measurements will be available after backend integration.
        </p>
      </div>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {metrics.map(({ label, value, detail, icon: Icon }) => (
          <div
            key={label}
            className="flex min-h-[94px] items-start gap-3 rounded-xl border border-white/[0.055] bg-[#0b1220] p-3.5"
          >
            <span className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-lg border border-white/[0.06] bg-white/[0.025] text-slate-500">
              <Icon size={15} strokeWidth={1.8} />
            </span>
            <div className="min-w-0">
              <div className="text-[10px] font-medium uppercase tracking-[0.1em] text-slate-500">
                {label}
              </div>
              <div className="mt-1 truncate text-sm font-semibold text-slate-200">{value}</div>
              <div className="mt-1 text-[10px] text-slate-600">{detail}</div>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

export default PerformancePanel
