'use client'

import { useState, useEffect, useRef } from 'react'
import { Play, Pause, Square, RotateCcw, Settings } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { TimerSettings } from '@/components/study-sessions/timer-settings'
import { formatTime } from '@/lib/utils'

interface PomodoroTimerProps {
  onSessionComplete: (data: {
    duration: number
    topics_covered: string[]
    notes?: string
    efficiency_score?: number
  }) => void
}

type TimerMode = 'work' | 'shortBreak' | 'longBreak'

interface TimerState {
  isRunning: boolean
  timeLeft: number
  mode: TimerMode
  cycles: number
  currentCycle: number
}

const defaultSettings = {
  workDuration: 25, // minutes
  shortBreakDuration: 5, // minutes
  longBreakDuration: 15, // minutes
  longBreakInterval: 4, // cycles
  autoStartBreaks: false,
  autoStartPomodoros: false,
}

export function PomodoroTimer({ onSessionComplete }: PomodoroTimerProps) {
  const [settings, setSettings] = useState(defaultSettings)
  const [showSettings, setShowSettings] = useState(false)
  const [timerState, setTimerState] = useState<TimerState>({
    isRunning: false,
    timeLeft: defaultSettings.workDuration * 60,
    mode: 'work',
    cycles: 0,
    currentCycle: 1,
  })
  const [sessionNotes, setSessionNotes] = useState('')
  const [topicsStudied, setTopicsStudied] = useState<string[]>([])
  const [newTopic, setNewTopic] = useState('')

  const intervalRef = useRef<NodeJS.Timeout | null>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    // Initialize audio for notifications
    audioRef.current = new Audio('/notification.mp3') // You'll need to add this file
    audioRef.current.volume = 0.5
  }, [])

  useEffect(() => {
    if (timerState.isRunning) {
      intervalRef.current = setInterval(() => {
        setTimerState(prev => {
          if (prev.timeLeft <= 1) {
            // Timer finished
            playNotification()
            return handleTimerComplete(prev)
          }
          return { ...prev, timeLeft: prev.timeLeft - 1 }
        })
      }, 1000)
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
    }
  }, [timerState.isRunning])

  const playNotification = () => {
    if (audioRef.current) {
      audioRef.current.play().catch(console.error)
    }
  }

  const handleTimerComplete = (prev: TimerState): TimerState => {
    const newState = { ...prev, isRunning: false }

    if (prev.mode === 'work') {
      // Work session completed
      newState.cycles = prev.cycles + 1
      newState.currentCycle = prev.currentCycle + 1

      // Check if it's time for a long break
      if (prev.currentCycle % settings.longBreakInterval === 0) {
        newState.mode = 'longBreak'
        newState.timeLeft = settings.longBreakDuration * 60
      } else {
        newState.mode = 'shortBreak'
        newState.timeLeft = settings.shortBreakDuration * 60
      }

      // Auto-start break if enabled
      if (settings.autoStartBreaks) {
        newState.isRunning = true
      }
    } else {
      // Break completed, start work session
      newState.mode = 'work'
      newState.timeLeft = settings.workDuration * 60

      // Auto-start work if enabled
      if (settings.autoStartPomodoros) {
        newState.isRunning = true
      }
    }

    return newState
  }

  const startTimer = () => {
    setTimerState(prev => ({ ...prev, isRunning: true }))
  }

  const pauseTimer = () => {
    setTimerState(prev => ({ ...prev, isRunning: false }))
  }

  const resetTimer = () => {
    setTimerState(prev => ({
      ...prev,
      isRunning: false,
      timeLeft: prev.mode === 'work' 
        ? settings.workDuration * 60 
        : prev.mode === 'shortBreak'
        ? settings.shortBreakDuration * 60
        : settings.longBreakDuration * 60
    }))
  }

  const skipToNext = () => {
    setTimerState(prev => {
      const newState = { ...prev, isRunning: false }
      
      if (prev.mode === 'work') {
        newState.cycles = prev.cycles + 1
        newState.currentCycle = prev.currentCycle + 1
        
        if (prev.currentCycle % settings.longBreakInterval === 0) {
          newState.mode = 'longBreak'
          newState.timeLeft = settings.longBreakDuration * 60
        } else {
          newState.mode = 'shortBreak'
          newState.timeLeft = settings.shortBreakDuration * 60
        }
      } else {
        newState.mode = 'work'
        newState.timeLeft = settings.workDuration * 60
      }
      
      return newState
    })
  }

  const addTopic = () => {
    if (newTopic.trim() && !topicsStudied.includes(newTopic.trim())) {
      setTopicsStudied(prev => [...prev, newTopic.trim()])
      setNewTopic('')
    }
  }

  const removeTopic = (topic: string) => {
    setTopicsStudied(prev => prev.filter(t => t !== topic))
  }

  const completeSession = () => {
    if (timerState.mode === 'work' && timerState.cycles > 0) {
      const workTime = settings.workDuration * timerState.cycles
      onSessionComplete({
        duration: workTime,
        topics_covered: topicsStudied,
        notes: sessionNotes,
        efficiency_score: Math.min(100, Math.max(0, 100 - (timerState.cycles * 5))), // Simple efficiency calculation
      })
      
      // Reset for next session
      setSessionNotes('')
      setTopicsStudied([])
      setTimerState({
        isRunning: false,
        timeLeft: settings.workDuration * 60,
        mode: 'work',
        cycles: 0,
        currentCycle: 1,
      })
    }
  }

  const getModeColor = (mode: TimerMode) => {
    switch (mode) {
      case 'work':
        return 'text-red-600 bg-red-100 dark:bg-red-900 dark:text-red-200'
      case 'shortBreak':
        return 'text-green-600 bg-green-100 dark:bg-green-900 dark:text-green-200'
      case 'longBreak':
        return 'text-blue-600 bg-blue-100 dark:bg-blue-900 dark:text-blue-200'
    }
  }

  const getModeLabel = (mode: TimerMode) => {
    switch (mode) {
      case 'work':
        return 'Focus Time'
      case 'shortBreak':
        return 'Short Break'
      case 'longBreak':
        return 'Long Break'
    }
  }

  const getTotalTime = () => {
    switch (timerState.mode) {
      case 'work':
        return settings.workDuration * 60
      case 'shortBreak':
        return settings.shortBreakDuration * 60
      case 'longBreak':
        return settings.longBreakDuration * 60
    }
  }

  const progress = ((getTotalTime() - timerState.timeLeft) / getTotalTime()) * 100

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="flex items-center space-x-2">
            <div className="p-2 bg-primary/10 rounded-lg">
              <Play className="h-5 w-5 text-primary" />
            </div>
            <span>Pomodoro Timer</span>
          </CardTitle>
          <CardDescription>
            Focused work sessions with smart breaks
          </CardDescription>
        </div>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setShowSettings(!showSettings)}
        >
          <Settings className="h-4 w-4" />
        </Button>
      </CardHeader>
      
      <CardContent className="space-y-6">
        {/* Settings */}
        {showSettings && (
          <TimerSettings
            settings={settings}
            onSettingsChange={setSettings}
            onClose={() => setShowSettings(false)}
          />
        )}

        {/* Timer Display */}
        <div className="text-center space-y-4">
          <div className="flex items-center justify-center space-x-4">
            <Badge className={getModeColor(timerState.mode)}>
              {getModeLabel(timerState.mode)}
            </Badge>
            <Badge variant="outline">
              Cycle {timerState.currentCycle}
            </Badge>
          </div>

          <div className="text-6xl font-mono font-bold">
            {formatTime(timerState.timeLeft)}
          </div>

          <div className="w-full max-w-md mx-auto">
            <Progress value={progress} className="h-3" />
          </div>

          <div className="text-sm text-muted-foreground">
            {timerState.cycles} completed cycle{timerState.cycles !== 1 ? 's' : ''}
          </div>
        </div>

        {/* Timer Controls */}
        <div className="flex justify-center space-x-2">
          {!timerState.isRunning ? (
            <Button onClick={startTimer} size="lg">
              <Play className="mr-2 h-4 w-4" />
              Start
            </Button>
          ) : (
            <Button onClick={pauseTimer} variant="outline" size="lg">
              <Pause className="mr-2 h-4 w-4" />
              Pause
            </Button>
          )}
          
          <Button onClick={resetTimer} variant="outline" size="lg">
            <Square className="mr-2 h-4 w-4" />
            Reset
          </Button>
          
          <Button onClick={skipToNext} variant="outline" size="lg">
            <RotateCcw className="mr-2 h-4 w-4" />
            Skip
          </Button>
        </div>

        {/* Session Tracking (only during work) */}
        {timerState.mode === 'work' && (
          <div className="space-y-4 pt-4 border-t">
            <h3 className="font-medium">Session Tracking</h3>
            
            {/* Topics Studied */}
            <div className="space-y-2">
              <label className="text-sm font-medium">Topics Studied</label>
              <div className="flex space-x-2">
                <input
                  type="text"
                  placeholder="Add a topic..."
                  value={newTopic}
                  onChange={(e) => setNewTopic(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addTopic()}
                  className="flex-1 px-3 py-2 border border-input rounded-md text-sm"
                />
                <Button onClick={addTopic} size="sm">
                  Add
                </Button>
              </div>
              
              {topicsStudied.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {topicsStudied.map((topic) => (
                    <Badge key={topic} variant="secondary" className="text-xs">
                      {topic}
                      <button
                        onClick={() => removeTopic(topic)}
                        className="ml-1 hover:text-destructive"
                      >
                        ×
                      </button>
                    </Badge>
                  ))}
                </div>
              )}
            </div>

            {/* Session Notes */}
            <div className="space-y-2">
              <label className="text-sm font-medium">Session Notes</label>
              <textarea
                placeholder="Add notes about your study session..."
                value={sessionNotes}
                onChange={(e) => setSessionNotes(e.target.value)}
                className="w-full px-3 py-2 border border-input rounded-md text-sm min-h-[80px] resize-none"
              />
            </div>

            {/* Complete Session Button */}
            {timerState.cycles > 0 && (
              <Button onClick={completeSession} className="w-full">
                Complete Session ({timerState.cycles} cycle{timerState.cycles !== 1 ? 's' : ''})
              </Button>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

