import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const ProjectDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showMemberForm, setShowMemberForm] = useState(false);
  const [memberEmail, setMemberEmail] = useState('');
  const [memberSearching, setMemberSearching] = useState(false);

  useEffect(() => {
    fetchProjectDetail();
  }, [id]);

  const fetchProjectDetail = async () => {
    try {
      const response = await axios.get(
        `${process.env.REACT_APP_API_URL}/projects/${id}`
      );
      setProject(response.data);
    } catch (err) {
      setError('Failed to load project details');
    } finally {
      setLoading(false);
    }
  };

  const isAdmin = project?.admin._id === user?.id;

  // Lookup user by email, then add them to the project
  const handleAddMember = async (e) => {
    e.preventDefault();
    setError('');
    setMemberSearching(true);

    try {
      // Step 1: find the user by email
      const searchRes = await axios.get(
        `${process.env.REACT_APP_API_URL}/users/search?email=${encodeURIComponent(memberEmail)}`
      );
      const foundUserId = searchRes.data.id;

      // Step 2: add them to the project using their real ObjectId
      await axios.post(
        `${process.env.REACT_APP_API_URL}/projects/${id}/members`,
        { userId: foundUserId }
      );

      setMemberEmail('');
      setShowMemberForm(false);
      await fetchProjectDetail();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to add member');
    } finally {
      setMemberSearching(false);
    }
  };

  const handleRemoveMember = async (memberId) => {
    if (!window.confirm('Are you sure you want to remove this member?')) return;

    try {
      await axios.delete(
        `${process.env.REACT_APP_API_URL}/projects/${id}/members/${memberId}`
      );
      await fetchProjectDetail();
    } catch (err) {
      setError('Failed to remove member');
    }
  };

  const handleDeleteProject = async () => {
    if (!window.confirm('Are you sure? This action cannot be undone.')) return;

    try {
      await axios.delete(`${process.env.REACT_APP_API_URL}/projects/${id}`);
      navigate('/projects');
    } catch (err) {
      setError('Failed to delete project');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl text-gray-600">Loading project...</div>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl text-red-600">Project not found</div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <div className="flex justify-between items-start mb-6">
          <div>
            <h1 className="text-4xl font-bold text-gray-800 mb-2">{project.name}</h1>
            <p className="text-gray-600">{project.description}</p>
          </div>
          <div className="flex gap-2">
            {isAdmin && (
              <>
                <button
                  onClick={() => navigate(`/projects/${id}/tasks`)}
                  className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
                >
                  Manage Tasks
                </button>
                <button
                  onClick={handleDeleteProject}
                  className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
                >
                  Delete Project
                </button>
              </>
            )}
          </div>
        </div>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        {/* Members Section */}
        <div className="border-t pt-6 mt-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-gray-800">Team Members ({project.members.length})</h2>
            {isAdmin && (
              <button
                onClick={() => setShowMemberForm(!showMemberForm)}
                className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
              >
                {showMemberForm ? 'Cancel' : '+ Add Member'}
              </button>
            )}
          </div>

          {showMemberForm && isAdmin && (
            <form onSubmit={handleAddMember} className="bg-gray-50 p-4 rounded mb-4">
              <p className="text-sm text-gray-600 mb-2">Enter the email address of the user you want to add:</p>
              <div className="flex gap-2">
                <input
                  type="email"
                  placeholder="Member email address"
                  value={memberEmail}
                  onChange={(e) => setMemberEmail(e.target.value)}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-green-500"
                  required
                />
                <button
                  type="submit"
                  disabled={memberSearching}
                  className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 disabled:opacity-50"
                >
                  {memberSearching ? 'Adding...' : 'Add'}
                </button>
              </div>
            </form>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {project.members.map(member => (
              <div key={member._id} className="bg-gray-50 p-4 rounded-lg flex justify-between items-start">
                <div>
                  <p className="font-bold text-gray-800">{member.user.name}</p>
                  <p className="text-sm text-gray-600">{member.user.email}</p>
                  <span className={`inline-block mt-2 px-3 py-1 rounded text-sm font-semibold ${
                    member.role === 'Admin' ? 'bg-blue-100 text-blue-800' : 'bg-gray-200 text-gray-800'
                  }`}>
                    {member.role}
                  </span>
                </div>
                {isAdmin && member.role !== 'Admin' && (
                  <button
                    onClick={() => handleRemoveMember(member.user._id)}
                    className="text-red-600 hover:text-red-800 text-sm"
                  >
                    Remove
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* View Tasks Button */}
      <div className="text-center">
        <button
          onClick={() => navigate(`/projects/${id}/tasks`)}
          className="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 text-lg"
        >
          View &amp; Manage Tasks
        </button>
      </div>
    </div>
  );
};

export default ProjectDetail;