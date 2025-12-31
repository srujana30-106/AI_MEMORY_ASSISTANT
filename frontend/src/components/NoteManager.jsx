import React, { useState, useEffect } from 'react';
import { notesAPI } from '../services/api';

const NoteManager = () => {
  const [notes, setNotes] = useState([]);
  const [filteredNotes, setFilteredNotes] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedNote, setSelectedNote] = useState(null);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showAddForm, setShowAddForm] = useState(false);
  const [noteContent, setNoteContent] = useState('');
  
  // Filter state
  const [filterType, setFilterType] = useState('none'); // 'none', 'date', 'month', 'year'
  const [filterValue, setFilterValue] = useState('');

  useEffect(() => {
    loadNotes();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [notes, filterType, filterValue, searchQuery]);

  const loadNotes = async () => {
    try {
      const response = await notesAPI.getAll();
      setNotes(response.data);
      setFilteredNotes(response.data);
    } catch (err) {
      setError('Failed to load notes');
    }
  };

  const applyFilters = () => {
    let filtered = [...notes];

    // Apply search query (semantic search)
    if (searchQuery.trim()) {
      // For now, simple text filter - semantic search happens on backend
      filtered = filtered.filter(note =>
        note.content.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    // Apply date/month/year filter
    if (filterType !== 'none' && filterValue) {
      if (filterType === 'date') {
        filtered = filtered.filter(note => note.date === parseInt(filterValue));
      } else if (filterType === 'month') {
        filtered = filtered.filter(note => 
          note.month && note.month.toLowerCase().includes(filterValue.toLowerCase())
        );
      } else if (filterType === 'year') {
        filtered = filtered.filter(note => note.year === parseInt(filterValue));
      }
    }

    setFilteredNotes(filtered);
  };

  const handleSemanticSearch = async () => {
    if (!searchQuery.trim()) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const filters = {};
      if (filterType === 'date' && filterValue) {
        filters.date = parseInt(filterValue);
      } else if (filterType === 'month' && filterValue) {
        filters.month = filterValue;
      } else if (filterType === 'year' && filterValue) {
        filters.year = parseInt(filterValue);
      }

      const response = await notesAPI.query(searchQuery, filters);
      setFilteredNotes(response.data.notes || []);
      setAnswer(response.data.response || '');
    } catch (err) {
      setError('Search failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleAskQuestion = async () => {
    if (!selectedNote || !question.trim()) {
      setError('Please select a note and enter a question');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await notesAPI.askAboutNote(selectedNote.id, question);
      if (response.data.relevant) {
        setAnswer(response.data.answer);
      } else {
        setAnswer(response.data.answer || 'This question is not related to the saved note.');
      }
    } catch (err) {
      setError('Failed to get answer: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    if (!noteContent.trim()) {
      setError('Please enter note content');
      return;
    }

    setLoading(true);
    setError('');
    try {
      // Only send content - backend will auto-populate date fields
      await notesAPI.create({
        content: noteContent.trim()
      });
      setNoteContent('');
      setShowAddForm(false);
      await loadNotes();
      setError('');
    } catch (err) {
      setError('Failed to save note: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteNote = async (id) => {
    if (!window.confirm('Are you sure you want to delete this note?')) return;
    
    try {
      await notesAPI.delete(id);
      await loadNotes();
      if (selectedNote?.id === id) {
        setSelectedNote(null);
        setAnswer('');
      }
    } catch (err) {
      setError('Failed to delete note: ' + (err.response?.data?.detail || err.message));
    }
  };

  const clearFilters = () => {
    setFilterType('none');
    setFilterValue('');
    setSearchQuery('');
    setFilteredNotes(notes);
  };

  return (
    <div className="note-manager">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>📝 My Notes</h2>
        <button className="button button-primary" onClick={() => setShowAddForm(!showAddForm)}>
          {showAddForm ? '✕ Cancel' : '+ New Note'}
        </button>
      </div>

      {showAddForm && (
        <form onSubmit={handleAddNote} style={{ marginBottom: '30px', padding: '20px', background: '#f8f9fa', borderRadius: '12px' }}>
          <div className="form-group">
            <label>Note Content *</label>
            <textarea
              value={noteContent}
              onChange={(e) => setNoteContent(e.target.value)}
              required
              placeholder="Enter your note here... (Date will be automatically saved)"
              rows="4"
              style={{ fontSize: '1em' }}
            />
          </div>
          <button type="submit" className="button button-primary" disabled={loading}>
            {loading ? 'Saving...' : '💾 Save Note'}
          </button>
        </form>
      )}

      {error && <div className="error">{error}</div>}

      {/* Search and Filter Section */}
      <div style={{ marginBottom: '30px', padding: '20px', background: '#f8f9fa', borderRadius: '12px' }}>
        <div style={{ display: 'flex', gap: '10px', marginBottom: '15px', alignItems: 'center' }}>
          <div style={{ flex: 1, display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="🔍 Search notes (semantic search)..."
              style={{ flex: 1, padding: '12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em' }}
              onKeyPress={(e) => e.key === 'Enter' && handleSemanticSearch()}
            />
            <button 
              className="button button-primary" 
              onClick={handleSemanticSearch} 
              disabled={loading}
              style={{ padding: '12px 24px' }}
            >
              Search
            </button>
          </div>
        </div>

        {/* Filter Options */}
        <div style={{ display: 'flex', gap: '15px', alignItems: 'center', flexWrap: 'wrap' }}>
          <label style={{ fontWeight: '600', color: '#333' }}>Filter by:</label>
          <select
            value={filterType}
            onChange={(e) => {
              setFilterType(e.target.value);
              setFilterValue('');
            }}
            style={{ padding: '8px 12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em' }}
          >
            <option value="none">None</option>
            <option value="date">Date (Day of Month)</option>
            <option value="month">Month</option>
            <option value="year">Year</option>
          </select>

          {filterType !== 'none' && (
            <>
              {filterType === 'date' && (
                <input
                  type="number"
                  value={filterValue}
                  onChange={(e) => setFilterValue(e.target.value)}
                  placeholder="Day (1-31)"
                  min="1"
                  max="31"
                  style={{ padding: '8px 12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em', width: '120px' }}
                />
              )}
              {filterType === 'month' && (
                <input
                  type="text"
                  value={filterValue}
                  onChange={(e) => setFilterValue(e.target.value)}
                  placeholder="Month name (e.g., January)"
                  style={{ padding: '8px 12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em', width: '180px' }}
                />
              )}
              {filterType === 'year' && (
                <input
                  type="number"
                  value={filterValue}
                  onChange={(e) => setFilterValue(e.target.value)}
                  placeholder="Year (e.g., 2024)"
                  min="2000"
                  max="2100"
                  style={{ padding: '8px 12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em', width: '120px' }}
                />
              )}
              <button
                className="button button-secondary"
                onClick={clearFilters}
                style={{ padding: '8px 16px', fontSize: '0.9em' }}
              >
                Clear Filters
              </button>
            </>
          )}
        </div>
      </div>

      {loading && <div className="loading">Processing...</div>}

      {/* Search Results or Filtered Notes */}
      {filteredNotes.length > 0 && (
        <div style={{ marginTop: '20px' }}>
          <h3>Notes ({filteredNotes.length})</h3>
          <div className="notes-list">
            {filteredNotes.map((note) => (
              <div key={note.id} className="note-card">
                <div className="note-content">{note.content}</div>
                <div className="note-meta">
                  {note.day && <span>📅 {note.day}</span>}
                  {note.date && <span>📆 {note.date}</span>}
                  {note.month && <span>🗓️ {note.month}</span>}
                  {note.year && <span>📅 {note.year}</span>}
                </div>
                <div className="note-actions">
                  <button
                    className="button button-secondary"
                    onClick={() => {
                      setSelectedNote(note);
                      setQuestion('');
                      setAnswer('');
                    }}
                  >
                    💡 Want to know more
                  </button>
                  <button
                    className="button button-danger"
                    onClick={() => handleDeleteNote(note.id)}
                  >
                    🗑️ Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {filteredNotes.length === 0 && notes.length > 0 && (
        <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
          <p>No notes match your filters. Try adjusting your search or filters.</p>
          <button className="button button-secondary" onClick={clearFilters} style={{ marginTop: '15px' }}>
            Clear All Filters
          </button>
        </div>
      )}

      {notes.length === 0 && (
        <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
          <p>No notes yet. Create your first note above!</p>
        </div>
      )}

      {/* Question Form for Selected Note */}
      {selectedNote && (
        <div className="question-form" style={{ marginTop: '30px' }}>
          <h3>💬 Ask about this note</h3>
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about the selected note..."
            rows="3"
            style={{ width: '100%', padding: '12px', borderRadius: '8px', border: '2px solid #ddd', fontSize: '1em', marginBottom: '10px' }}
          />
          <button className="button button-primary" onClick={handleAskQuestion} disabled={loading}>
            Ask Question
          </button>
          {answer && (
            <div className="voice-response" style={{ marginTop: '15px', padding: '15px', background: '#e8f5e9', borderRadius: '8px' }}>
              <strong>Answer:</strong>
              <p style={{ marginTop: '10px' }}>{answer}</p>
            </div>
          )}
        </div>
      )}

      {/* General Response */}
      {answer && !selectedNote && (
        <div className="voice-response" style={{ marginTop: '20px', padding: '15px', background: '#e8f5e9', borderRadius: '8px' }}>
          <strong>Response:</strong>
          <p style={{ marginTop: '10px' }}>{answer}</p>
        </div>
      )}
    </div>
  );
};

export default NoteManager;
