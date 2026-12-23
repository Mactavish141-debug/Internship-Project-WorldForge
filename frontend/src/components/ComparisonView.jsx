import { ArrowLeftRight, ImageOff } from 'lucide-react'

function ComparisonPanel({ title, image, emptyTitle, emptyDescription, isDemo }) {
  return (
    <section className="min-w-0 rounded-2xl border border-white/[0.08] bg-[#101827] p-4 sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xs font-semibold tracking-[0.12em] text-slate-200">{title}</h2>
        {isDemo && (
          <span className="rounded-md border border-violet-300/15 bg-violet-300/[0.06] px-2 py-1 text-[9px] font-semibold uppercase tracking-[0.12em] text-violet-200">
            Demonstration frame
          </span>
        )}
      </div>
      <div className="flex aspect-[16/10] min-h-[230px] items-center justify-center overflow-hidden rounded-xl border border-white/[0.06] bg-[#0b1220] sm:min-h-[300px]">
        {image ? (
          <img src={image.src} alt={image.alt} className="size-full object-contain" />
        ) : (
          <div className="flex max-w-xs flex-col items-center px-6 text-center" role="status">
            <span className="mb-3 flex size-11 items-center justify-center rounded-xl border border-white/[0.06] bg-white/[0.025] text-slate-600">
              <ImageOff size={19} />
            </span>
            <p className="text-xs font-medium text-slate-300">{emptyTitle}</p>
            <p className="mt-1.5 text-[10px] leading-relaxed text-slate-500">
              {emptyDescription}
            </p>
          </div>
        )}
      </div>
      {image?.name && (
        <p className="mt-3 truncate text-[11px] text-slate-500" title={image.name}>
          {image.name}
        </p>
      )}
    </section>
  )
}

function ComparisonView({ originalImage, selectedFrame }) {
  const generatedImage = selectedFrame
    ? {
        src: selectedFrame.src,
        alt: `${selectedFrame.label} comparison`,
        name: selectedFrame.label,
      }
    : null
  const groundTruthImage = originalImage
    ? {
        src: originalImage.url,
        alt: `Ground truth warehouse: ${originalImage.name}`,
        name: originalImage.name,
      }
    : null

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-white/[0.08] bg-[#101827] p-5 sm:p-6">
        <div className="flex size-10 items-center justify-center rounded-xl border border-cyan-300/15 bg-cyan-300/[0.06] text-cyan-200">
          <ArrowLeftRight size={19} />
        </div>
        <h2 className="mt-4 text-base font-semibold text-slate-100">World Comparison</h2>
        <p className="mt-1.5 max-w-2xl text-xs leading-relaxed text-slate-500">
          Compare the source environment with the selected frame. Demo frames are illustrative
          samples and are not AI-generated.
        </p>
      </div>
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <ComparisonPanel
          title="GROUND TRUTH"
          image={groundTruthImage}
          emptyTitle="No ground-truth image"
          emptyDescription="Upload a warehouse image from the Dashboard or Simulation page to compare it here."
        />
        <ComparisonPanel
          title="GENERATED WORLD"
          image={generatedImage}
          emptyTitle="No frame selected"
          emptyDescription="Available simulation frames will appear here when provided."
          isDemo={selectedFrame?.source === 'demo'}
        />
      </div>
    </div>
  )
}

export default ComparisonView
