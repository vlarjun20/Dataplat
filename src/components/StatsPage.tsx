import React from 'react';
import { useState, useEffect } from 'react';
import { TrendingUp, BarChart3, PieChart, Activity } from 'lucide-react';
import { apiService, DatasetInfo, StatisticsResponse } from  '../../backend/services/api';

interface StatsPageProps {
  data: DatasetInfo | null;
  isDark: boolean;
}

const StatsPage: React.FC<StatsPageProps> = ({ data, isDark }) => {
  const [statistics, setStatistics] = useState<StatisticsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');

  useEffect(() => {
    if (data?.dataset_id) {
      loadStatistics();
    }
  }, [data]);

  const loadStatistics = async () => {
    if (!data?.dataset_id) return;
    
    setLoading(true);
    setError('');
    
    try {
      const result = await apiService.getStatistics(data.dataset_id);
      setStatistics(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load statistics');
    } finally {
      setLoading(false);
    }
  };

  if (!data || !data.numeric_cols?.length) {
    return (
      <div className="min-h-screen p-6 flex items-center justify-center">
        <div className={`text-center p-8 rounded-2xl ${
          isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
        }`}>
          <TrendingUp className={`w-16 h-16 mx-auto mb-4 ${isDark ? 'text-gray-400' : 'text-gray-500'}`} />
          <h2 className="text-2xl font-bold mb-2">No Data Available</h2>
          <p className={isDark ? 'text-gray-400' : 'text-gray-600'}>
            Please upload a valid dataset first to view statistics.
          </p>
        </div>
      </div>
    );
  }

  const overallStats = {
    totalRows: data.rows,
    numericColumns: data.numeric_cols.length,
    categoricalColumns: data.categorical_cols.length,
    totalColumns: data.numeric_cols.length + data.categorical_cols.length,
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Statistical Analysis
          </h1>
          <p className={`text-lg ${isDark ? 'text-gray-300' : 'text-gray-600'}`}>
            Comprehensive statistical insights from your dataset
          </p>
        </div>

        {/* Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Total Rows</p>
                <p className="text-2xl font-bold text-blue-600">{overallStats.totalRows}</p>
              </div>
              <BarChart3 className="w-8 h-8 text-blue-600" />
            </div>
          </div>

          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Total Columns</p>
                <p className="text-2xl font-bold text-purple-600">{overallStats.totalColumns}</p>
              </div>
              <PieChart className="w-8 h-8 text-purple-600" />
            </div>
          </div>

          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Numeric Columns</p>
                <p className="text-2xl font-bold text-green-600">{overallStats.numericColumns}</p>
              </div>
              <TrendingUp className="w-8 h-8 text-green-600" />
            </div>
          </div>

          <div className={`p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Categorical Columns</p>
                <p className="text-2xl font-bold text-orange-600">{overallStats.categoricalColumns}</p>
              </div>
              <Activity className="w-8 h-8 text-orange-600" />
            </div>
          </div>
        </div>

        {/* Detailed Statistics */}
        {loading && (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        )}

        {error && (
          <div className="text-center py-12 text-red-500">Error: {error}</div>
        )}

        <div className="space-y-6">
          {statistics && data.numeric_cols.map((column: string) => {
            const stats = statistics.column_stats[column];
            if (!stats) return null;

            return (
              <div key={column} className={`p-6 rounded-xl ${
                isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
              }`}>
                <h3 className="text-xl font-semibold mb-6 flex items-center">
                  <TrendingUp className="w-5 h-5 mr-2 text-blue-600" />
                  {column} Statistics
                </h3>
                
                <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>COUNT</p>
                    <p className="text-lg font-bold text-blue-600">{stats.count}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>MEAN</p>
                    <p className="text-lg font-bold text-purple-600">{stats.mean.toFixed(2)}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>MEDIAN</p>
                    <p className="text-lg font-bold text-green-600">{stats.median.toFixed(2)}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>MIN</p>
                    <p className="text-lg font-bold text-orange-600">{stats.min.toFixed(2)}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>MAX</p>
                    <p className="text-lg font-bold text-red-600">{stats.max.toFixed(2)}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>STD DEV</p>
                    <p className="text-lg font-bold text-indigo-600">{stats.std.toFixed(2)}</p>
                  </div>
                  
                  <div className={`p-4 rounded-lg ${
                    isDark ? 'bg-gray-900/50' : 'bg-gray-50'
                  }`}>
                    <p className={`text-xs font-medium ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Q25</p>
                    <p className="text-lg font-bold text-teal-600">{stats.q25.toFixed(2)}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Data Sample */}
        <div className={`mt-8 p-6 rounded-xl ${
          isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
        }`}>
          <h3 className="text-xl font-semibold mb-4">Data Sample</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className={`border-b ${isDark ? 'border-gray-700' : 'border-gray-200'}`}>
                  {data.preview.length > 0 && Object.keys(data.preview[0]).map((key) => (
                    <th key={key} className={`text-left py-3 px-4 font-medium ${
                      isDark ? 'text-gray-300' : 'text-gray-700'
                    }`}>
                      {key}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.preview.slice(0, 5).map((row: any, index: number) => (
                  <tr key={index} className={`border-b ${isDark ? 'border-gray-700' : 'border-gray-200'}`}>
                    {Object.values(row).map((value: any, i) => (
                      <td key={i} className={`py-3 px-4 ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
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
  );
};

export default StatsPage;