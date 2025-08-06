import React, { useEffect, useState } from 'react';

function History() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function fetchHistory() {
      try {
        const response = await fetch('http://localhost:8000/api/v1/documents/history');
        if (response.ok) {
          const data = await response.json();
          setDocuments(data);
        } else {
          setError('Failed to fetch history');
        }
      } catch (err) {
        setError('Error: ' + err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchHistory();
  }, []);

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Document & Query History</h2>
      {loading && (
        <div className="flex justify-center items-center">
          <svg
            className="animate-spin h-8 w-8 text-blue-600"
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
        </div>
      )}
      {error && <p className="text-red-600">{error}</p>}
      {!loading && !error && (
        <ul className="space-y-2">
          {documents.length === 0 && <li>No history found.</li>}
          {documents.map((doc) => (
            <li key={doc.id} className="p-4 bg-white rounded shadow">
              <p><strong>Filename:</strong> {doc.filename}</p>
              <p><strong>Uploaded:</strong> {new Date(doc.upload_date).toLocaleString()}</p>
              <p><strong>Status:</strong> {doc.status}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default History;
