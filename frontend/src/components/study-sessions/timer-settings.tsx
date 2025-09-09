'use client'

import { useState } from 'react'
import { X, Clock, Coffee, Target } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Switch } from '@/components/ui/switch'

interface TimerSettingsProps {
  settings: {
    workDuration: number
    shortBreakDuration: number
    longBreakDuration: number
    longBreakInterval: number
    autoStartBreaks: boolean
    autoStartPomodoros: boolean
  }
  onSettingsChange: (settings: any) => void
  onClose: () => void
}

export function TimerSettings({ settings, onSettingsChange, onClose }: TimerSettingsProps) {
  const [localSettings, setLocalSettings] = useState(settings)

  const handleSave = () => {
    onSettingsChange(localSettings)
    onClose()
  }

  const handleReset = () => {
    const defaultSettings = {
      workDuration: 25,
      shortBreakDuration: 5,
      longBreakDuration: 15,
      longBreakInterval: 4,
      autoStartBreaks: false,
      autoStartPomodoros: false,
    }
    setLocalSettings(defaultSettings)
  }

  return (
    <Card className="border-primary/20 bg-primary/5">
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="text-lg">Timer Settings</CardTitle>
          <CardDescription>
            Customize your Pomodoro timer preferences
          </CardDescription>
        </div>
        <Button variant="ghost" size="icon" onClick={onClose}>
          <X className="h-4 w-4" />
        </Button>
      </CardHeader>
      
      <CardContent className="space-y-6">
        {/* Work Duration */}
        <div className="space-y-2">
          <Label htmlFor="workDuration" className="flex items-center space-x-2">
            <Target className="h-4 w-4" />
            <span>Work Duration (minutes)</span>
          </Label>
          <Input
            id="workDuration"
            type="number"
            min="1"
            max="60"
            value={localSettings.workDuration}
            onChange={(e) => setLocalSettings(prev => ({
              ...prev,
              workDuration: parseInt(e.target.value) || 25
            }))}
          />
        </div>

        {/* Short Break Duration */}
        <div className="space-y-2">
          <Label htmlFor="shortBreakDuration" className="flex items-center space-x-2">
            <Coffee className="h-4 w-4" />
            <span>Short Break Duration (minutes)</span>
          </Label>
          <Input
            id="shortBreakDuration"
            type="number"
            min="1"
            max="30"
            value={localSettings.shortBreakDuration}
            onChange={(e) => setLocalSettings(prev => ({
              ...prev,
              shortBreakDuration: parseInt(e.target.value) || 5
            }))}
          />
        </div>

        {/* Long Break Duration */}
        <div className="space-y-2">
          <Label htmlFor="longBreakDuration" className="flex items-center space-x-2">
            <Clock className="h-4 w-4" />
            <span>Long Break Duration (minutes)</span>
          </Label>
          <Input
            id="longBreakDuration"
            type="number"
            min="1"
            max="60"
            value={localSettings.longBreakDuration}
            onChange={(e) => setLocalSettings(prev => ({
              ...prev,
              longBreakDuration: parseInt(e.target.value) || 15
            }))}
          />
        </div>

        {/* Long Break Interval */}
        <div className="space-y-2">
          <Label htmlFor="longBreakInterval">
            Long Break Interval (cycles)
          </Label>
          <Input
            id="longBreakInterval"
            type="number"
            min="2"
            max="10"
            value={localSettings.longBreakInterval}
            onChange={(e) => setLocalSettings(prev => ({
              ...prev,
              longBreakInterval: parseInt(e.target.value) || 4
            }))}
          />
          <p className="text-xs text-muted-foreground">
            Take a long break after every N work sessions
          </p>
        </div>

        {/* Auto-start Options */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Auto-start Breaks</Label>
              <p className="text-xs text-muted-foreground">
                Automatically start break timers
              </p>
            </div>
            <Switch
              checked={localSettings.autoStartBreaks}
              onCheckedChange={(checked) => setLocalSettings(prev => ({
                ...prev,
                autoStartBreaks: checked
              }))}
            />
          </div>

          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Auto-start Work Sessions</Label>
              <p className="text-xs text-muted-foreground">
                Automatically start work timers after breaks
              </p>
            </div>
            <Switch
              checked={localSettings.autoStartPomodoros}
              onCheckedChange={(checked) => setLocalSettings(prev => ({
                ...prev,
                autoStartPomodoros: checked
              }))}
            />
          </div>
        </div>

        {/* Actions */}
        <div className="flex justify-between pt-4 border-t">
          <Button variant="outline" onClick={handleReset}>
            Reset to Defaults
          </Button>
          <div className="space-x-2">
            <Button variant="outline" onClick={onClose}>
              Cancel
            </Button>
            <Button onClick={handleSave}>
              Save Settings
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

