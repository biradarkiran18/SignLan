import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import {
  InterpretSession,
  SessionReview,
  Dashboard,
  LearnPage,
  Leaderboard,
  BadgeDisplay,
  QuizComponent,
} from './components'
import './App.css'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/auth/login" element={<div className="p-8 text-white">Login - Coming Soon</div>} />
        <Route path="/auth/register" element={<div className="p-8 text-white">Register - Coming Soon</div>} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/interpret" element={<InterpretSession />} />
        <Route path="/sessions/review" element={<SessionReview />} />
        <Route path="/learn" element={<LearnPage />} />
        <Route path="/learn/:lessonId/quiz" element={<QuizComponent />} />
        <Route path="/leaderboard" element={<Leaderboard />} />
        <Route path="/badges" element={<BadgeDisplay />} />
        <Route path="/dictionary" element={<div className="p-8 text-white">Dictionary - Coming Soon</div>} />
        <Route path="/profile" element={<div className="p-8 text-white">Profile - Coming Soon</div>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  )
}

export default App
