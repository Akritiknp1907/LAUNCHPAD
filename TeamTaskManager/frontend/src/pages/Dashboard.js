import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await axios.get(
          `${process.env.REACT_APP_API_URL}/dashboard`
        );
        setStats(response.data);
      } catch (err) {
        setError('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl text-gray-600">Loading dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl text-red-600">{error}</div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-4xl font-bold text-gray-800 mb-8">
        Welcome back, {user?.name}! 👋
      </h1>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* Total Tasks */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-500 text-sm">Total Tasks</p>
              <p className="text-3xl font-bold text-gray-800">{stats?.totalTasks || 0}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>

        {/* My Tasks */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-500 text-sm">My Tasks</p>
              <p className="text-3xl font-bold text-blue-600">{stats?.myTasksCount || 0}</p>
            </div>
            <div className="text-4xl">✓</div>
          </div>
        </div>

        {/* Overdue Tasks */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-500 text-sm">Overdue Tasks</p>
              <p className="text-3xl font-bold text-red-600">{stats?.overdueTasks || 0}</p>
            </div>
            <div className="text-4xl">⏰</div>
          </div>
        </div>

        {/* Projects */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-500 text-sm">Projects</p>
              <p className="text-3xl font-bold text-green-600">{stats?.projects || 0}</p>
            </div>
            <div className="text-4xl">📁</div>
          </div>
        </div>
      </div>

      {/* Task Status Breakdown */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Tasks by Status</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-blue-50 p-4 rounded-lg border-l-4 border-blue-500">
            <p className="text-gray-600 text-sm">To Do</p>
            <p className="text-2xl font-bold text-blue-600">{stats?.tasksByStatus?.['To Do'] || 0}</p>
          </div>
          <div className="bg-yellow-50 p-4 rounded-lg border-l-4 border-yellow-500">
            <p className="text-gray-600 text-sm">In Progress</p>
            <p className="text-2xl font-bold text-yellow-600">{stats?.tasksByStatus?.['In Progress'] || 0}</p>
          </div>
          <div className="bg-green-50 p-4 rounded-lg border-l-4 border-green-500">
            <p className="text-gray-600 text-sm">Done</p>
            <p className="text-2xl font-bold text-green-600">{stats?.tasksByStatus?.Done || 0}</p>
          </div>
        </div>
      </div>

      {/* Tasks Per User */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Tasks per User</h2>
        {stats?.tasksByUser && stats.tasksByUser.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="border-b-2 border-gray-200">
                  <th className="pb-3 text-gray-600 font-semibold">Member</th>
                  <th className="pb-3 text-gray-600 font-semibold">Email</th>
                  <th className="pb-3 text-gray-600 font-semibold text-center">Tasks Assigned</th>
                  <th className="pb-3 text-gray-600 font-semibold">Workload</th>
                </tr>
              </thead>
              <tbody>
                {stats.tasksByUser.map((entry, index) => {
                  const maxCount = stats.tasksByUser[0].count;
                  const pct = maxCount > 0 ? Math.round((entry.count / maxCount) * 100) : 0;
                  return (
                    <tr key={entry.user.id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-3 flex items-center gap-2">
                        <div className="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-bold text-sm">
                          {entry.user.name.charAt(0).toUpperCase()}
                        </div>
                        <span className="font-semibold text-gray-800">
                          {entry.user.name}
                          {entry.user.id === user?.id && (
                            <span className="ml-2 text-xs text-blue-500 font-normal">(You)</span>
                          )}
                        </span>
                      </td>
                      <td className="py-3 text-gray-500 text-sm">{entry.user.email}</td>
                      <td className="py-3 text-center">
                        <span className="inline-block bg-blue-100 text-blue-800 text-sm font-bold px-3 py-1 rounded-full">
                          {entry.count}
                        </span>
                      </td>
                      <td className="py-3 w-40">
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-blue-500 h-2 rounded-full transition-all"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500">No tasks have been assigned to any user yet.</p>
        )}
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Quick Actions</h2>
        <div className="flex gap-4">
          <Link
            to="/projects"
            className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition"
          >
            View Projects
          </Link>
          <Link
            to="/projects?create=true"
            className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition"
          >
            Create Project
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;