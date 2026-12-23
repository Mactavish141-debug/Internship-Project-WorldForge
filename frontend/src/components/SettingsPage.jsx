import { Settings2 } from 'lucide-react'

function SettingsPage({ showPerformance, onShowPerformanceChange }) {
  return (
    <section className="max-w-3xl rounded-2xl border border-white/[0.08] bg-[#101827] p-5 sm:p-7">
      <div className="mb-6">
        <div className="flex size-10 items-center justify-center rounded-xl border border-cyan-300/15 bg-cyan-300/[0.06] text-cyan-200">
          <Settings2 size={19} />
        </div>
        <h2 className="mt-4 text-base font-semibold text-slate-100">Interface Preferences</h2>
        <p className="mt-1.5 text-xs leading-relaxed text-slate-500">
          Choose which monitoring panels appear in the dashboard and simulation views.
        </p>
      </div>
      <label className="flex cursor-pointer items-center justify-between gap-5 rounded-xl border border-white/[0.06] bg-[#0b1220] p-4 transition hover:border-white/[0.12]">
        <span>
          <span className="block text-sm font-medium text-slate-200">Show performance panel</span>
          <span className="mt-1 block text-[11px] leading-relaxed text-slate-500">
            Display FPS, generation latency, frame count, and WebRTC status.
          </span>
        </span>
        <span className="relative inline-flex shrink-0 items-center">
          <input
            type="checkbox"
            checked={showPerformance}
            onChange={(event) => onShowPerformanceChange(event.target.checked)}
            className="peer sr-only"
          />
          <span className="h-6 w-11 rounded-full border border-white/10 bg-slate-700 transition peer-checked:border-cyan-300/30 peer-checked:bg-cyan-400/30 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-cyan-300" />
          <span className="pointer-events-none absolute left-1 size-4 rounded-full bg-slate-300 transition peer-checked:translate-x-5 peer-checked:bg-cyan-200" />
        </span>
      </label>
    </section>
  )
}

export default SettingsPage
