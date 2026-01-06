import { useMemo } from 'react'
import { AnswerResult } from '../types'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import './ScoringPanel.css'

interface ScoringPanelProps {
  answerHistory: AnswerResult[]
  totalQuestions: number
  onReset: () => void
}

function ScoringPanel({ answerHistory, totalQuestions, onReset }: ScoringPanelProps) {
  const stats = useMemo(() => {
    const correct = answerHistory.filter((a) => a.isCorrect).length
    const incorrect = answerHistory.filter((a) => !a.isCorrect).length
    const accuracy = answerHistory.length > 0 ? (correct / answerHistory.length) * 100 : 0

    const categoryStats: Record<string, { correct: number; incorrect: number }> = {}
    answerHistory.forEach((answer) => {
      const category = 'General'
      if (!categoryStats[category]) {
        categoryStats[category] = { correct: 0, incorrect: 0 }
      }
      if (answer.isCorrect) {
        categoryStats[category].correct++
      } else {
        categoryStats[category].incorrect++
      }
    })

    const recentPerformance = []
    const windowSize = 5
    for (let i = 0; i < answerHistory.length; i += windowSize) {
      const window = answerHistory.slice(i, i + windowSize)
      const windowCorrect = window.filter((a) => a.isCorrect).length
      recentPerformance.push({
        batch: Math.floor(i / windowSize) + 1,
        correct: windowCorrect,
        incorrect: window.length - windowCorrect,
      })
    }

    return {
      correct,
      incorrect,
      unanswered: totalQuestions - answerHistory.length,
      accuracy: Math.round(accuracy * 10) / 10,
      categoryStats,
      recentPerformance,
    }
  }, [answerHistory, totalQuestions])

  const pieData = [
    { name: 'Correct', value: stats.correct, color: '#10b981' },
    { name: 'Incorrect', value: stats.incorrect, color: '#ef4444' },
    { name: 'Unanswered', value: stats.unanswered, color: '#9ca3af' },
  ]

  return (
    <div className="scoring-panel">
      <div className="panel-header">
        <h2>Score & Analytics</h2>
        <button className="reset-button" onClick={onReset}>
          Reset
        </button>
      </div>

      <div className="stats-summary">
        <div className="stat-card">
          <div className="stat-value">{stats.correct}</div>
          <div className="stat-label">Correct</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats.incorrect}</div>
          <div className="stat-label">Incorrect</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats.unanswered}</div>
          <div className="stat-label">Unanswered</div>
        </div>
        <div className="stat-card highlight">
          <div className="stat-value">{stats.accuracy}%</div>
          <div className="stat-label">Accuracy</div>
        </div>
      </div>

      <div className="charts-container">
        <div className="chart-section">
          <h3>Answer Distribution</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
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

        {stats.recentPerformance.length > 0 && (
          <div className="chart-section">
            <h3>Recent Performance (5 questions per batch)</h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={stats.recentPerformance}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="batch" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="correct" fill="#10b981" name="Correct" />
                <Bar dataKey="incorrect" fill="#ef4444" name="Incorrect" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {answerHistory.length > 0 && (
        <div className="answer-history">
          <h3>Recent Answers</h3>
          <div className="history-list">
            {answerHistory.slice(-5).reverse().map((answer, index) => (
              <div key={index} className={`history-item ${answer.isCorrect ? 'correct' : 'wrong'}`}>
                <span className="history-icon">{answer.isCorrect ? '✓' : '✗'}</span>
                <span className="history-text">
                  Q{answer.questionId + 1}: {answer.isCorrect ? 'Correct' : 'Incorrect'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default ScoringPanel


