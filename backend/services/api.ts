const API_BASE_URL = 'http://localhost:8000';

export interface DatasetInfo{
  dataset_id: string;
  filename: string;
  rows: number;
  columns: number;
  numeric_cols: string[];
  categorical_cols: string[];
  preview: any[];
}

export interface StatisticsResponse {
  column_stats: Record<string, {
    count: number;
    mean: number;
    median: number;
    std: number;
    min: number;
    max: number;
    q25: number;
    q75: number;
  }>;
  correlations: Record<string, number>;
  summary: {
    total_rows: number;
    total_columns: number;
    numeric_columns: number;
    categorical_columns: number;
    missing_values: Record<string, number>;
  };
}

export interface ChatResponse {
  response: string;
  suggestions: string[];
}

export interface ChartDataResponse {
  data: any[];
  x_key: string;
  y_key?: string;
  name_key?: string;
  value_key?: string;
}

class ApiService {
  async uploadFile(file: File): Promise<DatasetInfo> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
  }

  async getStatistics(datasetId: string): Promise<StatisticsResponse> {
    const response = await fetch(`${API_BASE_URL}/datasets/${datasetId}/statistics`);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get statistics');
    }

    return response.json();
  }

  async chat(message: string, datasetId?: string): Promise<ChatResponse> {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message,
        dataset_id: datasetId,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Chat failed');
    }

    return response.json();
  }

  async getChartData(datasetId: string, chartType: string = 'bar'): Promise<ChartDataResponse> {
    const response = await fetch(`${API_BASE_URL}/datasets/${datasetId}/chart-data?chart_type=${chartType}`);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get chart data');
    }

    return response.json();
  }

  async healthCheck(): Promise<{ status: string; datasets_count: number }> {
    const response = await fetch(`${API_BASE_URL}/health`);
    return response.json();
  }
}

export const apiService = new ApiService();