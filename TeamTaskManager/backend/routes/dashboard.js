const express = require('express');
const { protect } = require('../middleware/auth');
const Task = require('../models/Task');
const Project = require('../models/Project');

const router = express.Router();

// @route   GET /api/dashboard
// @desc    Get dashboard statistics
// @access  Private
router.get('/', protect, async (req, res) => {
  try {
    // Get all projects user is member of
    const projects = await Project.find({
      'members.user': req.user._id
    });

    const projectIds = projects.map(p => p._id);

    // Get all tasks in user's projects (populate assignedTo for names)
    const allTasks = await Task.find({ project: { $in: projectIds } })
      .populate('assignedTo', 'name email');

    // Calculate statistics
    const totalTasks = allTasks.length;
    const tasksByStatus = {
      'To Do': allTasks.filter(t => t.status === 'To Do').length,
      'In Progress': allTasks.filter(t => t.status === 'In Progress').length,
      'Done': allTasks.filter(t => t.status === 'Done').length
    };

    // Tasks assigned to current user
    const myTasks = allTasks.filter(t =>
      t.assignedTo?._id?.toString() === req.user._id.toString()
    );

    // Overdue tasks
    const now = new Date();
    const overdueTasks = allTasks.filter(t =>
      t.dueDate && t.dueDate < now && t.status !== 'Done'
    );

    // Tasks per user — build a map keyed by userId, store name + count
    const userMap = {};
    allTasks.forEach(task => {
      if (task.assignedTo) {
        const uid = task.assignedTo._id.toString();
        if (!userMap[uid]) {
          userMap[uid] = {
            user: {
              id: task.assignedTo._id,
              name: task.assignedTo.name,
              email: task.assignedTo.email
            },
            count: 0
          };
        }
        userMap[uid].count += 1;
      }
    });

    // Convert to sorted array (most tasks first)
    const tasksByUser = Object.values(userMap).sort((a, b) => b.count - a.count);

    res.json({
      totalTasks,
      myTasksCount: myTasks.length,
      tasksByStatus,
      overdueTasks: overdueTasks.length,
      tasksByUser,
      projects: projects.length
    });
  } catch (err) {
    res.status(500).json({ message: 'Server error' });
  }
});

module.exports = router;