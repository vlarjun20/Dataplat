import React, { useState, useRef } from 'react';
import { Upload, FileText, AlertCircle, CheckCircle } from 'lucide-react';
import { apiService, DatasetInfo } from '../../backend/services/api';

interface UploadPageProps {
  setData: (data: DatasetInfo) => void;
  isDark: boolean;
}

const UploadPage: React.FC<UploadPageProps> = ({ setData, isDark }) => {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [uploadedData, setUploadedData] = useState<DatasetInfo | null>(null);
  const [errorMessage, setErrorMessage] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.csv')) {
      setErrorMessage('Please upload a CSV file');
      setUploadStatus('error');
      return;
    }

    setUploading(true);
    setUploadStatus('idle');
    setErrorMessage('');

    try {
      const result = await apiService.uploadFile(file);
      setData(result);
      setUploadedData(result);
      setUploadStatus('success');
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : 'Upload failed');
      setUploadStatus('error');
    } finally {
      setUploading(false);
    }
  };

  const onButtonClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Upload Your Dataset
          </h1>
          <p className={`text-lg ${isDark ? 'text-gray-300' : 'text-gray-600'}`}>
            Upload a CSV file to start analyzing and visualizing your data
          </p>
        </div>

        <div className={`max-w-2xl mx-auto p-8 rounded-2xl border-2 border-dashed transition-all duration-300 ${
          dragActive
            ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
            : isDark
            ? 'border-gray-600 bg-gray-800'
            : 'border-gray-300 bg-white'
        }`}>
          <div
            className="text-center cursor-pointer"
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={onButtonClick}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              onChange={handleChange}
              className="hidden"
            />

            <div className="mb-6">
              {uploading ? (
                <div className="w-16 h-16 mx-auto bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center animate-pulse">
                  <Upload className="w-8 h-8 text-white animate-bounce" />
                </div>
              ) : (
                <div className={`w-16 h-16 mx-auto rounded-full flex items-center justify-center ${
                  uploadStatus === 'success'
                    ? 'bg-green-100 dark:bg-green-900/30'
                    : uploadStatus === 'error'
                    ? 'bg-red-100 dark:bg-red-900/30'
                    : 'bg-gradient-to-br from-blue-500 to-purple-600'
                }`}>
                  {uploadStatus === 'success' ? (
                    <CheckCircle className="w-8 h-8 text-green-600" />
                  ) : uploadStatus === 'error' ? (
                    <AlertCircle className="w-8 h-8 text-red-600" />
                  ) : (
                    <Upload className="w-8 h-8 text-white" />
                  )}
                </div>
              )}
            </div>

            <h3 className="text-xl font-semibold mb-2">
              {uploading
                ? 'Processing your file...'
                : uploadStatus === 'success'
                ? 'File uploaded successfully!'
                : uploadStatus === 'error'
                ? 'Upload failed'
                : 'Drop your CSV file here'
              }
            </h3>

            <p className={`mb-6 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>
              {uploadStatus === 'error'
                ? errorMessage || 'Please make sure you\'re uploading a valid CSV file'
                : 'or click to browse files'
              }
            </p>

            {!uploading && uploadStatus !== 'success' && (
              <button className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-6 py-3 rounded-lg font-semibold hover:shadow-lg transform hover:scale-105 transition-all duration-200">
                Choose File
              </button>
            )}
          </div>
        </div>

        {uploadStatus === 'success' && (
          <div className={`mt-8 p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center space-x-3 mb-4">
              <FileText className="w-6 h-6 text-blue-600" />
              <h3 className="text-lg font-semibold">File Details</h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Filename</p>
                <p className="font-medium">{uploadedData?.filename}</p>
              </div>
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Rows</p>
                <p className="font-medium">{uploadedData?.rows} rows</p>
              </div>
              <div>
                <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Columns</p>
                <p className="font-medium">{uploadedData?.columns} columns</p>
              </div>
            </div>
            <div className="mt-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Numeric Columns</p>
                  <p className="font-medium">{uploadedData?.numeric_cols.join(', ') || 'None'}</p>
                </div>
                <div>
                  <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Categorical Columns</p>
                  <p className="font-medium">{uploadedData?.categorical_cols.join(', ') || 'None'}</p>
                </div>
              </div>
            </div>
            <div className="mt-4 p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
              <p className="text-green-800 dark:text-green-300 text-sm">
                ✅ Your data is ready! Navigate to Charts, Statistics, or Chat to explore your dataset.
              </p>
            </div>
          </div>
        )}

        {uploadedData && (
          <div className={`mt-8 p-6 rounded-xl ${
            isDark ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'
          }`}>
            <div className="flex items-center space-x-3 mb-4">
              <FileText className="w-6 h-6 text-purple-600" />
              <h3 className="text-lg font-semibold">Data Preview</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className={`border-b ${isDark ? 'border-gray-700' : 'border-gray-200'}`}>
                    {uploadedData.preview.length > 0 && Object.keys(uploadedData.preview[0]).map((key) => (
                      <th key={key} className={`text-left py-2 px-3 font-medium ${
                        isDark ? 'text-gray-300' : 'text-gray-700'
                      }`}>
                        {key}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {uploadedData.preview.slice(0, 5).map((row, index) => (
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
        )}
      </div>
    </div>
  );
};

export default UploadPage;