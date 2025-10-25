import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { celebrityAPI } from '../services/api'
import { Users, TrendingUp, Calendar, ExternalLink } from 'lucide-react'

export default function Dashboard() {
  const [celebrities, setCelebrities] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchCelebrities()
  }, [])

  const fetchCelebrities = async () => {
    try {
      setLoading(true)
      const response = await celebrityAPI.getAll()
      setCelebrities(response.data)
    } catch (err) {
      setError('Failed to load celebrities')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to remove this celebrity?')) {
      return
    }

    try {
      await celebrityAPI.delete(id)
      setCelebrities(celebrities.filter(c => c.id !== id))
    } catch (err) {
      alert('Failed to delete celebrity')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">{error}</p>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Celebrity Dashboard</h1>
        <p className="mt-2 text-gray-600">
          Track and analyze social media posts from your favorite celebrities
        </p>
      </div>

      {celebrities.length === 0 ? (
        <div className="text-center py-12">
          <Users className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No celebrities</h3>
          <p className="mt-1 text-sm text-gray-500">
            Get started by adding a celebrity to track.
          </p>
          <div className="mt-6">
            <Link
              to="/add"
              className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700"
            >
              Add Celebrity
            </Link>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {celebrities.map((celebrity) => (
            <div
              key={celebrity.id}
              className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {celebrity.name}
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    @{celebrity.username}
                  </p>
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 mt-2">
                    {celebrity.platform}
                  </span>
                </div>
              </div>

              {celebrity.bio && (
                <p className="mt-4 text-sm text-gray-600 line-clamp-2">
                  {celebrity.bio}
                </p>
              )}

              <div className="mt-4 flex items-center text-sm text-gray-500">
                <Users className="h-4 w-4 mr-1" />
                {celebrity.followers_count.toLocaleString()} followers
              </div>

              <div className="mt-6 flex space-x-2">
                <Link
                  to={`/celebrity/${celebrity.id}`}
                  className="flex-1 text-center px-3 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50"
                >
                  View Details
                </Link>
                <Link
                  to={`/timeline/${celebrity.id}`}
                  className="flex items-center justify-center px-3 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50"
                >
                  <Calendar className="h-4 w-4" />
                </Link>
                <button
                  onClick={() => handleDelete(celebrity.id)}
                  className="px-3 py-2 border border-red-300 shadow-sm text-sm font-medium rounded-md text-red-700 bg-white hover:bg-red-50"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
