# Setup Instructions

## Quick Start (Recommended)

1. **Prerequisites**
   - Install Docker and Docker Compose
   - Get OpenAI API key from https://platform.openai.com

2. **Environment Setup**
   ```bash
   # Copy environment template
   cp backend/.env.example backend/.env

   # Edit the .env file and add your OpenAI API key
   OPENAI_API_KEY=your_actual_api_key_here
   ```

3. **Start the Application**
   ```bash
   # Start all services
   docker-compose up -d

   # View logs
   docker-compose logs -f
   ```

4. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Development Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend  
```bash
cd frontend
npm install
npm start
```

## Usage

1. **Upload Documents**: Go to /upload and add policy documents
2. **Process Claims**: Go to /claim and enter natural language queries
3. **View Results**: Get AI-powered analysis with decisions and reasoning

## Sample Query
"46-year-old male, knee surgery in Pune, 3-month-old insurance policy"

## Troubleshooting

- **OpenAI API Error**: Check your API key and billing status
- **Port Conflicts**: Change ports in docker-compose.yml if needed  
- **Upload Issues**: Ensure files are PDF, DOCX, or TXT format

For more details, see README.md