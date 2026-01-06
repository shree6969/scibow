import { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { getApiBaseUrl } from '../config'
import './AnalyticsDashboard.css'

interface AnalyticsDashboardProps {
  token: string
}

function AnalyticsDashboard({ token }: AnalyticsDashboardProps) {
  const [analytics, setAnalytics] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAnalytics()
  }, [])

  const loadAnalytics = async () => {
    try {
      const response = await fetch(`${getApiBaseUrl()}/api/analytics`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })
      const data = await response.json()
      setAnalytics(data)
    } catch (error) {
      console.error('Error loading analytics:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="analytics-loading">Loading analytics...</div>
  }

  if (!analytics || analytics.total_questions === 0) {
    return (
      <div className="analytics-dashboard">
        <h2>Analytics Dashboard</h2>
        <p>No data available yet. Start a quiz session to see analytics!</p>
      </div>
    )
  }

  const subjectData = Object.entries(analytics.by_subject || {}).map(([subject, data]: [string, any]) => ({
    subject,
    accuracy: data.accuracy,
    correct: data.correct,
    total: data.total,
  }))

  const phaseData = Object.entries(analytics.by_phase || {}).map(([phase, data]: [string, any]) => ({
    phase: phase.replace('-', ' ').toUpperCase(),
    accuracy: data.accuracy,
    correct: data.correct,
    total: data.total,
  }))

  const categoryData = Object.entries(analytics.by_category || {}).map(([category, data]: [string, any]) => ({
    category: category.replace('_', ' ').toUpperCase(),
    accuracy: data.accuracy,
    correct: data.correct,
    total: data.total,
  }))

  const pieData = [
    { name: 'Correct', value: analytics.total_questions - (analytics.total_questions * analytics.overall_accuracy / 100), color: '#10b981' },
    { name: 'Incorrect', value: analytics.total_questions * analytics.overall_accuracy / 100, color: '#ef4444' },
  ]

  return (
    <div className="analytics-dashboard">
      <div className="dashboard-header">
        <h2>Analytics Dashboard</h2>
        <button onClick={loadAnalytics} className="refresh-button">Refresh</button>
      </div>

      <div className="overall-stats">
        <div className="stat-card">
          <div className="stat-value">{analytics.total_sessions}</div>
          <div className="stat-label">Total Sessions</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{analytics.total_questions}</div>
          <div className="stat-label">Total Questions</div>
        </div>
        <div className="stat-card highlight">
          <div className="stat-value">{analytics.overall_accuracy}%</div>
          <div className="stat-label">Overall Accuracy</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-section">
          <h3>Performance by Subject</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={subjectData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="subject" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="accuracy" fill="#667eea" name="Accuracy %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-section">
          <h3>Performance by Phase</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={phaseData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="phase" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="accuracy" fill="#764ba2" name="Accuracy %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-section">
          <h3>Performance by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={categoryData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="category" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="accuracy" fill="#10b981" name="Accuracy %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-section">
          <h3>Overall Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="detailed-stats">
        <div className="stats-table">
          <h3>Subject Breakdown</h3>
          <table>
            <thead>
              <tr>
                <th>Subject</th>
                <th>Total</th>
                <th>Correct</th>
                <th>Incorrect</th>
                <th>Accuracy</th>
              </tr>
            </thead>
            <tbody>
              {subjectData.map((item) => (
                <tr key={item.subject}>
                  <td>{item.subject}</td>
                  <td>{item.total}</td>
                  <td>{item.correct}</td>
                  <td>{item.total - item.correct}</td>
                  <td>{item.accuracy}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default AnalyticsDashboard

