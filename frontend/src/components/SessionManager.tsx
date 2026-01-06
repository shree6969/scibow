import { useState, useEffect } from 'react'
import { getApiBaseUrl } from '../config'
import './SessionManager.css'

interface SessionManagerProps {
  token: string
  quizSet: string | null
  subjectFilter: string
  onSessionChange: (active: boolean) => void
}

function SessionManager({ token, quizSet, subjectFilter, onSessionChange }: SessionManagerProps) {
  const [active, setActive] = useState(false)
  const [loading, setLoading] = useState(false)
  const [sessionStats, setSessionStats] = useState<any>(null)

  const checkActiveSession = async () => {
    try {
      const response = await fetch(`${getApiBaseUrl()}/api/sessions/active`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })
      const data = await response.json()
      setActive(data.active)
      if (data.active) {
        setSessionStats(data.stats)
        onSessionChange(true)
      } else {
        setSessionStats(null)
        onSessionChange(false)
      }
    } catch (error) {
      console.error('Error checking session:', error)
      setActive(false)
      setSessionStats(null)
      onSessionChange(false)
    }
  }

  useEffect(() => {
    let isMounted = true
    
    setActive(false)
    setSessionStats(null)
    setLoading(false)
    onSessionChange(false)
    
    const checkSession = async () => {
      if (!isMounted) return
      
      try {
        const response = await fetch(`${getApiBaseUrl()}/api/sessions/active`, {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        })
        if (!isMounted) return
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        if (!isMounted) return
        
        const isActive = Boolean(data.active)
        setActive(isActive)
        if (isActive) {
          setSessionStats(data.stats)
          onSessionChange(true)
        } else {
          setSessionStats(null)
          onSessionChange(false)
        }
      } catch (error) {
        if (!isMounted) return
        console.error('Error checking session:', error)
        setActive(false)
        setSessionStats(null)
        setLoading(false)
        onSessionChange(false)
      }
    }
    
    checkSession()
    const interval = setInterval(checkSession, 5000)
    
    return () => {
      isMounted = false
      clearInterval(interval)
    }
  }, [token])

  const startSession = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (quizSet) params.append('quiz_set', quizSet)
      if (subjectFilter) params.append('subject_filter', subjectFilter)

      const response = await fetch(`${getApiBaseUrl()}/api/sessions/start?${params}`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Failed to start session')
      }

      await checkActiveSession()
    } catch (error) {
      alert(error instanceof Error ? error.message : 'Failed to start session')
    } finally {
      setLoading(false)
    }
  }

  const endSession = async () => {
    if (!confirm('Are you sure you want to end this session?')) return

    setLoading(true)
    try {
      const response = await fetch(`http://localhost:8000/api/sessions/active`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })
      const data = await response.json()

      if (!data.active) {
        throw new Error('No active session')
      }

      const endResponse = await fetch(`${getApiBaseUrl()}/api/sessions/${data.session_id}/end`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!endResponse.ok) {
        throw new Error('Failed to end session')
      }

      const endData = await endResponse.json()
      alert(`Session ended! Final stats: ${endData.stats.correct}/${endData.stats.total_questions} correct (${endData.stats.accuracy}%)`)

      await checkActiveSession()
    } catch (error) {
      alert(error instanceof Error ? error.message : 'Failed to end session')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="session-manager">
      <div className="session-status">
        <div className={`status-indicator ${active ? 'active' : 'inactive'}`}>
          <span className="status-dot"></span>
          <span>{active ? 'Session Active' : 'No Active Session'}</span>
        </div>
        {active && sessionStats && (
          <div className="session-stats-preview">
            {sessionStats.correct}/{sessionStats.total_questions} correct ({sessionStats.accuracy}%)
          </div>
        )}
      </div>
      <div className="session-buttons">
        <button
          className="session-button start"
          onClick={startSession}
          disabled={active || loading}
        >
          Start Science Bowl Quiz Session
        </button>
        <button
          className="session-button end"
          onClick={endSession}
          disabled={!active || loading}
        >
          End Science Bowl Quiz Session
        </button>
      </div>
    </div>
  )
}

export default SessionManager

