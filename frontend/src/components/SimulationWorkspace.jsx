import { useRef, useState } from 'react'
import {
  Check,
  FileImage,
  ImagePlus,
  Upload,
  Trash2,
} from 'lucide-react'
import GeneratedWorldViewer from './GeneratedWorldViewer.jsx'

const supportedImageTypes = new Set(['image/png', 'image/jpeg'])

function InputEnvironment({ image, onImageChange }) {
  const inputRef = useRef(null)
  const [isDragging, setIsDragging] = useState(false)
  const [error, setError] = useState('')

  function acceptFile(file) {
    if (!file) return
    if (!supportedImageTypes.has(file.type)) {
      setError('Unsupported file type. Choose a PNG or JPEG image.')
      return
    }
    setError('')
    onImageChange({ name: file.name, url: URL.createObjectURL(file) })
  }

  function handleFileChange(event) {
    acceptFile(event.target.files?.[0])
    event.target.value = ''
  }

  function handleDrop(event) {
    event.preventDefault()
    setIsDragging(false)
    acceptFile(event.dataTransfer.files?.[0])
  }

  function clearPreview() {
    onImageChange(null)
    setError('')
  }

  return (
    <section className="panel min-w-0 rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="mb-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-cyan-300/70">
            Source
          </div>
          <h2 className="text-sm font-semibold text-slate-100">Input Environment</h2>
        </div>
        <div className="flex items-center gap-2">
          {image && (
            <button
              type="button"
              onClick={clearPreview}
              className="inline-flex items-center gap-1.5 rounded-lg border border-white/[0.08] px-2.5 py-2 text-xs font-medium text-slate-400 transition hover:border-rose-300/25 hover:bg-rose-300/[0.06] hover:text-rose-200 active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
            >
              <Trash2 size={13} />
              Remove image
            </button>
          )}
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="inline-flex items-center gap-2 rounded-lg border border-cyan-300/20 bg-cyan-300/[0.09] px-3 py-2 text-xs font-medium text-cyan-200 transition hover:border-cyan-200/40 hover:bg-cyan-300/[0.15] active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
          >
            <Upload size={14} />
            {image ? 'Replace image' : 'Upload image'}
          </button>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept="image/png,image/jpeg,.png,.jpg,.jpeg"
          onChange={handleFileChange}
          className="sr-only"
          aria-label="Choose a PNG or JPEG environment image"
        />
      </div>

      <div
        onDragOver={(event) => {
          event.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={`environment-drop relative flex min-h-[300px] items-center justify-center overflow-hidden rounded-xl border border-dashed transition sm:min-h-[360px] ${
          isDragging
            ? 'border-cyan-300/60 bg-cyan-300/[0.07]'
            : 'border-slate-700/80 bg-[#0b1220]'
        }`}
      >
        {image ? (
          <>
            <img
              src={image.url}
              alt={`Uploaded environment: ${image.name}`}
              className="absolute inset-0 size-full object-contain"
            />
            <div className="absolute inset-x-0 bottom-0 flex items-center justify-between gap-3 bg-gradient-to-t from-[#080d17]/95 via-[#080d17]/75 to-transparent px-4 pb-4 pt-12">
              <div className="flex min-w-0 items-center gap-2 text-xs text-slate-200">
                <FileImage size={15} className="shrink-0 text-cyan-300" />
                <span className="truncate">{image.name}</span>
              </div>
            </div>
          </>
        ) : (
          <div className="flex flex-col items-center px-5 py-10 text-center">
            <div className="mb-4 flex size-14 items-center justify-center rounded-2xl border border-cyan-300/15 bg-cyan-300/[0.06] text-cyan-300">
              <ImagePlus size={23} strokeWidth={1.6} />
            </div>
            <p className="text-sm font-medium text-slate-200">Drop an environment image here</p>
            <p className="mt-1.5 text-xs text-slate-500">or use Upload image to browse your files</p>
            <div className="mt-5 flex items-center gap-2 text-[10px] uppercase tracking-[0.14em] text-slate-600">
              <span className="rounded border border-white/[0.08] px-2 py-1">PNG</span>
              <span className="rounded border border-white/[0.08] px-2 py-1">JPG</span>
              <span className="rounded border border-white/[0.08] px-2 py-1">JPEG</span>
            </div>
          </div>
        )}
      </div>
      <div className="mt-3 flex min-h-5 items-center justify-between gap-3 text-[11px]">
        <span className={error ? 'text-rose-300' : 'text-slate-600'} role={error ? 'alert' : undefined}>
          {error || 'PNG or JPEG · Image stays in this browser'}
        </span>
        {image && (
          <span className="inline-flex shrink-0 items-center gap-1 text-emerald-300/80">
            <Check size={12} />
            Ready
          </span>
        )}
      </div>
    </section>
  )
}

function SimulationWorkspace({
  image,
  onImageChange,
  frames,
  currentFrameIndex,
  onCurrentFrameIndexChange,
}) {
  return (
    <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
      <InputEnvironment image={image} onImageChange={onImageChange} />
      <GeneratedWorldViewer
        frames={frames}
        currentIndex={currentFrameIndex}
        onCurrentIndexChange={onCurrentFrameIndexChange}
      />
    </div>
  )
}

export default SimulationWorkspace
