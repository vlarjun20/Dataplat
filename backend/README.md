# DataViz Pro Backend

A powerful Python backend for data analysis and visualization with integrated LLM capabilities.

## Features

- 📊 **CSV Data Processing**: Upload and analyze CSV files
- 🤖 **LLM Integration**: OpenAI-powered chat assistant for data insights
- 📈 **Statistical Analysis**: Comprehensive statistical calculations
- 🔍 **Data Quality Assessment**: Automatic data quality reports
- 📉 **Chart Data Preparation**: Ready-to-use data for various chart types
- 🔗 **Correlation Analysis**: Identify relationships between variables
- 🎯 **Outlier Detection**: Automatic outlier identification
- 💡 **Automatic Insights**: AI-generated data insights

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Setup

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run the Server

```bash
python run.py
```

The server will start at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## API Endpoints

### Core Endpoints

- `POST /upload` - Upload and analyze CSV files
- `GET /datasets/{dataset_id}/statistics` - Get statistical analysis
- `POST /chat` - Chat with AI about your data
- `GET /datasets/{dataset_id}/chart-data` - Get chart-ready data
- `GET /health` - Health check

### Example Usage

#### Upload a Dataset

```python
import requests

files = {'file': open('data.csv', 'rb')}
response = requests.post('http://localhost:8000/upload', files=files)
dataset_info = response.json()
```

#### Chat with AI

```python
chat_request = {
    "message": "What insights can you provide about my data?",
    "dataset_id": "dataset_20231201_143022"
}
response = requests.post('http://localhost:8000/chat', json=chat_request)
ai_response = response.json()
```

#### Get Statistics

```python
dataset_id = "dataset_20231201_143022"
response = requests.get(f'http://localhost:8000/datasets/{dataset_id}/statistics')
stats = response.json()
```

## Architecture

### Core Components

1. **FastAPI Application** (`app.py`)
   - Main API routes and middleware
   - Request/response handling
   - Error management

2. **LLM Service** (`services/llm_service.py`)
   - OpenAI integration
   - Intent detection
   - Response generation
   - Fallback handling

3. **Data Analysis Service** (`services/data_service.py`)
   - Statistical calculations
   - Correlation analysis
   - Outlier detection
   - Chart data preparation

4. **Data Models** (`models.py`)
   - Pydantic models for type safety
   - Request/response schemas
   - Data structures

### Key Features

#### LLM Integration
- **Intent Detection**: Automatically understands user questions
- **Context Awareness**: Maintains conversation context
- **Fallback Responses**: Works even without OpenAI API
- **Structured Responses**: Provides suggestions and follow-ups

#### Data Analysis
- **Comprehensive Statistics**: Mean, median, std dev, quartiles, skewness, kurtosis
- **Correlation Analysis**: Pearson correlations with strength classification
- **Outlier Detection**: IQR-based outlier identification
- **Data Quality**: Missing values, duplicates, type issues assessment

#### Chart Support
- Bar charts (with aggregation options)
- Line charts (time series and continuous data)
- Pie charts (categorical distributions)
- Scatter plots (with color and size encoding)
- Histograms (automatic binning)

## Configuration

### Environment Variables

```env
# OpenAI Configuration
OPENAI_API_KEY=your_api_key_here

# Server Configuration
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=development

# CORS Settings
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Security (for production)
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Production Deployment

For production deployment:

1. Set `ENVIRONMENT=production`
2. Use a proper database instead of in-memory storage
3. Add authentication and authorization
4. Configure proper CORS origins
5. Use HTTPS
6. Add rate limiting
7. Implement proper logging

## Development

### Project Structure

```
backend/
├── app.py                 # Main FastAPI application
├── models.py             # Pydantic models
├── requirements.txt      # Python dependencies
├── run.py               # Server startup script
├── .env.example         # Environment template
├── services/
│   ├── llm_service.py   # LLM integration
│   └── data_service.py  # Data analysis
└── README.md           # This file
```

### Adding New Features

1. **New API Endpoint**: Add route to `app.py`
2. **New Data Model**: Add to `models.py`
3. **New Analysis**: Extend `data_service.py`
4. **New LLM Feature**: Extend `llm_service.py`

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

## Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your API key is set in `.env`
   - Check API key validity and credits

2. **CORS Issues**
   - Verify frontend URL in ALLOWED_ORIGINS
   - Check CORS middleware configuration

3. **File Upload Issues**
   - Ensure CSV files are properly formatted
   - Check file size limits

4. **Memory Issues with Large Files**
   - Consider implementing chunked processing
   - Add file size validation

### Logs

The application logs important events and errors. Check console output for debugging information.

## License

This project is licensed under the MIT License.