import React, { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { celebrityAPI, postsAPI, analysisAPI } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { TrendingUp, Calendar, MessageSquare, Heart, Repeat } from 'lucide-react'

export default function CelebrityDetail() {
  const { id } = useParams()
  const [celebrity, setCelebrity] = useState(null)
  const [posts, setPosts] = useState([])
  const [stats, setStats] = useState(null)
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)

  useEffect(() => {
    fetchData()
  }, [id])

  const fetchData = async () => {
    try {
      setLoading(true)
      const [celebRes, postsRes, statsRes, analysesRes] = await Promise.all([
        celebrityAPI.getById(id),
        postsAPI.getByCelebrity(id, { limit: 20 }),
        postsAPI.getStats(id),
        analysisAPI.getByCelebrity(id)
      ])
      
      setCelebrity(celebRes.data)
      setPosts(postsRes.data)
      setStats(statsRes.data)
      setAnalyses(analysesRes.data)
    } catch (err) {
      console.error('Error fetching data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleCollectPosts = async () => {
    try {
      await postsAPI.collect(id)
      alert('Post collection started! Refresh in a moment to see new posts.')
    } catch (err) {
      alert('Failed to start collection')
    }
  }

  const handleAnalyze = async (analysisType) => {
    try {
      setAnalyzing(true)
      await analysisAPI.create({
        celebrity_id: parseInt(id),
        analysis_type: analysisType
      })
      alert('Analysis complete! Refresh to see results.')
      fetchData()
    } catch (err) {
      alert('Analysis failed: ' + (err.response?.data?.detail || err.message))
    } finally {
      setAnalyzing(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading...</div>
      </div>
    )
  }

  if (!celebrity) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Celebrity not found</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{celebrity.name}</h1>
            <p className="text-gray-600 mt-1">@{celebrity.username}</p>
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 mt-2">
              {celebrity.platform}
            </span>
          </div>
          <Link
            to={`/timeline/${id}`}
            className="inline-flex items-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50"
          >
            <Calendar className="h-4 w-4 mr-2" />
            View Timeline
          </Link>
        </div>
        
        {celebrity.bio && (
          <p className="mt-4 text-gray-600">{celebrity.bio}</p>
        )}
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className="flex items-center">
              <MessageSquare className="h-8 w-8 text-blue-500" />
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-500">Total Posts</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.total_posts}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className="flex items-center">
              <Heart className="h-8 w-8 text-red-500" />
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-500">Total Likes</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.total_likes.toLocaleString()}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className="flex items-center">
              <Repeat className="h-8 w-8 text-green-500" />
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-500">Total Retweets</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.total_retweets.toLocaleString()}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className="flex items-center">
              <TrendingUp className="h-8 w-8 text-purple-500" />
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-500">Avg Sentiment</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.average_sentiment}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Actions</h2>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={handleCollectPosts}
            className="px-4 py-2 border border-blue-300 text-blue-700 rounded-md hover:bg-blue-50"
          >
            Collect Posts
          </button>
          <button
            onClick={() => handleAnalyze('statement_frequency')}
            disabled={analyzing}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            Analyze Statements
          </button>
          <button
            onClick={() => handleAnalyze('sentiment_trend')}
            disabled={analyzing}
            className="px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50"
          >
            Sentiment Trend
          </button>
          <button
            onClick={() => handleAnalyze('theme_analysis')}
            disabled={analyzing}
            className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
          >
            Theme Analysis
          </button>
        </div>
      </div>

      {/* Recent Analyses */}
      {analyses.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Analyses</h2>
          <div className="space-y-4">
            {analyses.slice(0, 3).map((analysis) => (
              <div key={analysis.id} className="border-l-4 border-blue-500 pl-4">
                <div className="flex items-center justify-between">
                  <h3 className="font-medium text-gray-900">
                    {analysis.analysis_type.replace('_', ' ').toUpperCase()}
                  </h3>
                  <span className="text-sm text-gray-500">
                    {new Date(analysis.created_at).toLocaleDateString()}
                  </span>
                </div>
                {analysis.insights && (
                  <p className="mt-2 text-sm text-gray-600">{analysis.insights}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Posts */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Posts</h2>
        {posts.length === 0 ? (
          <p className="text-gray-500">No posts collected yet. Click "Collect Posts" to get started.</p>
        ) : (
          <div className="space-y-4">
            {posts.map((post) => (
              <div key={post.id} className="border-b border-gray-200 pb-4 last:border-0">
                <p className="text-gray-800">{post.content}</p>
                <div className="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                  <span className="flex items-center">
                    <Heart className="h-4 w-4 mr-1" />
                    {post.likes_count}
                  </span>
                  <span className="flex items-center">
                    <Repeat className="h-4 w-4 mr-1" />
                    {post.retweets_count}
                  </span>
                  <span>{new Date(post.posted_at).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
