import React, { useState } from 'react';

function Upload() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setMessage('');
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file to upload.');
      return;
    }

    setLoading(true);
    setMessage('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('/api/v1/documents/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        setMessage('File uploaded successfully.');
        setFile(null);
      } else {
        const errorData = await response.json();
        setMessage('Upload failed: ' + (errorData.detail || 'Unknown error'));
      }
    } catch (error) {
      console.error('Upload error:', error);
      if (error.message === 'Failed to fetch') {
        setMessage('Network error: Unable to connect to the server. Please check if the backend service is running.');
      } else {
        setMessage('Upload error: ' + error.message);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Upload Document</h2>
      <input
        type="file"
        onChange={handleFileChange}
        className="mb-4 border border-gray-300 rounded p-2 w-full"
      />
      <button
        onClick={handleUpload}
        disabled={loading}
        className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? 'Uploading...' : 'Upload'}
      </button>
      {message && (
        <p className={`mt-4 ${message.includes('successfully') ? 'text-green-600' : 'text-red-600'}`}>
          {message}
        </p>
      )}
    </div>
  );
}

export default Upload;
