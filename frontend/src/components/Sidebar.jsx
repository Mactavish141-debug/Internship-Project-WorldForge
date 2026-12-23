import {
  Activity,
  Boxes,
  GitCompareArrows,
  LayoutDashboard,
  Settings2,
} from 'lucide-react'

const navigationItems = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'Simulation', icon: Activity },
  { label: 'Comparison', icon: GitCompareArrows },
  { label: 'Settings', icon: Settings2 },
]

function Sidebar({ activePage, onNavigate }) {
  return (
    <aside className="sidebar flex flex-col border-r border-white/[0.07] bg-[#0b111d]">
      <a
        className="brand flex items-center gap-3 px-6 py-6 text-inherit no-underline"
        href="#dashboard"
        onClick={(event) => {
          event.preventDefault()
          onNavigate('Dashboard')
        }}
      >
        <span className="flex size-10 items-center justify-center rounded-xl border border-cyan-300/20 bg-cyan-400/10 text-cyan-300">
          <Boxes size={21} strokeWidth={1.8} />
        </span>
        <span className="min-w-0">
          <span className="block text-[15px] font-semibold tracking-wide text-slate-100">
            WorldForge
          </span>
          <span className="mt-0.5 block text-[10px] font-medium uppercase tracking-[0.17em] text-slate-500">
            World model lab
          </span>
        </span>
      </a>

      <div className="sidebar-label px-6 pb-3 pt-7 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-600">
        Workspace
      </div>
      <nav aria-label="Main navigation" className="sidebar-nav flex flex-col gap-1 px-3">
        {navigationItems.map(({ label, icon: Icon }) => {
          const isActive = activePage === label
          return (
            <button
              key={label}
              type="button"
              aria-current={isActive ? 'page' : undefined}
              onClick={() => onNavigate(label)}
              className={`group flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-[13px] font-medium transition ${
                isActive
                  ? 'bg-cyan-400/[0.11] text-cyan-200 shadow-[inset_2px_0_0_#22d3ee]'
                  : 'text-slate-400 hover:bg-white/[0.045] hover:text-slate-100'
              }`}
            >
              <Icon
                size={17}
                strokeWidth={1.8}
                className={isActive ? 'text-cyan-300' : 'text-slate-500 group-hover:text-slate-300'}
              />
              <span>{label}</span>
              {isActive && (
                <span className="ml-auto size-1.5 rounded-full bg-cyan-300" />
              )}
            </button>
          )
        })}
      </nav>

      <div className="sidebar-footer mt-auto p-4">
        <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3.5">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-300">
            <span className="size-1.5 rounded-full bg-slate-600" />
            Simulation workspace
          </div>
          <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
            Connect a backend to start generating worlds.
          </p>
        </div>
        <div className="px-2 pt-4 text-[10px] text-slate-600">WORLDFORGE · PREVIEW</div>
      </div>
    </aside>
  )
}

export default Sidebar
