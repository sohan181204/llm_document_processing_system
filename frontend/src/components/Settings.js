import React, { useState, useEffect } from 'react';

function Settings() {
  const [apiKey, setApiKey] = useState('');
  const [message, setMessage] = useState('');

  useEffect(() => {
    // Load saved API key from localStorage or backend if applicable
    const savedKey = localStorage.getItem('OPENAI_API_KEY') || '';
    setApiKey(savedKey);
  }, []);

  const handleSave = () => {
    // Save API key to localStorage or backend
    localStorage.setItem('OPENAI_API_KEY', apiKey);
    setMessage('API key saved successfully.');
  };

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Settings</h2>
      <label className="block mb-2 font-medium" htmlFor="apiKey">OpenAI API Key:</label>
      <input
        id="apiKey"
        type="text"
        value={apiKey}
        onChange={(e) => setApiKey(e.target.value)}
        className="w-full p-2 border border-gray-300 rounded mb-4"
        placeholder="Enter your OpenAI API key"
      />
      <button
        onClick={handleSave}
        className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
      >
        Save
      </button>
      {message && <p className="mt-4 text-green-600">{message}</p>}
    </div>
  );
}

export default Settings;
