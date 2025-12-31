import React, { useState, useEffect } from 'react';
import { todosAPI } from '../services/api';

const TodoManager = () => {
  const [todos, setTodos] = useState([]);
  const [pendingTodos, setPendingTodos] = useState([]);
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showAddForm, setShowAddForm] = useState(false);
  const [taskDate, setTaskDate] = useState(new Date().toISOString().split('T')[0]);
  const [newTask, setNewTask] = useState('');

  useEffect(() => {
    loadTodos();
    loadPendingTodos();
  }, [taskDate]);

  const loadTodos = async () => {
    try {
      const response = await todosAPI.getAll(taskDate);
      setTodos(response.data);
    } catch (err) {
      setError('Failed to load tasks');
    }
  };

  const loadPendingTodos = async () => {
    try {
      const response = await todosAPI.getPending(taskDate);
      setPendingTodos(response.data);
    } catch (err) {
      setError('Failed to load pending tasks');
    }
  };

  const handleNaturalQuery = async () => {
    if (!query.trim()) {
      setError('Please enter a query');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await todosAPI.query(query);
      setResponse(response.data.response || '');
      if (response.data.tasks) {
        setPendingTodos(response.data.tasks);
      }
      await loadTodos();
    } catch (err) {
      setError('Query failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleAddTask = async (e) => {
    e.preventDefault();
    if (!newTask.trim()) {
      setError('Please enter a task');
      return;
    }

    setLoading(true);
    setError('');
    try {
      await todosAPI.create({
        task: newTask,
        task_date: taskDate,
      });
      setNewTask('');
      setShowAddForm(false);
      await loadTodos();
      await loadPendingTodos();
    } catch (err) {
      setError('Failed to add task: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleToggleComplete = async (todo) => {
    try {
      await todosAPI.update(todo.id, {
        completed: !todo.completed,
      });
      await loadTodos();
      await loadPendingTodos();
    } catch (err) {
      setError('Failed to update task: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleDeleteTask = async (id) => {
    if (!window.confirm('Are you sure you want to delete this task?')) return;
    
    try {
      await todosAPI.delete(id);
      await loadTodos();
      await loadPendingTodos();
    } catch (err) {
      setError('Failed to delete task: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="todo-manager">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>Daily To-Do & Forgetfulness Assistant</h2>
        <button className="button button-primary" onClick={() => setShowAddForm(!showAddForm)}>
          {showAddForm ? 'Cancel' : 'Add Task'}
        </button>
      </div>

      {showAddForm && (
        <form onSubmit={handleAddTask} style={{ marginBottom: '30px', padding: '20px', background: '#f8f9fa', borderRadius: '8px' }}>
          <div className="form-group">
            <label>Task *</label>
            <input
              type="text"
              value={newTask}
              onChange={(e) => setNewTask(e.target.value)}
              placeholder="Enter your task..."
              required
            />
          </div>
          <div className="form-group">
            <label>Date</label>
            <input
              type="date"
              value={taskDate}
              onChange={(e) => setTaskDate(e.target.value)}
            />
          </div>
          <button type="submit" className="button button-primary" disabled={loading}>
            Add Task
          </button>
        </form>
      )}

      {error && <div className="error">{error}</div>}
      {response && <div className="voice-response">{response}</div>}

      <div className="form-group">
        <label>Ask about your tasks (e.g., "Did I forget to complete any task today?")</label>
        <div style={{ display: 'flex', gap: '10px' }}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask about your tasks..."
            style={{ flex: 1 }}
            onKeyPress={(e) => e.key === 'Enter' && handleNaturalQuery()}
          />
          <button className="button button-primary" onClick={handleNaturalQuery} disabled={loading}>
            Ask
          </button>
        </div>
      </div>

      <div className="form-group">
        <label>View tasks for date</label>
        <input
          type="date"
          value={taskDate}
          onChange={(e) => setTaskDate(e.target.value)}
        />
      </div>

      {loading && <div className="loading">Processing...</div>}

      {pendingTodos.length > 0 && (
        <div style={{ marginTop: '30px' }}>
          <h3>Pending Tasks ({pendingTodos.length})</h3>
          <div className="todos-list">
            {pendingTodos.map((todo) => (
              <div key={todo.id} className="todo-card">
                <div className="todo-task">
                  <input
                    type="checkbox"
                    checked={todo.completed}
                    onChange={() => handleToggleComplete(todo)}
                  />
                  <span>{todo.task}</span>
                </div>
                <div style={{ marginTop: '10px' }}>
                  <button
                    className="button button-danger"
                    onClick={() => handleDeleteTask(todo.id)}
                    style={{ fontSize: '0.9em', padding: '8px 16px' }}
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={{ marginTop: '40px' }}>
        <h3>All Tasks for {taskDate} ({todos.length})</h3>
        <div className="todos-list">
          {todos.map((todo) => (
            <div key={todo.id} className="todo-card">
              <div className={`todo-task ${todo.completed ? 'completed' : ''}`}>
                <input
                  type="checkbox"
                  checked={todo.completed}
                  onChange={() => handleToggleComplete(todo)}
                />
                <span>{todo.task}</span>
              </div>
              <div style={{ marginTop: '10px' }}>
                <button
                  className="button button-danger"
                  onClick={() => handleDeleteTask(todo.id)}
                  style={{ fontSize: '0.9em', padding: '8px 16px' }}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default TodoManager;

