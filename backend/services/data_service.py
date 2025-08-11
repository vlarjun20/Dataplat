import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
import logging

from ..models import (
    StatisticalSummary, CorrelationAnalysis, OutlierAnalysis, 
    DataQualityReport, DataInsight, ChartConfiguration
)

logger = logging.getLogger(__name__)

class DataAnalysisService:
    def __init__(self):
        self.scaler = StandardScaler()
    
    def analyze_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive dataset analysis"""
        try:
            analysis = {
                "basic_info": self._get_basic_info(df),
                "column_analysis": self._analyze_columns(df),
                "statistical_summary": self._calculate_statistics(df),
                "correlations": self._analyze_correlations(df),
                "outliers": self._detect_outliers(df),
                "data_quality": self._assess_data_quality(df),
                "insights": self._generate_automatic_insights(df)
            }
            return analysis
        except Exception as e:
            logger.error(f"Dataset analysis error: {str(e)}")
            raise
    
    def _get_basic_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get basic dataset information"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "numeric_cols": numeric_cols,
            "categorical_cols": categorical_cols,
            "datetime_cols": datetime_cols,
            "memory_usage": df.memory_usage(deep=True).sum(),
            "dtypes": df.dtypes.astype(str).to_dict()
        }
    
    def _analyze_columns(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Analyze each column individually"""
        column_analysis = {}
        
        for col in df.columns:
            col_data = df[col]
            analysis = {
                "dtype": str(col_data.dtype),
                "null_count": col_data.isnull().sum(),
                "null_percentage": (col_data.isnull().sum() / len(df)) * 100,
                "unique_count": col_data.nunique(),
                "unique_percentage": (col_data.nunique() / len(df)) * 100
            }
            
            if pd.api.types.is_numeric_dtype(col_data):
                analysis.update({
                    "min": col_data.min(),
                    "max": col_data.max(),
                    "mean": col_data.mean(),
                    "median": col_data.median(),
                    "std": col_data.std(),
                    "zeros_count": (col_data == 0).sum(),
                    "negative_count": (col_data < 0).sum()
                })
            else:
                analysis.update({
                    "most_frequent": col_data.mode().iloc[0] if not col_data.mode().empty else None,
                    "most_frequent_count": col_data.value_counts().iloc[0] if not col_data.empty else 0,
                    "sample_values": col_data.dropna().unique()[:5].tolist()
                })
            
            column_analysis[col] = analysis
        
        return column_analysis
    
    def _calculate_statistics(self, df: pd.DataFrame) -> Dict[str, StatisticalSummary]:
        """Calculate comprehensive statistics for numeric columns"""
        stats_summary = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = df[col].dropna()
            
            if len(col_data) > 0:
                stats_summary[col] = StatisticalSummary(
                    count=len(col_data),
                    mean=float(col_data.mean()),
                    std=float(col_data.std()),
                    min=float(col_data.min()),
                    q25=float(col_data.quantile(0.25)),
                    median=float(col_data.median()),
                    q75=float(col_data.quantile(0.75)),
                    max=float(col_data.max()),
                    mode=float(col_data.mode().iloc[0]) if not col_data.mode().empty else None,
                    skewness=float(stats.skew(col_data)),
                    kurtosis=float(stats.kurtosis(col_data))
                )
        
        return stats_summary
    
    def _analyze_correlations(self, df: pd.DataFrame) -> CorrelationAnalysis:
        """Analyze correlations between numeric variables"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if len(numeric_df.columns) < 2:
            return CorrelationAnalysis(
                correlation_matrix={},
                strong_correlations=[],
                correlation_insights=["Not enough numeric columns for correlation analysis"]
            )
        
        # Calculate correlation matrix
        corr_matrix = numeric_df.corr()
        corr_dict = {}
        for col in corr_matrix.columns:
            corr_dict[col] = corr_matrix[col].to_dict()
        
        # Find strong correlations (|r| > 0.7)
        strong_correlations = []
        for i, col1 in enumerate(corr_matrix.columns):
            for j, col2 in enumerate(corr_matrix.columns):
                if i < j:  # Avoid duplicates
                    corr_value = corr_matrix.loc[col1, col2]
                    if abs(corr_value) > 0.7:
                        strong_correlations.append({
                            "variable1": col1,
                            "variable2": col2,
                            "correlation": float(corr_value),
                            "strength": "strong" if abs(corr_value) > 0.8 else "moderate"
                        })
        
        # Generate insights
        insights = []
        if strong_correlations:
            insights.append(f"Found {len(strong_correlations)} strong correlations in the data")
            for corr in strong_correlations[:3]:  # Top 3
                direction = "positive" if corr["correlation"] > 0 else "negative"
                insights.append(f"{corr['variable1']} and {corr['variable2']} have a {direction} correlation ({corr['correlation']:.2f})")
        else:
            insights.append("No strong correlations found between variables")
        
        return CorrelationAnalysis(
            correlation_matrix=corr_dict,
            strong_correlations=strong_correlations,
            correlation_insights=insights
        )
    
    def _detect_outliers(self, df: pd.DataFrame) -> List[OutlierAnalysis]:
        """Detect outliers in numeric columns using IQR method"""
        outlier_analyses = []
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = df[col].dropna()
            
            if len(col_data) > 0:
                Q1 = col_data.quantile(0.25)
                Q3 = col_data.quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
                outlier_indices = outliers.index.tolist()
                
                outlier_analyses.append(OutlierAnalysis(
                    column=col,
                    outlier_count=len(outliers),
                    outlier_percentage=(len(outliers) / len(col_data)) * 100,
                    outlier_indices=outlier_indices,
                    method="IQR"
                ))
        
        return outlier_analyses
    
    def _assess_data_quality(self, df: pd.DataFrame) -> DataQualityReport:
        """Assess overall data quality"""
        missing_values = df.isnull().sum().to_dict()
        duplicate_rows = df.duplicated().sum()
        
        # Check for data type issues
        data_type_issues = []
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if numeric data is stored as string
                try:
                    pd.to_numeric(df[col].dropna().head(100))
                    data_type_issues.append(f"Column '{col}' might be numeric but stored as text")
                except:
                    pass
        
        # Get outlier information
        outliers = self._detect_outliers(df)
        
        # Calculate quality score
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isnull().sum().sum()
        quality_score = max(0, (total_cells - missing_cells - duplicate_rows) / total_cells * 100)
        
        return DataQualityReport(
            missing_values=missing_values,
            duplicate_rows=int(duplicate_rows),
            data_types_issues=data_type_issues,
            outliers=outliers,
            quality_score=float(quality_score)
        )
    
    def _generate_automatic_insights(self, df: pd.DataFrame) -> List[DataInsight]:
        """Generate automatic insights about the dataset"""
        insights = []
        
        # Dataset size insight
        if len(df) > 10000:
            insights.append(DataInsight(
                type="summary",
                title="Large Dataset",
                description=f"This is a substantial dataset with {len(df):,} rows. Consider sampling for initial exploration.",
                confidence=0.9,
                affected_columns=[]
            ))
        
        # Missing data insight
        missing_percentage = (df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100
        if missing_percentage > 10:
            insights.append(DataInsight(
                type="quality",
                title="Significant Missing Data",
                description=f"Dataset has {missing_percentage:.1f}% missing values. Consider data cleaning strategies.",
                confidence=0.8,
                affected_columns=df.columns[df.isnull().any()].tolist()
            ))
        
        # Correlation insight
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) >= 2:
            corr_matrix = df[numeric_cols].corr()
            max_corr = corr_matrix.abs().unstack().sort_values(ascending=False)
            max_corr = max_corr[max_corr < 1.0].iloc[0]  # Exclude self-correlation
            
            if max_corr > 0.8:
                insights.append(DataInsight(
                    type="correlation",
                    title="Strong Correlation Detected",
                    description=f"Found strong correlation ({max_corr:.2f}) between variables. This might indicate redundancy or interesting relationships.",
                    confidence=0.7,
                    affected_columns=numeric_cols.tolist()[:2],
                    visualization_suggestion="scatter"
                ))
        
        return insights
    
    def prepare_chart_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for specific chart types"""
        try:
            if config.chart_type == "bar":
                return self._prepare_bar_chart_data(df, config)
            elif config.chart_type == "line":
                return self._prepare_line_chart_data(df, config)
            elif config.chart_type == "pie":
                return self._prepare_pie_chart_data(df, config)
            elif config.chart_type == "scatter":
                return self._prepare_scatter_chart_data(df, config)
            elif config.chart_type == "histogram":
                return self._prepare_histogram_data(df, config)
            else:
                raise ValueError(f"Unsupported chart type: {config.chart_type}")
        except Exception as e:
            logger.error(f"Chart data preparation error: {str(e)}")
            raise
    
    def _prepare_bar_chart_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for bar charts"""
        if config.y_column:
            # Aggregate numeric data by category
            if config.aggregation == "sum":
                chart_data = df.groupby(config.x_column)[config.y_column].sum().reset_index()
            elif config.aggregation == "mean":
                chart_data = df.groupby(config.x_column)[config.y_column].mean().reset_index()
            elif config.aggregation == "count":
                chart_data = df.groupby(config.x_column)[config.y_column].count().reset_index()
            else:
                chart_data = df.groupby(config.x_column)[config.y_column].sum().reset_index()
        else:
            # Count occurrences
            chart_data = df[config.x_column].value_counts().reset_index()
            chart_data.columns = [config.x_column, 'count']
            config.y_column = 'count'
        
        return {
            "data": chart_data.to_dict('records'),
            "x_key": config.x_column,
            "y_key": config.y_column,
            "chart_type": "bar"
        }
    
    def _prepare_line_chart_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for line charts"""
        # Sort by x-axis for proper line connection
        chart_data = df[[config.x_column, config.y_column]].sort_values(config.x_column)
        
        return {
            "data": chart_data.to_dict('records'),
            "x_key": config.x_column,
            "y_key": config.y_column,
            "chart_type": "line"
        }
    
    def _prepare_pie_chart_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for pie charts"""
        if config.y_column:
            chart_data = df.groupby(config.x_column)[config.y_column].sum().reset_index()
        else:
            chart_data = df[config.x_column].value_counts().reset_index()
            chart_data.columns = [config.x_column, 'count']
            config.y_column = 'count'
        
        return {
            "data": chart_data.to_dict('records'),
            "name_key": config.x_column,
            "value_key": config.y_column,
            "chart_type": "pie"
        }
    
    def _prepare_scatter_chart_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for scatter plots"""
        chart_data = df[[config.x_column, config.y_column]].dropna()
        
        result = {
            "data": chart_data.to_dict('records'),
            "x_key": config.x_column,
            "y_key": config.y_column,
            "chart_type": "scatter"
        }
        
        if config.color_column:
            result["color_key"] = config.color_column
        if config.size_column:
            result["size_key"] = config.size_column
            
        return result
    
    def _prepare_histogram_data(self, df: pd.DataFrame, config: ChartConfiguration) -> Dict[str, Any]:
        """Prepare data for histograms"""
        col_data = df[config.x_column].dropna()
        
        # Create bins
        bins = np.histogram_bin_edges(col_data, bins='auto')
        hist, _ = np.histogram(col_data, bins=bins)
        
        # Create chart data
        chart_data = []
        for i in range(len(hist)):
            chart_data.append({
                "bin_start": float(bins[i]),
                "bin_end": float(bins[i+1]),
                "count": int(hist[i]),
                "bin_center": float((bins[i] + bins[i+1]) / 2)
            })
        
        return {
            "data": chart_data,
            "x_key": "bin_center",
            "y_key": "count",
            "chart_type": "histogram"
        }