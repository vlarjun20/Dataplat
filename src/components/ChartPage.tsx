import React, { useState, useEffect } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { BarChart3, LineChart as LineChartIcon, PieChart as PieChartIcon, Activity } from 'lucide-react';
import { apiService, DatasetInfo, ChartDataResponse } from  '../../backend/services/api';

interface ChartPageProps {
  data: DatasetInfo | null;
  isDark: boolean;
}

const ChartPage: React.FC<ChartPageProps> = ({ data, isDark }) => {
  const [chartType, setChartType] = useState('Bar');
  const [chartData, setChartData] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [chartConfig, setChartConfig] = useState<ChartDataResponse | null>(null);

  useEffect(() => {
    if (data?.dataset_id) {
      loadChartData(chartType.toLowerCase());
    }
  }, [data, chartType]);

  const loadChartData = async (type: string) => {
    if (!data?.dataset_id) return;
    
    setLoading(true);
    setError('');
    
    try {
      const result = await apiService.getChartData(data.dataset_id, type);
      setChartData(result.data);
      setChartConfig(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load chart data');
    } finally {
      setLoading(false);
    }
  };

  if (!data || !data.numeric_cols?.length || !data.categorical_cols?.length) {
    return (
      <div className="min-h-screen p-6 flex items-center justify-center">
        <div className={`text-center p-8 rounded-2xl ${
          isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
        }`}>
          <BarChart3 className={`w-16 h-16 mx-auto mb-4 ${isDark ? 'text-gray-400' : 'text-gray-500'}`} />
          <h2 className="text-2xl font-bold mb-2">No Data Available</h2>
          <p className={isDark ? 'text-gray-400' : 'text-gray-600'}>
            Please upload a valid dataset first to view charts.
          </p>
        </div>
      </div>
    );
  }

  const chartTypes = [
    { value: 'Bar', label: 'Bar Chart', icon: BarChart3 },
    { value: 'Line', label: 'Line Chart', icon: LineChartIcon },
    { value: 'Pie', label: 'Pie Chart', icon: PieChartIcon },
  ];

  const colors = ['#3B82F6', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444'];

  const renderChart = () => {
    if (loading) return <div className="flex items-center justify-center h-96"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div></div>;
    if (error) return <div className="flex items-center justify-center h-96 text-red-500">Error: {error}</div>;
    if (!chartData.length || !chartConfig) return <div className="flex items-center justify-center h-96 text-gray-500">No data available</div>;

    switch (chartType) {
      case 'Bar':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={isDark ? '#374151' : '#E5E7EB'} />
              <XAxis 
                dataKey={chartConfig.x_key} 
                stroke={isDark ? '#9CA3AF' : '#6B7280'}
                fontSize={12}
              />
              <YAxis 
                stroke={isDark ? '#9CA3AF' : '#6B7280'}
                fontSize={12}
              />
              <Tooltip 
                contentStyle={{
                  backgroundColor: isDark ? '#1F2937' : '#FFFFFF',
                  border: `1px solid ${isDark ? '#374151' : '#E5E7EB'}`,
                  borderRadius: '8px',
                  color: isDark ? '#F9FAFB' : '#111827'
                }}
              />
              <Legend />
              <Bar dataKey={chartConfig.y_key} fill="#3B82F6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        );

      case 'Line':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={isDark ? '#374151' : '#E5E7EB'} />
              <XAxis 
                dataKey={chartConfig.x_key} 
                stroke={isDark ? '#9CA3AF' : '#6B7280'}
                fontSize={12}
              />
              <YAxis 
                stroke={isDark ? '#9CA3AF' : '#6B7280'}
                fontSize={12}
              />
              <Tooltip 
                contentStyle={{
                  backgroundColor: isDark ? '#1F2937' : '#FFFFFF',
                  border: `1px solid ${isDark ? '#374151' : '#E5E7EB'}`,
                  borderRadius: '8px',
                  color: isDark ? '#F9FAFB' : '#111827'
                }}
              />
              <Legend />
              <Line 
                type="monotone" 
                dataKey={chartConfig.y_key} 
                stroke="#8B5CF6" 
                strokeWidth={3}
                dot={{ fill: '#8B5CF6', strokeWidth: 2, r: 6 }}
                activeDot={{ r: 8, stroke: '#8B5CF6', strokeWidth: 2 }}
              />
            </LineChart>
          </ResponsiveContainer>
        );

      case 'Pie':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <PieChart>
              <Pie
                data={chartData}
                dataKey={chartConfig.value_key || chartConfig.y_key}
                nameKey={chartConfig.name_key || chartConfig.x_key}
                cx="50%"
                cy="50%"
                outerRadius={120}
                innerRadius={40}
                paddingAngle={2}
                label={({ name, percent }) => `${name} ${((percent ?? 0) * 100).toFixed(0)}%`}
              >
                {chartData.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{
                  backgroundColor: isDark ? '#1F2937' : '#FFFFFF',
                  border: `1px solid ${isDark ? '#374151' : '#E5E7EB'}`,
                  borderRadius: '8px',
                  color: isDark ? '#F9FAFB' : '#111827'
                }}
              />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Data Visualization
          </h1>
          <p className={`text-lg ${isDark ? 'text-gray-300' : 'text-gray-600'}`}>
            Explore your data through interactive charts and visualizations
          </p>
        </div>

        <div className={`p-6 rounded-2xl mb-6 ${
          isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
        }`}>
          <div className="flex flex-wrap gap-3 mb-6">
            {chartTypes.map((type) => {
              const Icon = type.icon;
              return (
                <button
                  key={type.value}
                  onClick={() => setChartType(type.value)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
                    chartType === type.value
                      ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg'
                      : isDark
                      ? 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span>{type.label}</span>
                </button>
              );
            })}
          </div>

          <div className={`p-4 rounded-xl ${
            isDark ? 'bg-gray-900/50' : 'bg-gray-50'
          }`}>
            {renderChart()}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <h3 className="text-lg font-semibold mb-4 flex items-center">
              <Activity className="w-5 h-5 mr-2 text-blue-600" />
              Chart Information
            </h3>
            <div className="space-y-3">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Chart Type</p>
                <p className="font-medium">{chartType} Chart</p>
              </div>
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>X-Axis</p>
                <p className="font-medium">{chartConfig?.x_key || 'N/A'}</p>
              </div>
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Y-Axis</p>
                <p className="font-medium">{chartConfig?.y_key || chartConfig?.value_key || 'N/A'}</p>
              </div>
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Data Points</p>
                <p className="font-medium">{chartData.length} records</p>
              </div>
            </div>
          </div>

          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <h3 className="text-lg font-semibold mb-4">Data Preview</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className={`border-b ${isDark ? 'border-gray-700' : 'border-gray-200'}`}>
                    {chartData.length > 0 && Object.keys(chartData[0]).map((key) => (
                      <th key={key} className={`text-left py-2 px-3 font-medium ${
                        isDark ? 'text-gray-300' : 'text-gray-700'
                      }`}>
                        {key}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {chartData.slice(0, 3).map((row, index) => (
                    <tr key={index} className={`border-b ${isDark ? 'border-gray-700' : 'border-gray-200'}`}>
                      {Object.values(row).map((value: any, i) => (
                        <td key={i} className={`py-2 px-3 ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                          {value}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChartPage;