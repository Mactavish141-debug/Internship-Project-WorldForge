import { CircleUserRound, CloudOff, ChevronDown } from 'lucide-react'

function TopHeader({ activePage, simulationStatus }) {
  const statusStyles = {
    IDLE: { dot: 'bg-cyan-400', label: 'text-slate-200' },
    RUNNING: { dot: 'bg-emerald-400', label: 'text-emerald-200' },
    STOPPED: { dot: 'bg-amber-400', label: 'text-amber-200' },
  }[simulationStatus]

  return (
    <header className="top-header flex min-h-[88px] items-center justify-between gap-5 border-b border-white/[0.07] px-5 sm:px-7 xl:px-9">
      <div className="min-w-0">
        <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
          World model simulator
        </div>
        <h1 className="truncate text-xl font-semibold tracking-tight text-slate-100 sm:text-[22px]">
          {activePage}
        </h1>
      </div>
      <div className="header-status flex shrink-0 items-center gap-3 sm:gap-5">
        <div className="status-pill flex items-center gap-2 rounded-full border border-rose-300/10 bg-rose-300/[0.055] px-3 py-2 text-xs text-slate-300">
          <CloudOff size={14} className="text-rose-300" />
          <span className="status-label">Disconnected</span>
          <span className="size-1.5 rounded-full bg-rose-400" />
        </div>
        <div className="simulation-status flex items-center gap-2 border-l border-white/10 pl-4 text-xs text-slate-400">
          <span className={`size-1.5 rounded-full ${statusStyles.dot}`} />
          <span className="text-slate-500">Simulation</span>
          <span className={`font-medium ${statusStyles.label}`}>{simulationStatus}</span>
        </div>
        <button
          type="button"
          aria-label="User profile placeholder"
          className="profile-button flex items-center gap-2 rounded-lg p-1.5 text-slate-400 transition hover:bg-white/[0.05] hover:text-slate-200"
        >
          <span className="flex size-8 items-center justify-center rounded-full border border-white/10 bg-slate-800 text-slate-300">
            <CircleUserRound size={18} strokeWidth={1.7} />
          </span>
          <ChevronDown size={13} className="text-slate-500" />
        </button>
      </div>
    </header>
  )
}

export default TopHeader
