import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { StarIcon, SparklesIcon } from '@heroicons/react/24/outline'

export default function BadgeDisplay() {
  const [badges, setBadges] = useState([])
  const [userBadges, setUserBadges] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedBadge, setSelectedBadge] = useState(null)

  useEffect(() => {
    fetchBadges()
  }, [])

  const fetchBadges = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const userId = localStorage.getItem('user_id')

      // Fetch available badges
      const badgesRes = await fetch('/api/v1/users/badges', {
        headers: { Authorization: `Bearer ${token}` },
      })

      // Fetch user badges
      const userBadgesRes = await fetch(`/api/v1/users/${userId}/badges`, {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (badgesRes.ok) {
        const data = await badgesRes.json()
        setBadges(data || getDefaultBadges())
      }

      if (userBadgesRes.ok) {
        const data = await userBadgesRes.json()
        setUserBadges(data.map(b => b.id))
      }
    } catch (err) {
      console.error('Failed to fetch badges:', err)
      setBadges(getDefaultBadges())
    } finally {
      setLoading(false)
    }
  }

  const getDefaultBadges = () => [
    {
      id: 1,
      name: 'First Steps',
      description: 'Complete your first lesson',
      icon: '👣',
      rarity: 'common',
      requirement: 'Complete 1 lesson',
    },
    {
      id: 2,
      name: 'Swift Learner',
      description: 'Complete 10 lessons in one week',
      icon: '⚡',
      rarity: 'rare',
      requirement: 'Complete 10 lessons in 7 days',
    },
    {
      id: 3,
      name: 'Perfect Score',
      description: 'Score 100% on a quiz',
      icon: '🎯',
      rarity: 'epic',
      requirement: 'Score 100% on any quiz',
    },
    {
      id: 4,
      name: 'Week Warrior',
      description: 'Maintain a 7-day streak',
      icon: '🔥',
      rarity: 'rare',
      requirement: 'Maintain 7-day streak',
    },
    {
      id: 5,
      name: 'Master Gestures',
      description: 'Learn all 300 gestures',
      icon: '👑',
      rarity: 'legendary',
      requirement: 'Learn all 300 gestures',
    },
    {
      id: 6,
      name: 'Top Performer',
      description: 'Reach #1 on leaderboard',
      icon: '🏆',
      rarity: 'legendary',
      requirement: 'Rank #1 on leaderboard',
    },
    {
      id: 7,
      name: 'Speedrunner',
      description: 'Complete a lesson in under 2 minutes',
      icon: '🚀',
      rarity: 'rare',
      requirement: 'Complete lesson < 2 min',
    },
    {
      id: 8,
      name: 'Dedicated',
      description: 'Maintain a 30-day streak',
      icon: '💪',
      rarity: 'epic',
      requirement: 'Maintain 30-day streak',
    },
  ]

  const getRarityColor = (rarity) => {
    const colors = {
      common: 'from-gray-500 to-gray-600',
      rare: 'from-blue-500 to-blue-600',
      epic: 'from-purple-500 to-purple-600',
      legendary: 'from-yellow-500 to-orange-600',
    }
    return colors[rarity] || colors.common
  }

  const getRarityGlow = (rarity) => {
    const glows = {
      common: '',
      rare: 'shadow-lg shadow-blue-500/50',
      epic: 'shadow-lg shadow-purple-500/50',
      legendary: 'shadow-lg shadow-yellow-500/50',
    }
    return glows[rarity] || ''
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-7xl mx-auto mb-12"
      >
        <h1 className="text-4xl font-bold text-white flex items-center gap-3 mb-4">
          <StarIcon className="w-10 h-10 text-yellow-400" />
          Achievements & Badges
        </h1>
        <p className="text-gray-400">
          Earn badges as you progress through your sign language learning journey!
        </p>

        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6">
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Badges Earned</div>
            <div className="text-3xl font-bold text-yellow-400">{userBadges.length}</div>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Total Available</div>
            <div className="text-3xl font-bold text-blue-400">{badges.length}</div>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Progress</div>
            <div className="text-3xl font-bold text-purple-400">
              {Math.round((userBadges.length / badges.length) * 100)}%
            </div>
          </motion.div>
        </div>
      </motion.div>

      {/* Badges Grid */}
      <div className="max-w-7xl mx-auto">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity }}
              className="w-12 h-12 rounded-full border-4 border-slate-600 border-t-blue-500"
            ></motion.div>
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6"
          >
            <AnimatePresence>
              {badges.map((badge, idx) => {
                const isEarned = userBadges.includes(badge.id)

                return (
                  <motion.div
                    key={badge.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.05 }}
                    whileHover={{ scale: 1.05 }}
                    onClick={() => setSelectedBadge(badge)}
                    className="cursor-pointer"
                  >
                    <div
                      className={`relative bg-gradient-to-br ${getRarityColor(
                        badge.rarity
                      )} rounded-2xl p-6 overflow-hidden transition-all ${getRarityGlow(
                        badge.rarity
                      )} ${isEarned ? 'opacity-100 ring-2 ring-yellow-400' : 'opacity-50'}`}
                    >
                      {/* Glow Effect */}
                      <div className="absolute inset-0 opacity-20">
                        <div className="absolute -top-4 -right-4 w-20 h-20 rounded-full bg-white/20"></div>
                      </div>

                      {/* Content */}
                      <div className="relative z-10 text-center">
                        <div className="text-6xl mb-3 filter drop-shadow-lg">{badge.icon}</div>
                        <h3 className="text-lg font-bold text-white mb-1">{badge.name}</h3>
                        <p className="text-sm text-gray-200 mb-3">{badge.description}</p>

                        {isEarned ? (
                          <motion.div
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            className="inline-block px-3 py-1 bg-white/20 rounded-full text-xs font-semibold text-white"
                          >
                            ✓ Earned
                          </motion.div>
                        ) : (
                          <div className="px-3 py-1 bg-white/10 rounded-full text-xs font-semibold text-gray-300">
                            Locked
                          </div>
                        )}
                      </div>

                      {/* Rarity Label */}
                      <div className="relative z-10 mt-3 text-center">
                        <div className="text-xs font-bold text-white/80 capitalize">{badge.rarity}</div>
                      </div>
                    </div>
                  </motion.div>
                )
              })}
            </AnimatePresence>
          </motion.div>
        )}
      </div>

      {/* Badge Detail Modal */}
      <AnimatePresence>
        {selectedBadge && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSelectedBadge(null)}
            className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50"
          >
            <motion.div
              initial={{ scale: 0.9 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0.9 }}
              onClick={e => e.stopPropagation()}
              className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-xl p-8 max-w-sm w-full border border-slate-700 shadow-2xl"
            >
              <div className="text-center mb-6">
                <div className="text-7xl mb-4">{selectedBadge.icon}</div>
                <h2 className="text-2xl font-bold text-white">{selectedBadge.name}</h2>
              </div>

              <div className="space-y-4 mb-6">
                <div>
                  <p className="text-gray-400 text-sm">Description</p>
                  <p className="text-white">{selectedBadge.description}</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Requirement</p>
                  <p className="text-white">{selectedBadge.requirement}</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Rarity</p>
                  <p className="text-yellow-400 font-bold capitalize">{selectedBadge.rarity}</p>
                </div>
              </div>

              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setSelectedBadge(null)}
                className="w-full py-2 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-semibold rounded-lg transition-all"
              >
                Close
              </motion.button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Footer */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="max-w-7xl mx-auto mt-12 text-center text-gray-400 text-sm"
      >
        <p>
          <SparklesIcon className="w-5 h-5 inline mr-2 text-yellow-400" />
          Complete challenges to unlock special badges!
        </p>
      </motion.div>
    </div>
  )
}
