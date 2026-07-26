/**
 * TaskFlow Studio - Interactive Client App Logic
 * Communicates with FastAPI REST Backend
 */

document.addEventListener('DOMContentLoaded', () => {
  // DOM State Elements
  const statsTotalEl = document.getElementById('stat-total');
  const statsCompletedEl = document.getElementById('stat-completed');
  const statsInProgressEl = document.getElementById('stat-in-progress');
  const statsPendingEl = document.getElementById('stat-pending');
  const statsUrgentEl = document.getElementById('stat-urgent');

  const tasksContainer = document.getElementById('tasks-container');
  const searchInput = document.getElementById('search-input');
  const filterCategory = document.getElementById('filter-category');
  const filterStatus = document.getElementById('filter-status');
  const filterPriority = document.getElementById('filter-priority');
  const sortBy = document.getElementById('sort-by');
  const viewGridBtn = document.getElementById('view-grid-btn');
  const viewListBtn = document.getElementById('view-list-btn');

  const openModalBtn = document.getElementById('open-create-modal');
  const modalOverlay = document.getElementById('modal-overlay');
  const closeModalBtn = document.getElementById('close-modal');
  const cancelModalBtn = document.getElementById('cancel-modal');
  const taskForm = document.getElementById('task-form');
  const modalTitle = document.getElementById('modal-title');
  const taskIdInput = document.getElementById('task-id');

  const themeToggleBtn = document.getElementById('theme-toggle');

  // Application State
  let currentViewMode = 'grid'; // 'grid' | 'list'
  let debounceTimer = null;
  let categoriesSet = new Set(['General']);

  // Init Theme
  const savedTheme = localStorage.getItem('taskflow_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  // Initialize App Data
  fetchStats();
  fetchTasks();

  // Event Listeners
  themeToggleBtn.addEventListener('click', toggleTheme);

  searchInput.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(fetchTasks, 300);
  });

  filterCategory.addEventListener('change', fetchTasks);
  filterStatus.addEventListener('change', fetchTasks);
  filterPriority.addEventListener('change', fetchTasks);
  sortBy.addEventListener('change', fetchTasks);

  viewGridBtn.addEventListener('click', () => setViewMode('grid'));
  viewListBtn.addEventListener('click', () => setViewMode('list'));

  openModalBtn.addEventListener('click', () => openTaskModal());
  closeModalBtn.addEventListener('click', closeTaskModal);
  cancelModalBtn.addEventListener('click', closeTaskModal);
  modalOverlay.addEventListener('click', (e) => {
    if (e.target === modalOverlay) closeTaskModal();
  });

  taskForm.addEventListener('submit', handleTaskFormSubmit);

  /**
   * Fetch Dashboard Statistics from `/api/tasks/stats`
   */
  async function fetchStats() {
    try {
      const res = await fetch('/api/tasks/stats');
      if (!res.ok) throw new Error('Failed to fetch stats');
      const stats = await res.json();

      statsTotalEl.textContent = stats.total;
      statsCompletedEl.textContent = stats.completed;
      statsInProgressEl.textContent = stats.in_progress;
      statsPendingEl.textContent = stats.pending;
      statsUrgentEl.textContent = stats.high_priority;
    } catch (err) {
      console.error('Error fetching stats:', err);
    }
  }

  /**
   * Fetch Tasks List from `/api/tasks/` with query params
   */
  async function fetchTasks() {
    const search = searchInput.value.trim();
    const category = filterCategory.value;
    const status = filterStatus.value;
    const priority = filterPriority.value;
    const sortVal = sortBy.value;
    let [sort_by, sort_order] = sortVal.split(':');

    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (category && category !== 'all') params.append('category', category);
    if (status && status !== 'all') params.append('status', status);
    if (priority && priority !== 'all') params.append('priority', priority);
    if (sort_by) params.append('sort_by', sort_by);
    if (sort_order) params.append('sort_order', sort_order);

    tasksContainer.innerHTML = '<div class="empty-state"><i class="fa-solid fa-spinner fa-spin empty-icon"></i><h3>Loading tasks...</h3></div>';

    try {
      const res = await fetch(`/api/tasks/?${params.toString()}`);
      if (!res.ok) throw new Error('Failed to fetch tasks');
      const tasks = await res.json();

      updateCategoryDropdown(tasks);
      renderTasks(tasks);
    } catch (err) {
      console.error('Error fetching tasks:', err);
      tasksContainer.innerHTML = `
        <div class="empty-state">
          <i class="fa-solid fa-triangle-exclamation empty-icon" style="color: var(--danger);"></i>
          <h3>Failed to Load Tasks</h3>
          <p>Please verify database connection or check backend service.</p>
          <button class="btn-secondary" onclick="location.reload()">Retry</button>
        </div>
      `;
    }
  }

  /**
   * Render tasks into Grid or List view
   */
  function renderTasks(tasks) {
    if (!tasks || tasks.length === 0) {
      tasksContainer.innerHTML = `
        <div class="empty-state">
          <i class="fa-solid fa-folder-open empty-icon"></i>
          <h3>No Tasks Found</h3>
          <p>Create a new task or adjust your search filters to see matching records.</p>
          <button class="btn-primary" onclick="document.getElementById('open-create-modal').click()">
            <i class="fa-solid fa-plus"></i> Add First Task
          </button>
        </div>
      `;
      return;
    }

    tasksContainer.className = currentViewMode === 'grid' ? 'tasks-grid' : 'tasks-list';

    const cardsHtml = tasks.map(task => {
      const isCompleted = task.status === 'completed';
      const statusLabel = task.status.replace('_', ' ');
      const isOverdue = task.due_date && new Date(task.due_date) < new Date() && !isCompleted;

      return `
        <div class="task-card ${isCompleted ? 'completed' : ''}" data-id="${task.id}">
          <div class="task-card-header">
            <h3 class="task-title">${escapeHtml(task.title)}</h3>
            <button class="btn-action ${isCompleted ? 'success' : ''}" 
                    title="${isCompleted ? 'Mark Pending' : 'Mark Complete'}"
                    onclick="toggleTaskStatus(${task.id}, '${task.status}')">
              <i class="fa-solid ${isCompleted ? 'fa-circle-check' : 'fa-circle'}"></i>
            </button>
          </div>

          <div class="task-badges">
            <span class="badge badge-status-${task.status}">
              <i class="fa-solid ${getStatusIcon(task.status)}"></i> ${statusLabel}
            </span>
            <span class="badge badge-priority-${task.priority}">
              <i class="fa-solid ${getPriorityIcon(task.priority)}"></i> ${task.priority}
            </span>
            <span class="badge tag-category">
              <i class="fa-solid fa-tag"></i> ${escapeHtml(task.category)}
            </span>
          </div>

          <p class="task-description">${escapeHtml(task.description || 'No description provided.')}</p>

          <div class="task-footer">
            <div class="due-date ${isOverdue ? 'overdue' : ''}">
              <i class="fa-regular fa-calendar"></i>
              ${task.due_date ? task.due_date : 'No due date'}
              ${isOverdue ? ' (Overdue)' : ''}
            </div>

            <div class="card-actions">
              <button class="btn-action" title="Edit Task" onclick="editTask(${task.id})">
                <i class="fa-solid fa-pen-to-square"></i>
              </button>
              <button class="btn-action delete" title="Delete Task" onclick="confirmDeleteTask(${task.id})">
                <i class="fa-solid fa-trash"></i>
              </button>
            </div>
          </div>
        </div>
      `;
    }).join('');

    tasksContainer.innerHTML = cardsHtml;
  }

  /**
   * Helper icons for Status & Priority
   */
  function getStatusIcon(status) {
    switch (status) {
      case 'completed': return 'fa-check';
      case 'in_progress': return 'fa-spinner';
      default: return 'fa-clock';
    }
  }

  function getPriorityIcon(priority) {
    switch (priority) {
      case 'critical': return 'fa-fire';
      case 'high': return 'fa-arrow-up';
      case 'medium': return 'fa-minus';
      default: return 'fa-arrow-down';
    }
  }

  /**
   * Update category dropdown list dynamically
   */
  function updateCategoryDropdown(tasks) {
    tasks.forEach(t => {
      if (t.category) categoriesSet.add(t.category);
    });

    const currentVal = filterCategory.value;
    filterCategory.innerHTML = '<option value="all">All Categories</option>';
    categoriesSet.forEach(cat => {
      const opt = document.createElement('option');
      opt.value = cat;
      opt.textContent = cat;
      if (cat === currentVal) opt.selected = true;
      filterCategory.appendChild(opt);
    });
  }

  /**
   * Toggle View Mode (Grid vs List)
   */
  function setViewMode(mode) {
    currentViewMode = mode;
    if (mode === 'grid') {
      viewGridBtn.classList.add('active');
      viewListBtn.classList.remove('active');
    } else {
      viewListBtn.classList.add('active');
      viewGridBtn.classList.remove('active');
    }
    fetchTasks();
  }

  /**
   * Modal Workflow (Open / Close / Edit)
   */
  function openTaskModal(task = null) {
    taskForm.reset();
    if (task) {
      modalTitle.textContent = 'Edit Task';
      taskIdInput.value = task.id;
      document.getElementById('task-title-input').value = task.title;
      document.getElementById('task-desc-input').value = task.description || '';
      document.getElementById('task-category-input').value = task.category || 'General';
      document.getElementById('task-priority-input').value = task.priority || 'medium';
      document.getElementById('task-status-input').value = task.status || 'pending';
      document.getElementById('task-duedate-input').value = task.due_date || '';
    } else {
      modalTitle.textContent = 'Create New Task';
      taskIdInput.value = '';
    }
    modalOverlay.classList.add('active');
  }

  function closeTaskModal() {
    modalOverlay.classList.remove('active');
  }

  /**
   * Handle Create / Edit Task Form Submission
   */
  async function handleTaskFormSubmit(e) {
    e.preventDefault();
    const taskId = taskIdInput.value;

    const payload = {
      title: document.getElementById('task-title-input').value.trim(),
      description: document.getElementById('task-desc-input').value.trim() || null,
      category: document.getElementById('task-category-input').value.trim() || 'General',
      priority: document.getElementById('task-priority-input').value,
      status: document.getElementById('task-status-input').value,
      due_date: document.getElementById('task-duedate-input').value || null
    };

    const isEdit = Boolean(taskId);
    const url = isEdit ? `/api/tasks/${taskId}` : '/api/tasks/';
    const method = isEdit ? 'PUT' : 'POST';

    try {
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      if (!res.ok) throw new Error(`HTTP error ${res.status}`);

      closeTaskModal();
      showToast(`Task ${isEdit ? 'updated' : 'created'} successfully!`, 'success');
      fetchTasks();
      fetchStats();
    } catch (err) {
      console.error('Error saving task:', err);
      showToast('Failed to save task. Please try again.', 'error');
    }
  }

  /**
   * Edit Task Handler
   */
  window.editTask = async function(id) {
    try {
      const res = await fetch(`/api/tasks/${id}`);
      if (!res.ok) throw new Error('Task not found');
      const task = await res.json();
      openTaskModal(task);
    } catch (err) {
      showToast('Could not load task details', 'error');
    }
  };

  /**
   * Toggle Status Quick Action
   */
  window.toggleTaskStatus = async function(id, currentStatus) {
    const newStatus = currentStatus === 'completed' ? 'pending' : 'completed';
    try {
      const res = await fetch(`/api/tasks/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus })
      });
      if (!res.ok) throw new Error('Failed to update status');

      showToast(`Status updated to ${newStatus}`, 'info');
      fetchTasks();
      fetchStats();
    } catch (err) {
      showToast('Failed to update status', 'error');
    }
  };

  /**
   * Delete Task Handler
   */
  window.confirmDeleteTask = async function(id) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    try {
      const res = await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error('Failed to delete task');

      showToast('Task deleted successfully', 'success');
      fetchTasks();
      fetchStats();
    } catch (err) {
      showToast('Error deleting task', 'error');
    }
  };

  /**
   * Theme Toggle (Dark / Light)
   */
  function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('taskflow_theme', newTheme);
    updateThemeIcon(newTheme);
  }

  function updateThemeIcon(theme) {
    themeToggleBtn.innerHTML = theme === 'dark'
      ? '<i class="fa-solid fa-sun"></i>'
      : '<i class="fa-solid fa-moon"></i>';
  }

  /**
   * Toast Feedback Helper
   */
  function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    let icon = 'fa-circle-info';
    if (type === 'success') icon = 'fa-circle-check';
    if (type === 'error') icon = 'fa-circle-exclamation';

    toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHtml(message)}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(100%)';
      setTimeout(() => toast.remove(), 300);
    }, 3500);
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>"']/g, match => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[match]));
  }
});
