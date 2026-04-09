import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircleIcon, XCircleIcon, ArrowRightIcon } from '@heroicons/react/24/outline'

export default function QuizComponent({ lessonId, onComplete }) {
  const [quizData, setQuizData] = useState(null)
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0)
  const [selectedAnswer, setSelectedAnswer] = useState(null)
  const [answered, setAnswered] = useState(false)
  const [score, setScore] = useState(0)
  const [loading, setLoading] = useState(true)
  const [quizComplete, setQuizComplete] = useState(false)

  useEffect(() => {
    fetchQuiz()
  }, [lessonId])

  const fetchQuiz = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const response = await fetch(`/api/v1/lessons/${lessonId}/quiz`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (response.ok) {
        const data = await response.json()
        setQuizData(data)
      }
    } catch (err) {
      console.error('Failed to fetch quiz:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleSelectAnswer = (optionIdx) => {
    if (!answered) {
      setSelectedAnswer(optionIdx)
      setAnswered(true)

      // Update score if correct
      const currentQuestion = quizData.questions[currentQuestionIdx]
      if (optionIdx === currentQuestion.correct_option_index) {
        setScore(score + 1)
      }
    }
  }

  const handleNextQuestion = () => {
    if (currentQuestionIdx < quizData.questions.length - 1) {
      setCurrentQuestionIdx(currentQuestionIdx + 1)
      setSelectedAnswer(null)
      setAnswered(false)
    } else {
      setQuizComplete(true)
      submitQuiz()
    }
  }

  const submitQuiz = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const scorePercentage = (score / quizData.questions.length) * 100
      const response = await fetch(`/api/v1/lessons/${lessonId}/quiz`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          score: score,
          total: quizData.questions.length,
          passed: scorePercentage >= 70,
        }),
      })

      if (response.ok && onComplete) {
        onComplete({ score, total: quizData.questions.length, passed: scorePercentage >= 70 })
      }
    } catch (err) {
      console.error('Failed to submit quiz:', err)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity }}
          className="w-12 h-12 rounded-full border-4 border-slate-600 border-t-blue-500"
        ></motion.div>
      </div>
    )
  }

  if (!quizData || !quizData.questions) {
    return (
      <div className="flex items-center justify-center h-screen text-gray-400">
        <p>No quiz available for this lesson</p>
      </div>
    )
  }

  if (quizComplete) {
    const scorePercentage = (score / quizData.questions.length) * 100
    const passed = scorePercentage >= 70

    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl p-8 max-w-md w-full border border-slate-700 shadow-2xl text-center"
        >
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: 'spring' }}
          >
            {passed ? (
              <CheckCircleIcon className="w-20 h-20 text-green-500 mx-auto mb-4" />
            ) : (
              <XCircleIcon className="w-20 h-20 text-red-500 mx-auto mb-4" />
            )}
          </motion.div>

          <h2 className="text-3xl font-bold text-white mb-2">
            {passed ? '🎉 Excellent!' : 'Keep Practicing'}
          </h2>

          <div className="mb-6">
            <div className="text-5xl font-bold text-blue-400 mb-2">{score}/{quizData.questions.length}</div>
            <div className="text-gray-400 mb-4">{scorePercentage.toFixed(1)}% Correct</div>
            {passed ? (
              <div className="bg-green-500/20 border border-green-500/50 rounded-lg p-3 text-green-300 text-sm">
                ✓ Quiz Passed! You've earned +{quizData.xp_reward || 50} XP
              </div>
            ) : (
              <div className="bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm">
                Try again to earn the full XP reward!
              </div>
            )}
          </div>

          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => window.location.href = '/learn'}
            className="w-full py-3 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-semibold rounded-lg transition-all"
          >
            Back to Lessons
          </motion.button>
        </motion.div>
      </div>
    )
  }

  const currentQuestion = quizData.questions[currentQuestionIdx]
  const isCorrect = selectedAnswer === currentQuestion.correct_option_index

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-2xl mx-auto">
        {/* Progress */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <div className="flex justify-between items-center mb-4">
            <h1 className="text-3xl font-bold text-white">Quiz Time!</h1>
            <div className="text-gray-400">
              Question {currentQuestionIdx + 1} of {quizData.questions.length}
            </div>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2 overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${((currentQuestionIdx + 1) / quizData.questions.length) * 100}%` }}
              transition={{ duration: 0.5 }}
              className="bg-gradient-to-r from-blue-500 to-cyan-400 h-full"
            ></motion.div>
          </div>
        </motion.div>

        {/* Question */}
        <AnimatePresence mode="wait">
          <motion.div
            key={currentQuestionIdx}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
            className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-xl p-8 border border-slate-700 mb-8 shadow-lg"
          >
            <h2 className="text-2xl font-bold text-white mb-8">{currentQuestion.question}</h2>

            {/* Options */}
            <div className="space-y-3">
              {currentQuestion.options.map((option, idx) => (
                <motion.button
                  key={idx}
                  whileHover={{ scale: answered ? 1 : 1.02 }}
                  whileTap={{ scale: answered ? 1 : 0.98 }}
                  onClick={() => handleSelectAnswer(idx)}
                  disabled={answered}
                  className={`w-full p-4 rounded-lg text-left font-semibold transition-all border-2 ${
                    selectedAnswer !== idx
                      ? 'bg-slate-700 border-slate-600 text-gray-300 hover:bg-slate-600'
                      : isCorrect
                      ? 'bg-green-500/20 border-green-500 text-green-300'
                      : 'bg-red-500/20 border-red-500 text-red-300'
                  } ${answered && 'cursor-not-allowed'}`}
                >
                  <div className="flex items-center justify-between">
                    <span>{option}</span>
                    <span>
                      {answered && selectedAnswer === idx && (
                        isCorrect ? (
                          <CheckCircleIcon className="w-5 h-5" />
                        ) : (
                          <XCircleIcon className="w-5 h-5" />
                        )
                      )}
                      {answered && selectedAnswer !== idx && idx === currentQuestion.correct_option_index && (
                        <CheckCircleIcon className="w-5 h-5 text-green-400" />
                      )}
                    </span>
                  </div>
                </motion.button>
              ))}
            </div>

            {answered && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`mt-6 p-4 rounded-lg text-sm font-semibold ${
                  isCorrect
                    ? 'bg-green-500/20 text-green-300 border border-green-500/50'
                    : 'bg-red-500/20 text-red-300 border border-red-500/50'
                }`}
              >
                {isCorrect ? '✓ Correct!' : '✗ Incorrect'}
                {currentQuestion.explanation && (
                  <div className="mt-2 text-gray-300 font-normal">{currentQuestion.explanation}</div>
                )}
              </motion.div>
            )}
          </motion.div>
        </AnimatePresence>

        {/* Next Button */}
        {answered && (
          <motion.button
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleNextQuestion}
            className="w-full py-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-bold rounded-lg flex items-center justify-center gap-2 transition-all"
          >
            {currentQuestionIdx === quizData.questions.length - 1 ? 'Finish Quiz' : 'Next Question'}
            <ArrowRightIcon className="w-5 h-5" />
          </motion.button>
        )}

        {/* Score Display */}
        <div className="mt-8 text-center text-gray-400">
          <p className="text-sm">Current Score: <span className="text-yellow-400 font-bold">{score}</span>/{quizData.questions.length}</p>
        </div>
      </div>
    </div>
  )
}
