import { useCallback, useEffect, useRef, useState } from 'react'
import './App.css'
import ActivityLog from './components/ActivityLog.jsx'
import ActionControls from './components/ActionControls.jsx'
import ComparisonView from './components/ComparisonView.jsx'
import PerformancePanel from './components/PerformancePanel.jsx'
import Sidebar from './components/Sidebar.jsx'
import SettingsPage from './components/SettingsPage.jsx'
import SimulationInfo from './components/SimulationInfo.jsx'
import SimulationWorkspace from './components/SimulationWorkspace.jsx'
import TopHeader from './components/TopHeader.jsx'
import { demoFrames } from './data/demoFrames.js'

const keyboardActions = {
  w: 'MOVE_FORWARD',
  a: 'TURN_LEFT',
  d: 'TURN_RIGHT',
  s: 'STOP',
}
const validActions = new Set(Object.values(keyboardActions))

function App() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [activity, setActivity] = useState([])
  const [currentAction, setCurrentAction] = useState(null)
  const [simulationStatus, setSimulationStatus] = useState('IDLE')
  const [totalActionCount, setTotalActionCount] = useState(0)
  const [uploadedImage, setUploadedImage] = useState(null)
  const [currentFrameIndex, setCurrentFrameIndex] = useState(0)
  const [showPerformance, setShowPerformance] = useState(true)
  const nextActivityId = useRef(0)
  const selectedFrame =
    demoFrames.length > 0 ? demoFrames[currentFrameIndex % demoFrames.length] : null

  useEffect(() => {
    if (!uploadedImage) return undefined
    return () => URL.revokeObjectURL(uploadedImage.url)
  }, [uploadedImage])

  const handleAction = useCallback((action) => {
    if (!validActions.has(action)) return

    setCurrentAction(action)
    setSimulationStatus(action === 'STOP' ? 'STOPPED' : 'RUNNING')
    setTotalActionCount((count) => count + 1)
    setActivity((currentActivity) => [
      {
        id: nextActivityId.current++,
        action,
        timestamp: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
        }),
      },
      ...currentActivity,
    ].slice(0, 20))
  }, [])

  useEffect(() => {
    function handleKeyDown(event) {
      const target = event.target
      const isEditable =
        target instanceof HTMLElement &&
        (target.isContentEditable ||
          target.matches('input, textarea, select, [contenteditable], [role="textbox"]'))

      if (isEditable || event.altKey || event.ctrlKey || event.metaKey) return

      const action = keyboardActions[event.key.toLowerCase()]
      if (!action) return

      event.preventDefault()
      handleAction(action)
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [handleAction])

  function resetSimulation() {
    setActivity([])
    setCurrentAction(null)
    setTotalActionCount(0)
    setSimulationStatus('IDLE')
  }

  function renderWorkspace() {
    return (
      <>
        <SimulationWorkspace
          image={uploadedImage}
          onImageChange={setUploadedImage}
          frames={demoFrames}
          currentFrameIndex={currentFrameIndex}
          onCurrentFrameIndexChange={setCurrentFrameIndex}
        />
        <ActionControls
          onAction={handleAction}
          currentAction={currentAction}
          simulationStatus={simulationStatus}
          totalActionCount={totalActionCount}
          onReset={resetSimulation}
        />
      </>
    )
  }

  function renderDashboard() {
    return (
      <>
        {renderWorkspace()}
        <div
          className={`grid grid-cols-1 gap-6 ${
            showPerformance ? 'xl:grid-cols-[minmax(0,1.65fr)_minmax(320px,1fr)]' : ''
          }`}
        >
          {showPerformance && <PerformancePanel totalFrames={demoFrames.length} />}
          <ActivityLog activity={activity} totalActionCount={totalActionCount} />
        </div>
      </>
    )
  }

  function renderSimulation() {
    return (
      <>
        {renderWorkspace()}
        <SimulationInfo
          currentAction={currentAction}
          simulationStatus={simulationStatus}
          currentFrameIndex={selectedFrame ? currentFrameIndex % demoFrames.length : null}
          totalFrames={demoFrames.length}
          totalActionCount={totalActionCount}
        />
        {showPerformance && <PerformancePanel totalFrames={demoFrames.length} />}
        <ActivityLog activity={activity} totalActionCount={totalActionCount} />
      </>
    )
  }

  return (
    <div className="app-shell min-h-screen bg-[#080d17] text-slate-200">
      <Sidebar activePage={activePage} onNavigate={setActivePage} />
      <div className="dashboard-main min-w-0 flex-1">
        <TopHeader activePage={activePage} simulationStatus={simulationStatus} />
        <main className="dashboard-content mx-auto w-full max-w-[1720px] space-y-6 p-5 sm:p-7 xl:p-9">
          {activePage === 'Dashboard' && renderDashboard()}
          {activePage === 'Simulation' && renderSimulation()}
          {activePage === 'Comparison' && (
            <ComparisonView originalImage={uploadedImage} selectedFrame={selectedFrame} />
          )}
          {activePage === 'Settings' && (
            <SettingsPage
              showPerformance={showPerformance}
              onShowPerformanceChange={setShowPerformance}
            />
          )}
          <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.07] pt-4 text-xs text-slate-600">
            <span>WorldForge Simulation Console</span>
            <span>Local interface preview · Generation unavailable</span>
          </footer>
        </main>
      </div>
    </div>
  )
}

export default App
