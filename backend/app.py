from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
import json
import os
import io
import asyncio
from datetime import datetime
import openai
from dotenv import load_dotenv
import logging
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="DataViz Pro Backend",
    description="Advanced data analysis backend with LLM integration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# OpenAI client setup
openai = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')
# In-memory storage (replace with database in production)
datasets = {}
chat_sessions = {}

# Pydantic models
class DatasetInfo(BaseModel):
    filename: str
    rows: int
    columns: int
    numeric_cols: List[str]
    categorical_cols: List[str]
    preview: List[Dict[str, Any]]
    upload_time: datetime

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime

class ChatRequest(BaseModel):
    message: str
    dataset_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    suggestions: List[str] = []

class StatisticsResponse(BaseModel):
    column_stats: Dict[str, Dict[str, float]]
    correlations: Dict[str, float]
    summary: Dict[str, Any]

# Helper functions
def analyze_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze a pandas DataFrame and return metadata"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    # Convert DataFrame to preview format
    preview = df.head(10).fillna("").to_dict('records')
    
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "preview": preview,
        "column_types": df.dtypes.astype(str).to_dict()
    }

def calculate_statistics(df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate comprehensive statistics for the dataset"""
    stats = {}
    
    # Numeric column statistics
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        col_data = df[col].dropna()
        stats[col] = {
            "count": len(col_data),
            "mean": float(col_data.mean()),
            "median": float(col_data.median()),
            "std": float(col_data.std()),
            "min": float(col_data.min()),
            "max": float(col_data.max()),
            "q25": float(col_data.quantile(0.25)),
            "q75": float(col_data.quantile(0.75))
        }
    
    # Correlations
    correlations = {}
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        for i, col1 in enumerate(numeric_cols):
            for j, col2 in enumerate(numeric_cols):
                if i < j:
                    correlations[f"{col1}_vs_{col2}"] = float(corr_matrix.loc[col1, col2])
    
    return {
        "column_stats": stats,
        "correlations": correlations,
        "summary": {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "numeric_columns": len(numeric_cols),
            "categorical_columns": len(df.select_dtypes(include=['object', 'category']).columns),
            "missing_values": df.isnull().sum().to_dict()
        }
    }

async def generate_llm_response(message: str, dataset_context: Optional[Dict] = None) -> str:
    """Generate response using OpenAI's GPT model"""
    try:
        # Build context for the LLM
        system_prompt = """You are a data analysis expert assistant. You help users understand and analyze their datasets. 
        Provide clear, actionable insights and suggestions. Be concise but informative."""
        
        messages = [{"role": "system", "content": system_prompt}]
        
        if dataset_context:
            context_info = f"""
            Dataset Context:
            - Rows: {dataset_context.get('rows', 'Unknown')}
            - Columns: {dataset_context.get('columns', 'Unknown')}
            - Numeric columns: {', '.join(dataset_context.get('numeric_cols', []))}
            - Categorical columns: {', '.join(dataset_context.get('categorical_cols', []))}
            """
            messages.append({"role": "system", "content": context_info})
        
        messages.append({"role": "user", "content": message})
        
        response = await openai.chat.completions.create(
            model="llama3.2:latest",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        logger.error(f"LLM generation error: {str(e)}")
        return generate_fallback_response(message, dataset_context)

def generate_fallback_response(message: str, dataset_context: Optional[Dict] = None) -> str:
    """Generate fallback response when LLM is unavailable"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['summary', 'overview', 'describe']):
        if dataset_context:
            return f"""Here's a summary of your dataset:
            
📊 **Dataset Overview:**
• Total rows: {dataset_context.get('rows', 'Unknown')}
• Total columns: {dataset_context.get('columns', 'Unknown')}
• Numeric columns: {', '.join(dataset_context.get('numeric_cols', []))}
• Categorical columns: {', '.join(dataset_context.get('categorical_cols', []))}

Your data appears to be well-structured and ready for analysis!"""
        else:
            return "Please upload a dataset first so I can provide you with a detailed summary."
    
    elif any(word in message_lower for word in ['chart', 'visualization', 'plot']):
        return """Based on your data, I recommend these visualizations:

📈 **Bar Chart** - Great for comparing categories
📊 **Line Chart** - Perfect for showing trends over time  
🥧 **Pie Chart** - Ideal for showing proportions

You can create these in the Charts section of the application."""
    
    elif any(word in message_lower for word in ['statistics', 'stats', 'analysis']):
        return """I can help you with statistical analysis:

📊 **Available Statistics:**
• Descriptive statistics (mean, median, mode)
• Distribution analysis
• Correlation analysis
• Outlier detection

Visit the Statistics page for detailed calculations!"""
    
    else:
        return """I'm here to help you analyze your data! I can assist with:

🔍 **Data Exploration:** Understanding your dataset structure
📊 **Visualizations:** Recommending appropriate charts
📈 **Statistics:** Explaining statistical concepts
💡 **Insights:** Helping interpret your data

What would you like to explore about your data?"""

# API Routes
@app.get("/")
async def root():
    return {"message": "DataViz Pro Backend API", "version": "1.0.0"}

@app.post("/upload", response_model=Dict[str, Any])
async def upload_file(file: UploadFile = File(...)):
    """Upload and process CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read the uploaded file
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
        
        # Generate unique dataset ID
        dataset_id = f"dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Analyze the dataset
        analysis = analyze_dataframe(df)
        
        # Store dataset info
        dataset_info = DatasetInfo(
            filename=file.filename,
            rows=analysis["rows"],
            columns=analysis["columns"],
            numeric_cols=analysis["numeric_cols"],
            categorical_cols=analysis["categorical_cols"],
            preview=analysis["preview"],
            upload_time=datetime.now()
        )
        
        datasets[dataset_id] = {
            "info": dataset_info,
            "dataframe": df,
            "analysis": analysis
        }
        
        return {
            "dataset_id": dataset_id,
            "filename": file.filename,
            "rows": analysis["rows"],
            "columns": analysis["columns"],
            "numeric_cols": analysis["numeric_cols"],
            "categorical_cols": analysis["categorical_cols"],
            "preview": analysis["preview"]
        }
        
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")

@app.get("/datasets/{dataset_id}/statistics", response_model=StatisticsResponse)
async def get_statistics(dataset_id: str):
    """Get comprehensive statistics for a dataset"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        df = datasets[dataset_id]["dataframe"]
        stats = calculate_statistics(df)
        
        return StatisticsResponse(
            column_stats=stats["column_stats"],
            correlations=stats["correlations"],
            summary=stats["summary"]
        )
        
    except Exception as e:
        logger.error(f"Statistics calculation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error calculating statistics: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat_with_data(request: ChatRequest):
    """Chat with AI about the dataset"""
    try:
        dataset_context = None
        if request.dataset_id and request.dataset_id in datasets:
            dataset_context = datasets[request.dataset_id]["analysis"]
        
        # Generate response using LLM
        response = await generate_llm_response(request.message, dataset_context)
        
        # Generate suggestions based on the message
        suggestions = []
        message_lower = request.message.lower()
        
        if 'chart' in message_lower or 'visualization' in message_lower:
            suggestions = [
                "Create a bar chart to compare categories",
                "Try a line chart for trend analysis",
                "Use a pie chart for proportional data"
            ]
        elif 'statistics' in message_lower or 'analysis' in message_lower:
            suggestions = [
                "Check correlation between variables",
                "Look for outliers in your data",
                "Examine distribution patterns"
            ]
        else:
            suggestions = [
                "Ask about data summary",
                "Request visualization recommendations",
                "Inquire about statistical insights"
            ]
        
        return ChatResponse(response=response, suggestions=suggestions)
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@app.get("/datasets/{dataset_id}/chart-data")
async def get_chart_data(dataset_id: str, chart_type: str = "bar"):
    """Get data formatted for specific chart types"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        df = datasets[dataset_id]["dataframe"]
        analysis = datasets[dataset_id]["analysis"]
        
        # Get first categorical and numeric column for basic charting
        cat_col = analysis["categorical_cols"][0] if analysis["categorical_cols"] else None
        num_col = analysis["numeric_cols"][0] if analysis["numeric_cols"] else None
        
        if not cat_col or not num_col:
            raise HTTPException(status_code=400, detail="Dataset needs both categorical and numeric columns")
        
        if chart_type == "bar":
            # Group by categorical column and sum numeric values
            chart_data = df.groupby(cat_col)[num_col].sum().reset_index()
            return {
                "data": chart_data.to_dict('records'),
                "x_key": cat_col,
                "y_key": num_col
            }
        
        elif chart_type == "line":
            # For line charts, use data as-is or aggregate if needed
            chart_data = df[[cat_col, num_col]].head(20)
            return {
                "data": chart_data.to_dict('records'),
                "x_key": cat_col,
                "y_key": num_col
            }
        
        elif chart_type == "pie":
            # Group by categorical column for pie chart
            chart_data = df.groupby(cat_col)[num_col].sum().reset_index()
            return {
                "data": chart_data.to_dict('records'),
                "name_key": cat_col,
                "value_key": num_col
            }
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported chart type")
            
    except Exception as e:
        logger.error(f"Chart data error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating chart data: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "datasets_count": len(datasets)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)