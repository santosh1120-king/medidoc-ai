import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { ScrollArea } from "./components/ui/scroll-area";
import { Separator } from "./components/ui/separator";
import { FileText, Upload, Brain, Heart, AlertTriangle, Lightbulb, Target, TrendingUp, Trash2, Download } from "lucide-react";
import { toast } from "sonner";
import { Toaster } from "./components/ui/sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [analyses, setAnalyses] = useState([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);
  const [loadingAnalyses, setLoadingAnalyses] = useState(false);

  // Fetch all analyses on component mount
  useEffect(() => {
    fetchAnalyses();
  }, []);

  const fetchAnalyses = async () => {
    setLoadingAnalyses(true);
    try {
      const response = await axios.get(`${API}/analyses`);
      setAnalyses(response.data);
    } catch (error) {
      console.error("Error fetching analyses:", error);
      toast.error("Failed to load previous analyses");
    } finally {
      setLoadingAnalyses(false);
    }
  };

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
      if (!allowedTypes.includes(file.type)) {
        toast.error("Please select a PDF, DOCX, or TXT file");
        return;
      }
      setSelectedFile(file);
      toast.success(`Selected: ${file.name}`);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      toast.error("Please select a file first");
      return;
    }

    setAnalyzing(true);
    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await axios.post(`${API}/analyze-document`, formData, {
        headers: {
          "Content-Type": "multipart/form-data"
        }
      });

      toast.success("Document analyzed successfully!");
      setSelectedAnalysis(response.data);
      fetchAnalyses(); // Refresh the analyses list
      setSelectedFile(null);
      
      // Reset file input
      const fileInput = document.getElementById("file-upload");
      if (fileInput) fileInput.value = "";

    } catch (error) {
      console.error("Error analyzing document:", error);
      toast.error(error.response?.data?.detail || "Failed to analyze document");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDeleteAnalysis = async (analysisId) => {
    try {
      await axios.delete(`${API}/analysis/${analysisId}`);
      toast.success("Analysis deleted successfully");
      fetchAnalyses();
      if (selectedAnalysis && selectedAnalysis.id === analysisId) {
        setSelectedAnalysis(null);
      }
    } catch (error) {
      console.error("Error deleting analysis:", error);
      toast.error("Failed to delete analysis");
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  const renderAnalysisSection = (title, items, icon) => {
    if (!items || items.length === 0) return null;
    
    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-lg">
            {icon}
            {title}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2">
            {items.map((item, index) => (
              <li key={index} className="flex items-start gap-2">
                <div className="w-2 h-2 bg-emerald-500 rounded-full mt-2 flex-shrink-0" />
                <span className="text-gray-700">{item}</span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-teal-50 to-cyan-50">
      <Toaster />
      
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-emerald-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-emerald-100 rounded-lg">
                <Heart className="w-6 h-6 text-emerald-600" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">MediDocs AI</h1>
                <p className="text-sm text-gray-600">Health Document Analysis</p>
              </div>
            </div>
            <Badge variant="outline" className="bg-emerald-50 text-emerald-700 border-emerald-200">
              Powered by Gemini 1.5 Pro
            </Badge>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Left Panel - Upload and History */}
          <div className="lg:col-span-1 space-y-6">
            
            {/* Upload Section */}
            <Card className="bg-white/60 backdrop-blur-sm border-emerald-100">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="w-5 h-5" />
                  Upload Document
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="border-2 border-dashed border-emerald-200 rounded-lg p-6 text-center hover:border-emerald-300 transition-colors">
                  <FileText className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
                  <p className="text-sm text-gray-600 mb-2">
                    Drop your health document here or click to browse
                  </p>
                  <p className="text-xs text-gray-400 mb-4">
                    Supports PDF, DOCX, and TXT files
                  </p>
                  <input
                    id="file-upload"
                    type="file"
                    accept=".pdf,.docx,.txt"
                    onChange={handleFileSelect}
                    className="hidden"
                    data-testid="file-upload-input"
                  />
                  <Button
                    onClick={() => document.getElementById("file-upload").click()}
                    variant="outline"
                    className="border-emerald-200 text-emerald-700 hover:bg-emerald-50"
                    data-testid="select-file-btn"
                  >
                    Select File
                  </Button>
                </div>
                
                {selectedFile && (
                  <div className="flex items-center gap-2 p-3 bg-emerald-50 rounded-lg">
                    <FileText className="w-4 h-4 text-emerald-600" />
                    <span className="text-sm text-emerald-800 flex-1">{selectedFile.name}</span>
                  </div>
                )}

                <Button
                  onClick={handleAnalyze}
                  disabled={!selectedFile || analyzing}
                  className="w-full bg-emerald-600 hover:bg-emerald-700 text-white"
                  data-testid="analyze-btn"
                >
                  {analyzing ? (
                    <>
                      <Brain className="w-4 h-4 mr-2 animate-pulse" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <Brain className="w-4 h-4 mr-2" />
                      Analyze Document
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>

            {/* Analysis History */}
            <Card className="bg-white/60 backdrop-blur-sm border-emerald-100">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="w-5 h-5" />
                  Analysis History
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-64">
                  {loadingAnalyses ? (
                    <div className="text-center text-gray-500 py-8">Loading...</div>
                  ) : analyses.length > 0 ? (
                    <div className="space-y-2">
                      {analyses.map((analysis) => (
                        <div
                          key={analysis.id}
                          className={`p-3 rounded-lg cursor-pointer transition-colors border ${
                            selectedAnalysis?.id === analysis.id
                              ? "bg-emerald-100 border-emerald-200"
                              : "bg-gray-50 border-gray-100 hover:bg-gray-100"
                          }`}
                          onClick={() => setSelectedAnalysis(analysis)}
                          data-testid={`analysis-item-${analysis.id}`}
                        >
                          <div className="flex items-start justify-between">
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium text-gray-900 truncate">
                                {analysis.filename}
                              </p>
                              <p className="text-xs text-gray-500">
                                {formatDate(analysis.timestamp)}
                              </p>
                            </div>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleDeleteAnalysis(analysis.id);
                              }}
                              className="ml-2 text-red-600 hover:text-red-700 hover:bg-red-50"
                              data-testid={`delete-analysis-${analysis.id}`}
                            >
                              <Trash2 className="w-3 h-3" />
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center text-gray-500 py-8">
                      No analyses yet. Upload a document to get started.
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>

          {/* Right Panel - Analysis Results */}
          <div className="lg:col-span-2">
            {selectedAnalysis ? (
              <div className="space-y-6">
                
                {/* Analysis Header */}
                <Card className="bg-white/60 backdrop-blur-sm border-emerald-100">
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div>
                        <CardTitle className="text-xl">{selectedAnalysis.filename}</CardTitle>
                        <p className="text-gray-600 mt-1">
                          Analyzed on {formatDate(selectedAnalysis.timestamp)}
                        </p>
                      </div>
                      <Badge className="bg-emerald-100 text-emerald-800">
                        {selectedAnalysis.file_type.includes('pdf') ? 'PDF' : 
                         selectedAnalysis.file_type.includes('word') ? 'DOCX' : 'TXT'}
                      </Badge>
                    </div>
                  </CardHeader>
                </Card>

                {/* Analysis Summary */}
                <Card className="bg-white/60 backdrop-blur-sm border-emerald-100">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="w-5 h-5 text-emerald-600" />
                      Executive Summary
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 leading-relaxed" data-testid="analysis-summary">
                      {selectedAnalysis.analysis_summary}
                    </p>
                  </CardContent>
                </Card>

                {/* Analysis Tabs */}
                <Tabs defaultValue="insights" className="w-full">
                  <TabsList className="grid w-full grid-cols-5 bg-white/60">
                    <TabsTrigger value="insights" data-testid="insights-tab">Insights</TabsTrigger>
                    <TabsTrigger value="tips" data-testid="tips-tab">Tips</TabsTrigger>
                    <TabsTrigger value="recommendations" data-testid="recommendations-tab">Recommendations</TabsTrigger>
                    <TabsTrigger value="risks" data-testid="risks-tab">Risks</TabsTrigger>
                    <TabsTrigger value="findings" data-testid="findings-tab">Findings</TabsTrigger>
                  </TabsList>

                  <TabsContent value="insights" className="space-y-4 mt-6">
                    {renderAnalysisSection(
                      "Key Medical Insights",
                      selectedAnalysis.key_insights,
                      <TrendingUp className="w-5 h-5 text-blue-600" />
                    )}
                  </TabsContent>

                  <TabsContent value="tips" className="space-y-4 mt-6">
                    {renderAnalysisSection(
                      "Health Tips & Guidance",
                      selectedAnalysis.health_tips,
                      <Lightbulb className="w-5 h-5 text-yellow-600" />
                    )}
                  </TabsContent>

                  <TabsContent value="recommendations" className="space-y-4 mt-6">
                    {renderAnalysisSection(
                      "Medical Recommendations",
                      selectedAnalysis.recommendations,
                      <Target className="w-5 h-5 text-green-600" />
                    )}
                  </TabsContent>

                  <TabsContent value="risks" className="space-y-4 mt-6">
                    {renderAnalysisSection(
                      "Risk Assessments",
                      selectedAnalysis.risk_assessments,
                      <AlertTriangle className="w-5 h-5 text-red-600" />
                    )}
                  </TabsContent>

                  <TabsContent value="findings" className="space-y-4 mt-6">
                    {renderAnalysisSection(
                      "Important Findings",
                      selectedAnalysis.important_findings,
                      <Heart className="w-5 h-5 text-pink-600" />
                    )}
                  </TabsContent>
                </Tabs>
              </div>
            ) : (
              <Card className="bg-white/60 backdrop-blur-sm border-emerald-100 h-96 flex items-center justify-center">
                <div className="text-center">
                  <Brain className="w-16 h-16 text-emerald-400 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    Welcome to MediDocs AI
                  </h3>
                  <p className="text-gray-600 mb-6 max-w-md">
                    Upload a health document to get comprehensive AI-powered analysis, insights, and recommendations.
                  </p>
                  <div className="flex flex-wrap justify-center gap-2">
                    <Badge variant="outline" className="bg-emerald-50 text-emerald-700">Summaries</Badge>
                    <Badge variant="outline" className="bg-blue-50 text-blue-700">Medical Insights</Badge>
                    <Badge variant="outline" className="bg-yellow-50 text-yellow-700">Health Tips</Badge>
                    <Badge variant="outline" className="bg-red-50 text-red-700">Risk Assessment</Badge>
                  </div>
                </div>
              </CardContent>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;