import React, { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { celebrityAPI, timelineAPI } from '../services/api'
import { Calendar, MessageSquare, AlertCircle, ArrowLeft } from 'lucide-react'

export default function Timeline() {
  const { id } = useParams()
  const [celebrity, setCelebrity] = useState(null)
  const [timeline, setTimeline] = useState(null)
  const [correlations, setCorrelations] = useState(null)
  const [loading, setLoading] = useState(true)
  const [daysWindow, setDaysWindow] = useState(7)

  useEffect(() => {
    fetchData()
  }, [id])

  const fetchData = async () => {
    try {
      setLoading(true)
      const [celebRes, timelineRes, corrRes] = await Promise.all([
        celebrityAPI.getById(id),
        timelineAPI.get(id, { include_events: true }),
        timelineAPI.getCorrelations(id, daysWindow)
      ])
      
      setCelebrity(celebRes.data)
      setTimeline(timelineRes.data)
      setCorrelations(corrRes.data)
    } catch (err) {
      console.error('Error fetching timeline:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDaysWindowChange = async (newWindow) => {
    setDaysWindow(newWindow)
    try {
      const corrRes = await timelineAPI.getCorrelations(id, newWindow)
      setCorrelations(corrRes.data)
    } catch (err) {
      console.error('Error updating correlations:', err)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading timeline...</div>
      </div>
    )
  }

  if (!celebrity || !timeline) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Timeline not found</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <Link
            to={`/celebrity/${id}`}
            className="inline-flex items-center text-sm text-gray-600 hover:text-gray-900 mb-2"
          >
            <ArrowLeft className="h-4 w-4 mr-1" />
            Back to Celebrity
          </Link>
          <h1 className="text-3xl font-bold text-gray-900">
            Timeline: {celebrity.name}
          </h1>
          <p className="text-gray-600 mt-1">
            Posts and events from {new Date(timeline.start_date).toLocaleDateString()} to {new Date(timeline.end_date).toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* Correlation Window Control */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Event Correlation Window (days)
        </label>
        <div className="flex items-center space-x-4">
          <input
            type="range"
            min="1"
            max="30"
            value={daysWindow}
            onChange={(e) => handleDaysWindowChange(parseInt(e.target.value))}
            className="flex-1"
          />
          <span className="text-sm font-medium text-gray-900 w-12 text-center">
            {daysWindow} days
          </span>
        </div>
      </div>

      {/* Correlations Summary */}
      {correlations && correlations.total_correlations > 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-start">
            <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5 mr-2" />
            <div>
              <h3 className="text-sm font-medium text-blue-900">
                Found {correlations.total_correlations} post-event correlations
              </h3>
              <p className="text-sm text-blue-700 mt-1">
                Posts made within {daysWindow} days of major events
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Timeline */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">Timeline</h2>
        
        {timeline.items.length === 0 ? (
          <p className="text-gray-500 text-center py-8">
            No timeline items found for this period
          </p>
        ) : (
          <div className="relative">
            {/* Timeline line */}
            <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-gray-200"></div>
            
            {/* Timeline items */}
            <div className="space-y-6">
              {timeline.items.map((item, index) => (
                <div key={index} className="relative flex items-start pl-16">
                  {/* Timeline dot */}
                  <div className={`absolute left-6 w-4 h-4 rounded-full border-2 border-white ${
                    item.type === 'post' ? 'bg-blue-500' : 'bg-orange-500'
                  }`}></div>
                  
                  {/* Content */}
                  <div className="flex-1">
                    <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-center space-x-2">
                          {item.type === 'post' ? (
                            <MessageSquare className="h-5 w-5 text-blue-600" />
                          ) : (
                            <AlertCircle className="h-5 w-5 text-orange-600" />
                          )}
                          <span className={`text-sm font-medium ${
                            item.type === 'post' ? 'text-blue-900' : 'text-orange-900'
                          }`}>
                            {item.type === 'post' ? 'Post' : 'Event'}
                          </span>
                        </div>
                        <span className="text-sm text-gray-500">
                          {new Date(item.date).toLocaleString()}
                        </span>
                      </div>
                      
                      {item.title && (
                        <h4 className="font-semibold text-gray-900 mb-2">{item.title}</h4>
                      )}
                      
                      {item.content && (
                        <p className="text-gray-700">{item.content}</p>
                      )}
                      
                      {item.engagement && (
                        <div className="mt-3 flex items-center space-x-4 text-sm text-gray-500">
                          <span>❤️ {item.engagement.likes}</span>
                          <span>🔄 {item.engagement.retweets}</span>
                          <span>💬 {item.engagement.replies}</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Detailed Correlations */}
      {correlations && correlations.correlations && correlations.correlations.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Post-Event Correlations
          </h2>
          <div className="space-y-4">
            {correlations.correlations.slice(0, 10).map((corr, index) => (
              <div key={index} className="border-l-4 border-blue-500 pl-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-900">
                    {new Date(corr.post_date).toLocaleDateString()}
                  </span>
                  <span className="text-sm text-gray-500">
                    {corr.related_events.length} related event(s)
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-2">{corr.post_content}...</p>
                <div className="space-y-1">
                  {corr.related_events.map((event, eventIndex) => (
                    <div key={eventIndex} className="text-sm text-orange-600">
                      📅 {event.event_title} ({event.days_difference > 0 ? `${event.days_difference} days after` : `${Math.abs(event.days_difference)} days before`})
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
