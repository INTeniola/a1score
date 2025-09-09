'use client'

import { useMemo } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts'
import { StudySession } from '@/types'

interface EfficiencyTrendsChartProps {
  sessions: StudySession[]
  timeRange: '7d' | '30d' | '90d' | '1y'
}

export function EfficiencyTrendsChart({ sessions, timeRange }: EfficiencyTrendsChartProps) {
  const chartData = useMemo(() => {
    const now = new Date()
    const daysBack = timeRange === '7d' ? 7 : timeRange === '30d' ? 30 : timeRange === '90d' ? 90 : 365
    const data = []

    for (let i = daysBack - 1; i >= 0; i--) {
      const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000)
      const dateStr = date.toISOString().split('T')[0]
      
      const daySessions = sessions.filter(session => 
        session.session_date.startsWith(dateStr) && session.efficiency_score
      )
      
      const averageEfficiency = daySessions.length > 0
        ? daySessions.reduce((sum, session) => sum + (session.efficiency_score || 0), 0) / daySessions.length
        : null
      
      data.push({
        date: date.toLocaleDateString('en-US', { 
          month: 'short', 
          day: 'numeric' 
        }),
        fullDate: dateStr,
        efficiency: averageEfficiency,
        sessions: daySessions.length
      })
    }

    return data
  }, [sessions, timeRange])

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload
      return (
        <div className="bg-background border border-border rounded-lg p-3 shadow-lg">
          <p className="font-medium">{label}</p>
          {data.efficiency !== null ? (
            <>
              <p className="text-sm text-muted-foreground">
                Efficiency: <span className="text-foreground font-medium">{data.efficiency.toFixed(1)}%</span>
              </p>
              <p className="text-sm text-muted-foreground">
                Sessions: <span className="text-foreground font-medium">{data.sessions}</span>
              </p>
            </>
          ) : (
            <p className="text-sm text-muted-foreground">No efficiency data</p>
          )}
        </div>
      )
    }
    return null
  }

  const filteredData = chartData.filter(d => d.efficiency !== null)

  if (filteredData.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-muted-foreground">
        <div className="text-center">
          <p className="text-lg font-medium">No efficiency data</p>
          <p className="text-sm">Complete study sessions to see efficiency trends</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <defs>
            <linearGradient id="efficiencyGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--muted))" />
          <XAxis 
            dataKey="date" 
            stroke="hsl(var(--muted-foreground))"
            fontSize={12}
          />
          <YAxis 
            stroke="hsl(var(--muted-foreground))"
            fontSize={12}
            domain={[0, 100]}
            label={{ value: 'Efficiency %', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Area
            type="monotone"
            dataKey="efficiency"
            stroke="hsl(var(--primary))"
            strokeWidth={2}
            fill="url(#efficiencyGradient)"
            connectNulls={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}

