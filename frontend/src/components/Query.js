import React, { useState } from 'react';

function Query() {
  const [query, setQuery] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleQueryChange = (e) => {
    setQuery(e.target.value);
    setError('');
  };

  const handleSubmit = async () => {
    if (!query.trim()) {
      setError('Please enter a query.');
      return;
    }

    setLoading(true);
    setResult(null);
    setError('');

    try {
      const response = await fetch('/api/v1/documents/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
      } else {
        const errorData = await response.json();
        setError('Query failed: ' + (errorData.detail || 'Unknown error'));
      }
    } catch (err) {
      console.error('Query error:', err);
      if (err.message === 'Failed to fetch') {
        setError('Network error: Unable to connect to the server. Please check if the backend service is running.');
      } else {
        setError('Query error: ' + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Query Documents</h2>
      <textarea
        value={query}
        onChange={handleQueryChange}
        rows={4}
        className="w-full p-2 border border-gray-300 rounded mb-4 resize-none focus:outline-blue-500"
        placeholder="Enter your query here..."
      />
      <button
        onClick={handleSubmit}
        disabled={loading}
        className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? (
          <svg
            className="animate-spin h-5 w-5 mx-auto text-white"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            ></circle>
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8v8H4z"
            ></path>
          </svg>
        ) : (
          'Submit'
        )}
      </button>
      {error && <p className="mt-4 text-red-600">{error}</p>}
      {result && (
        <div className="mt-6 p-4 bg-white border border-gray-300 rounded whitespace-pre-wrap">
          <h3 className="font-semibold mb-2">Result:</h3>
          {typeof result === 'string' ? result : JSON.stringify(result, null, 2)}
        </div>
      )}
    </div>
  );
}

export default Query;
