from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class ChartType(str, Enum):
    BAR = "bar"
    LINE = "line"
    PIE = "pie"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"

class DataType(str, Enum):
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    DATETIME = "datetime"
    BOOLEAN = "boolean"

class ColumnInfo(BaseModel):
    name: str
    data_type: DataType
    null_count: int
    unique_count: int
    sample_values: List[Any] = []

class DatasetMetadata(BaseModel):
    id: str
    filename: str
    upload_time: datetime
    file_size: int
    rows: int
    columns: int
    column_info: List[ColumnInfo]
    numeric_cols: List[str]
    categorical_cols: List[str]
    datetime_cols: List[str] = []

class StatisticalSummary(BaseModel):
    count: int
    mean: Optional[float] = None
    std: Optional[float] = None
    min: Optional[float] = None
    q25: Optional[float] = None
    median: Optional[float] = None
    q75: Optional[float] = None
    max: Optional[float] = None
    mode: Optional[Any] = None
    skewness: Optional[float] = None
    kurtosis: Optional[float] = None

class CorrelationAnalysis(BaseModel):
    correlation_matrix: Dict[str, Dict[str, float]]
    strong_correlations: List[Dict[str, Any]]
    correlation_insights: List[str]

class OutlierAnalysis(BaseModel):
    column: str
    outlier_count: int
    outlier_percentage: float
    outlier_indices: List[int]
    method: str = "IQR"

class DataQualityReport(BaseModel):
    missing_values: Dict[str, int]
    duplicate_rows: int
    data_types_issues: List[str]
    outliers: List[OutlierAnalysis]
    quality_score: float

class ChartConfiguration(BaseModel):
    chart_type: ChartType
    x_column: str
    y_column: Optional[str] = None
    color_column: Optional[str] = None
    size_column: Optional[str] = None
    aggregation: Optional[str] = "sum"
    filters: Dict[str, Any] = {}

class ChatContext(BaseModel):
    dataset_id: Optional[str] = None
    current_analysis: Optional[str] = None
    user_intent: Optional[str] = None
    conversation_history: List[Dict[str, str]] = []

class LLMRequest(BaseModel):
    message: str
    context: ChatContext
    max_tokens: int = 500
    temperature: float = 0.7

class LLMResponse(BaseModel):
    response: str
    confidence: float
    suggestions: List[str]
    follow_up_questions: List[str]
    analysis_recommendations: List[str] = []

class DataInsight(BaseModel):
    type: str  # "correlation", "outlier", "trend", "pattern"
    title: str
    description: str
    confidence: float
    affected_columns: List[str]
    visualization_suggestion: Optional[ChartType] = None

class AnalysisReport(BaseModel):
    dataset_id: str
    generated_at: datetime
    summary: str
    key_insights: List[DataInsight]
    statistical_summary: Dict[str, StatisticalSummary]
    correlations: CorrelationAnalysis
    data_quality: DataQualityReport
    recommendations: List[str]

class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)