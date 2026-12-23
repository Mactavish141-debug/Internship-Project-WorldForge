import { useEffect, useState } from 'react'
import {
  Bot,
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  ScanLine,
} from 'lucide-react'
import { demoFrames } from '../data/demoFrames.js'

function formatFrameNumber(number) {
  return String(number).padStart(3, '0')
}

function GeneratedWorldViewer({ frames = demoFrames, currentIndex = 0, onCurrentIndexChange }) {
  const [isPlaying, setIsPlaying] = useState(false)
  const hasFrames = frames.length > 0
  const safeIndex = hasFrames ? currentIndex % frames.length : 0
  const currentFrame = hasFrames ? frames[safeIndex] : null
  const isPlaybackActive = isPlaying && frames.length > 1

  useEffect(() => {
    if (!isPlaybackActive) return undefined

    const intervalId = window.setInterval(() => {
      onCurrentIndexChange((index) => (index + 1) % frames.length)
    }, 1200)

    return () => window.clearInterval(intervalId)
  }, [frames.length, isPlaybackActive, onCurrentIndexChange])

  function showPreviousFrame() {
    if (!hasFrames) return
    onCurrentIndexChange((index) => (index - 1 + frames.length) % frames.length)
  }

  function showNextFrame() {
    if (!hasFrames) return
    onCurrentIndexChange((index) => (index + 1) % frames.length)
  }

  return (
    <section className="panel min-w-0 rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-violet-300/70">
            Output
          </div>
          <h2 className="text-sm font-semibold text-slate-100">Generated World</h2>
        </div>
        <div className="flex items-center gap-2 rounded-md border border-violet-300/15 bg-violet-300/[0.05] px-2.5 py-1.5 text-[10px] font-semibold tracking-[0.12em] text-violet-200">
          <ScanLine size={13} />
          DEMO FRAMES
        </div>
      </div>

      <div className="world-stage relative flex min-h-[300px] items-center justify-center overflow-hidden rounded-xl border border-white/[0.06] sm:min-h-[360px]">
        {currentFrame ? (
          <>
            <img
              key={currentFrame.id}
              src={currentFrame.src}
              alt={`${currentFrame.label} demonstration`}
              className="absolute inset-0 size-full object-contain"
            />
            <div className="absolute bottom-3 left-3 flex items-center gap-1.5 rounded-md border border-violet-300/15 bg-[#080d17]/80 px-2 py-1 text-[9px] font-semibold uppercase tracking-wider text-violet-200">
              <span className="size-1.5 rounded-full bg-violet-300" />
              Demo frame · Not AI generated
            </div>
          </>
        ) : (
          <div className="relative z-10 flex max-w-xs flex-col items-center px-6 text-center" role="status">
            <div className="mb-5 flex size-16 items-center justify-center rounded-2xl border border-slate-600/40 bg-slate-800/60 text-slate-500 shadow-xl shadow-black/20">
              <Bot size={28} strokeWidth={1.35} />
            </div>
            <div className="rounded-full border border-slate-600/40 bg-slate-900/70 px-2.5 py-1 text-[9px] font-semibold uppercase tracking-[0.16em] text-slate-500">
              No frames
            </div>
            <h3 className="mt-4 text-sm font-medium text-slate-300">Waiting for frames</h3>
            <p className="mt-2 text-xs leading-relaxed text-slate-500">
              Frames will appear here when they are provided by a simulation.
            </p>
          </div>
        )}
      </div>

      <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={showPreviousFrame}
            disabled={!hasFrames}
            aria-label="Previous frame"
            className="flex size-9 items-center justify-center rounded-lg border border-white/[0.08] bg-white/[0.025] text-slate-300 transition hover:border-cyan-300/25 hover:bg-cyan-300/[0.06] hover:text-cyan-200 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ChevronLeft size={17} />
          </button>
          <button
            type="button"
            onClick={() => setIsPlaying((playing) => !playing)}
            disabled={frames.length < 2}
            aria-label={isPlaybackActive ? 'Pause frame playback' : 'Play frame playback'}
            className="inline-flex h-9 items-center gap-2 rounded-lg border border-cyan-300/20 bg-cyan-300/[0.08] px-3 text-xs font-medium text-cyan-200 transition hover:border-cyan-200/40 hover:bg-cyan-300/[0.14] active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-40"
          >
            {isPlaybackActive ? <Pause size={14} /> : <Play size={14} />}
            {isPlaybackActive ? 'Pause' : 'Play'}
          </button>
          <button
            type="button"
            onClick={showNextFrame}
            disabled={!hasFrames}
            aria-label="Next frame"
            className="flex size-9 items-center justify-center rounded-lg border border-white/[0.08] bg-white/[0.025] text-slate-300 transition hover:border-cyan-300/25 hover:bg-cyan-300/[0.06] hover:text-cyan-200 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ChevronRight size={17} />
          </button>
        </div>
        <div className="flex items-center gap-3 text-[10px] text-slate-500" aria-live="polite">
          <span>
            {hasFrames ? `Frame ${safeIndex + 1} of ${frames.length}` : 'No frames available'}
          </span>
          <span className="rounded border border-white/[0.07] px-2 py-1 font-mono text-slate-400">
            {formatFrameNumber(hasFrames ? safeIndex + 1 : 0)} / {formatFrameNumber(frames.length)}
          </span>
        </div>
      </div>
    </section>
  )
}

export default GeneratedWorldViewer
