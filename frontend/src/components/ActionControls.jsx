import { MoveUp, RotateCcw, RotateCw, RotateCcw as ResetIcon, Square } from 'lucide-react'

const controls = [
  { action: 'MOVE_FORWARD', label: 'Move Forward', shortcut: 'W', icon: MoveUp, tone: 'cyan' },
  { action: 'TURN_LEFT', label: 'Turn Left', shortcut: 'A', icon: RotateCcw, tone: 'slate' },
  { action: 'TURN_RIGHT', label: 'Turn Right', shortcut: 'D', icon: RotateCw, tone: 'slate' },
  { action: 'STOP', label: 'Stop', shortcut: 'S', icon: Square, tone: 'rose' },
]

function ActionControls({
  onAction,
  currentAction,
  simulationStatus,
  totalActionCount,
  onReset,
}) {
  const statusCaption = {
    IDLE: 'Ready for input',
    RUNNING: 'Movement active',
    STOPPED: 'Movement stopped',
  }[simulationStatus]

  return (
    <section className="panel rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
        <div>
          <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">
            Control
          </div>
          <h2 className="text-sm font-semibold text-slate-100">Action Controls</h2>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-[11px] text-slate-500" aria-live="polite">
            {statusCaption} <span className="text-slate-700">·</span> {totalActionCount} actions
          </span>
          <button
            type="button"
            onClick={onReset}
            className="inline-flex items-center gap-1.5 rounded-md border border-white/[0.08] px-2.5 py-1.5 text-[11px] font-medium text-slate-400 transition hover:border-cyan-300/25 hover:bg-cyan-300/[0.06] hover:text-cyan-200 active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
          >
            <ResetIcon size={13} />
            Reset simulation
          </button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {controls.map(({ action, label, shortcut, icon: Icon, tone }) => {
          const toneClasses = {
            cyan: 'border-cyan-300/15 bg-cyan-300/[0.075] text-cyan-100 hover:border-cyan-200/40 hover:bg-cyan-300/[0.13]',
            slate: 'border-white/[0.08] bg-white/[0.025] text-slate-200 hover:border-slate-500/50 hover:bg-white/[0.055]',
            rose: 'border-rose-300/15 bg-rose-300/[0.045] text-rose-200 hover:border-rose-300/35 hover:bg-rose-300/[0.1]',
          }
          const isActive = currentAction === action
          const activeTone = {
            cyan: 'border-cyan-300/55 bg-cyan-300/[0.18] text-cyan-100 ring-1 ring-cyan-300/20',
            slate: 'border-cyan-300/40 bg-cyan-300/[0.11] text-cyan-100 ring-1 ring-cyan-300/15',
            rose: 'border-rose-300/55 bg-rose-300/[0.16] text-rose-100 ring-1 ring-rose-300/20',
          }
          return (
            <button
              key={action}
              type="button"
              onClick={() => onAction(action)}
              aria-pressed={isActive}
              className={`flex min-h-[76px] items-center justify-center gap-3 rounded-xl border px-4 py-3 text-sm font-medium transition duration-150 active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300 ${isActive ? activeTone[tone] : toneClasses[tone]}`}
            >
              <span className="flex size-9 items-center justify-center rounded-lg bg-black/15">
                <Icon size={18} strokeWidth={1.8} />
              </span>
              <span>{label}</span>
              <kbd className="rounded border border-white/[0.09] bg-black/15 px-1.5 py-0.5 text-[9px] font-medium text-slate-400">
                {shortcut}
              </kbd>
            </button>
          )
        })}
      </div>
      <p className="mt-3 text-[10px] text-slate-600">
        Keyboard controls: W move forward · A turn left · D turn right · S stop
      </p>
    </section>
  )
}

export default ActionControls
