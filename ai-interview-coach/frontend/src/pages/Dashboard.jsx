import React, { useState, useEffect, useRef } from 'react';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  TrendingUp, 
  BookOpen, 
  AlertCircle, 
  Award, 
  Loader2, 
  ChevronDown, 
  ChevronUp, 
  FileUp, 
  Sparkles, 
  ArrowRight,
  ListTodo,
  Calendar,
  Code2,
  HelpCircle
} from 'lucide-react';
import apiClient from '../services/api';

export default function Dashboard() {
  // States
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadingResume, setUploadingResume] = useState(false);
  const [resumeId, setResumeId] = useState(null);
  
  const [jobText, setJobText] = useState('');
  const [jobId, setJobId] = useState(null);
  
  const [analyzing, setAnalyzing] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  const [activeTab, setActiveTab] = useState('overview');
  const [expandedQuestion, setExpandedQuestion] = useState(null);
  
  const fileInputRef = useRef(null);

  // Load latest report on mount
  useEffect(() => {
    const fetchLatestReport = async () => {
      try {
        const response = await apiClient.get('/report/user/reports');
        if (response.data && response.data.length > 0) {
          // Take the latest report (highest ID or last element)
          const latest = response.data[response.data.length - 1];
          setReport(latest);
          setResumeId(latest.resume_id);
          setJobId(latest.job_description_id);
          // Set active tab to overview initially
          setActiveTab('overview');
        }
      } catch (err) {
        console.error("Failed to load existing reports:", err);
      }
    };
    fetchLatestReport();
  }, []);

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      processFile(selectedFile);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      processFile(droppedFile);
    }
  };

  const processFile = (selectedFile) => {
    const allowedExtensions = ['.pdf', '.docx'];
    const ext = selectedFile.name.substring(selectedFile.name.lastIndexOf('.')).toLowerCase();
    if (!allowedExtensions.includes(ext)) {
      setError("Unsupported file format. Supported extensions: .pdf, .docx");
      setSuccess('');
      return;
    }
    if (selectedFile.size > 10 * 1024 * 1024) {
      setError("File exceeds maximum allowed size of 10MB.");
      setSuccess('');
      return;
    }
    setFile(selectedFile);
    setError('');
    uploadResume(selectedFile);
  };

  const uploadResume = async (selectedFile) => {
    setUploadingResume(true);
    setResumeId(null);
    setError('');
    setSuccess('');
    
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await apiClient.post('/resume/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setResumeId(response.data.id);
      setSuccess(`Resume "${selectedFile.name}" uploaded successfully!`);
    } catch (err) {
      console.error("Resume upload failed:", err);
      const msg = err.response?.data?.detail || err.message || "Failed to upload resume.";
      setError(msg);
    } finally {
      setUploadingResume(false);
    }
  };

  const handleAnalyzeClick = async () => {
    if (!resumeId) {
      setError("Please upload your resume first.");
      setSuccess('');
      return;
    }
    if (!jobText.trim()) {
      setError("Please paste a target job description.");
      setSuccess('');
      return;
    }

    setAnalyzing(true);
    setError('');
    setSuccess('');

    try {
      // 1. Upload Job Description
      const jobResponse = await apiClient.post('/job/upload', {
        raw_text: jobText,
        title: "Target Job Role"
      });
      const uploadedJobId = jobResponse.data.id;
      setJobId(uploadedJobId);

      // 2. Run analysis
      const analysisResponse = await apiClient.post('/analysis/run', {
        resume_id: resumeId,
        job_description_id: uploadedJobId
      });
      setReport(analysisResponse.data);
      setSuccess("Analysis executed successfully! View the reports below.");
      setActiveTab('overview');
    } catch (err) {
      console.error("Analysis execution failed:", err);
      const msg = err.response?.data?.detail || err.message || "Failed to run analysis.";
      setError(msg);
    } finally {
      setAnalyzing(false);
    }
  };

  const toggleQuestion = (idx) => {
    setExpandedQuestion(expandedQuestion === idx ? null : idx);
  };

  const handleDownloadReport = () => {
    if (!report) return;

    const data = JSON.stringify(report, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `interview_coach_report_${report.id || Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  // Helper component for SVG circle progress
  const CircularProgress = ({ percentage, strokeColor, label }) => {
    const radius = 36;
    const circumference = 2 * Math.PI * radius;
    const strokeDashoffset = circumference - (percentage / 100) * circumference;
    
    return (
      <div className="flex flex-col items-center justify-center bg-slate-950/20 p-4 rounded-2xl border border-slate-800/40">
        <div className="relative w-20 h-20">
          <svg className="w-full h-full transform -rotate-90">
            <circle
              cx="40"
              cy="40"
              r={radius}
              className="stroke-slate-800"
              strokeWidth="6"
              fill="transparent"
            />
            <circle
              cx="40"
              cy="40"
              r={radius}
              className={`transition-all duration-1000 ease-out ${strokeColor}`}
              strokeWidth="6"
              fill="transparent"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
            />
          </svg>
          <div className="absolute inset-0 flex items-center justify-center flex-col">
            <span className="text-xl font-bold font-display text-white">{percentage}</span>
          </div>
        </div>
        <span className="text-[10px] text-slate-400 mt-2 font-semibold uppercase tracking-wider">{label}</span>
      </div>
    );
  };

  return (
    <div className="space-y-8">
      {/* Header section with profile overview */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold font-display text-white tracking-tight">AI Interview Coach</h1>
          <p className="text-slate-400 mt-1">Accelerate your career preparation with multi-agent intelligence.</p>
        </div>
        <div className="flex items-center gap-3 bg-background-card border border-slate-800 px-4 py-2 rounded-xl">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></div>
          <span className="text-sm text-slate-300 font-medium">All Agents Online</span>
        </div>
      </div>

      {/* Error and Success Banners */}
      {error && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-xl text-rose-400 text-sm flex items-start gap-2.5">
          <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}
      {success && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-emerald-400 text-sm flex items-start gap-2.5">
          <CheckCircle className="w-5 h-5 shrink-0 mt-0.5" />
          <span>{success}</span>
        </div>
      )}

      {/* Main Grid: Upload & Analysis Setup */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Upload Resume Card */}
        <div className="glass-panel p-6 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-32 h-32 bg-primary-500/5 rounded-full blur-2xl group-hover:bg-primary-500/10 transition-all duration-500"></div>
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-primary-500/10 rounded-xl text-primary-400">
              <Upload className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold font-display text-white">1. Resume Upload</h2>
              <p className="text-xs text-slate-400">Supported: PDF, DOCX (Max 10MB)</p>
            </div>
          </div>
          
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept=".pdf,.docx"
            className="hidden"
          />

          <div 
            onClick={handleUploadClick}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`border border-dashed rounded-xl py-10 flex flex-col items-center justify-center cursor-pointer transition-all duration-300 ${
              isDragging 
                ? 'border-primary-500 bg-primary-500/5' 
                : 'border-slate-700 hover:border-primary-500/50 bg-slate-900/30 hover:bg-slate-900/50'
            }`}
          >
            {uploadingResume ? (
              <Loader2 className="w-12 h-12 text-primary-400 animate-spin mb-3" />
            ) : file ? (
              <FileUp className="w-12 h-12 text-primary-400 mb-3 animate-bounce" />
            ) : (
              <FileText className="w-12 h-12 text-slate-500 group-hover:text-primary-400 transition-colors mb-3" />
            )}
            <span className="text-sm text-slate-300 font-medium">
              {uploadingResume ? "Uploading file..." : file ? file.name : "Click to select files or drag and drop"}
            </span>
            <span className="text-xs text-slate-500 mt-1">
              {resumeId ? "Resume ready for analysis" : "Files are securely parsed using PyPlumber"}
            </span>
          </div>
        </div>

        {/* Job Description Paste Card */}
        <div className="glass-panel p-6 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-32 h-32 bg-accent-teal/5 rounded-full blur-2xl group-hover:bg-accent-teal/10 transition-all duration-500"></div>
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-accent-teal/10 rounded-xl text-accent-teal">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold font-display text-white">2. Job Description</h2>
              <p className="text-xs text-slate-400">Paste the target role description</p>
            </div>
          </div>
          <textarea
            placeholder="Paste the target job description here..."
            value={jobText}
            onChange={(e) => setJobText(e.target.value)}
            disabled={analyzing}
            className="w-full h-32 bg-slate-950/40 border border-slate-800 rounded-xl p-4 text-sm text-slate-300 placeholder-slate-600 focus:outline-none focus:border-accent-teal/50 focus:ring-1 focus:ring-accent-teal/30 resize-none transition-all duration-300 disabled:opacity-50"
          ></textarea>
        </div>
      </div>

      {/* Button to run Multi-Agent Analysis */}
      <div className="flex justify-center">
        <button 
          onClick={handleAnalyzeClick}
          disabled={analyzing || uploadingResume}
          className="px-8 py-4 bg-gradient-to-r from-primary-500 to-accent-purple hover:from-primary-600 hover:to-accent-purple/95 text-white font-semibold rounded-xl shadow-lg shadow-primary-500/20 hover:shadow-neon-blue transition-all duration-300 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:transform-none disabled:shadow-none flex items-center gap-3"
        >
          {analyzing ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>Analyzing Candidate Match...</span>
            </>
          ) : (
            <>
              <Sparkles className="w-5 h-5" />
              <span>Execute Multi-Agent Coach Analysis</span>
            </>
          )}
        </button>
      </div>

      {/* Dynamic Report View or Placeholder */}
      {!report ? (
        /* Analytics Preview Dashboard Grid (Mock/Placeholder State) */
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* ATS Score Card */}
          <div className="glass-panel p-6 rounded-2xl relative">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-slate-400 text-sm font-semibold tracking-wider uppercase">ATS Matching</h3>
              <Award className="w-5 h-5 text-primary-400" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-4xl font-extrabold font-display text-white">--</span>
              <span className="text-slate-500">/ 100</span>
            </div>
            <p className="text-xs text-slate-500 mt-2">Analysis pending. Upload documents above.</p>
          </div>

          {/* Skill Gaps Card */}
          <div className="glass-panel p-6 rounded-2xl relative">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-slate-400 text-sm font-semibold tracking-wider uppercase">Missing Skills</h3>
              <AlertCircle className="w-5 h-5 text-accent-rose" />
            </div>
            <div className="text-slate-500 text-sm py-2">
              Pending skills gap comparison...
            </div>
            <p className="text-xs text-slate-500 mt-2">Analyzes required keywords vs. resume skills.</p>
          </div>

          {/* Roadmap Progress Card */}
          <div className="glass-panel p-6 rounded-2xl relative">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-slate-400 text-sm font-semibold tracking-wider uppercase">Preparation Steps</h3>
              <BookOpen className="w-5 h-5 text-accent-teal" />
            </div>
            <div className="text-slate-500 text-sm py-2">
              Pending roadmap generation...
            </div>
            <p className="text-xs text-slate-500 mt-2">Customized week-by-week technical curriculum.</p>
          </div>
        </div>
      ) : (
        /* Full Premium Dynamic Report Section */
        <div className="space-y-8 animate-fadeIn">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <h3 className="text-slate-400 text-xs font-bold tracking-wider uppercase">Final Report</h3>
              <h4 className="text-2xl font-extrabold text-white mt-2 font-display">Dashboard Summary</h4>
              <p className="text-sm text-slate-500 mt-1">Review ATS, skills, interview prep, and roadmap.</p>
            </div>
            <button
              onClick={handleDownloadReport}
              className="inline-flex items-center gap-2 px-5 py-3 rounded-2xl bg-slate-900/80 border border-slate-700 text-sm font-semibold text-white hover:bg-slate-800 transition-all duration-200"
            >
              Download Report
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>

          {/* Report Top Metrics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="glass-panel p-6 rounded-2xl flex items-center justify-between">
              <div>
                <h3 className="text-slate-400 text-xs font-bold tracking-wider uppercase">Analysis Overview</h3>
                <h4 className="text-xl font-extrabold text-white mt-1.5 font-display">Score Summary</h4>
                <p className="text-xs text-slate-500 mt-1">Generated matching indices</p>
              </div>
              <div className="flex gap-4">
                <CircularProgress 
                  percentage={report.ats_score} 
                  strokeColor="stroke-primary-500 animate-pulse-slow" 
                  label="ATS Score" 
                />
                <CircularProgress 
                  percentage={report.match_percentage} 
                  strokeColor="stroke-accent-teal" 
                  label="Match Ratio" 
                />
              </div>
            </div>

            <div className="glass-panel p-6 rounded-2xl relative flex flex-col justify-between overflow-hidden">
              <div className="absolute top-0 right-0 w-24 h-24 bg-accent-rose/5 rounded-full blur-xl"></div>
              <div>
                <h3 className="text-slate-400 text-xs font-bold tracking-wider uppercase">Gap Count</h3>
                <h4 className="text-4xl font-extrabold text-white mt-3 font-display">
                  {report.missing_keywords.length + report.missing_skills.length}
                </h4>
              </div>
              <p className="text-xs text-slate-500 mt-2">
                Found {report.missing_keywords.length} keyword gaps & {report.missing_skills.length} missing skill areas.
              </p>
            </div>

            <div className="glass-panel p-6 rounded-2xl relative flex flex-col justify-between overflow-hidden">
              <div className="absolute top-0 right-0 w-24 h-24 bg-accent-purple/5 rounded-full blur-xl"></div>
              <div>
                <h3 className="text-slate-400 text-xs font-bold tracking-wider uppercase">Improvements</h3>
                <h4 className="text-4xl font-extrabold text-white mt-3 font-display">
                  {report.improvement_suggestions.length}
                </h4>
              </div>
              <p className="text-xs text-slate-500 mt-2">
                Action items recommended to boost your profile match.
              </p>
            </div>
          </div>

          {/* Detailed Report Tabs Section */}
          <div className="glass-panel rounded-3xl overflow-hidden">
            {/* Tabs Headers */}
            <div className="flex border-b border-slate-800 bg-slate-950/20">
              <button
                onClick={() => setActiveTab('overview')}
                className={`flex-1 py-4 text-center text-sm font-semibold transition-all duration-200 flex items-center justify-center gap-2 ${
                  activeTab === 'overview'
                    ? 'text-primary-400 border-b-2 border-primary-500 bg-primary-500/5'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <TrendingUp className="w-4 h-4" />
                <span>Overview & Gaps</span>
              </button>
              <button
                onClick={() => setActiveTab('questions')}
                className={`flex-1 py-4 text-center text-sm font-semibold transition-all duration-200 flex items-center justify-center gap-2 ${
                  activeTab === 'questions'
                    ? 'text-primary-400 border-b-2 border-primary-500 bg-primary-500/5'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <HelpCircle className="w-4 h-4" />
                <span>Interview Prep</span>
              </button>
              <button
                onClick={() => setActiveTab('roadmap')}
                className={`flex-1 py-4 text-center text-sm font-semibold transition-all duration-200 flex items-center justify-center gap-2 ${
                  activeTab === 'roadmap'
                    ? 'text-primary-400 border-b-2 border-primary-500 bg-primary-500/5'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <BookOpen className="w-4 h-4" />
                <span>Learning Roadmap</span>
              </button>
            </div>

            {/* Tabs Contents */}
            <div className="p-6 md:p-8">
              {activeTab === 'overview' && (
                <div className="space-y-8 animate-fadeIn">
                  {/* Missing Skills & Keywords */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {/* Keywords */}
                    <div className="space-y-4">
                      <h4 className="text-base font-bold text-white flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-accent-teal"></span>
                        <span>Missing Resume Keywords</span>
                      </h4>
                      <div className="flex flex-wrap gap-2.5">
                        {report.missing_keywords.length > 0 ? (
                          report.missing_keywords.map((kw, idx) => (
                            <span 
                              key={idx} 
                              className="px-3.5 py-1.5 bg-slate-900 border border-slate-800 hover:border-accent-teal/30 text-slate-300 rounded-xl text-xs font-semibold font-mono tracking-wide hover:-translate-y-0.5 transition-all duration-200"
                            >
                              {kw}
                            </span>
                          ))
                        ) : (
                          <span className="text-slate-500 text-sm italic">No missing keywords detected! Excellent profile mapping.</span>
                        )}
                      </div>
                    </div>

                    {/* Skills */}
                    <div className="space-y-4">
                      <h4 className="text-base font-bold text-white flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-accent-rose"></span>
                        <span>Core Skill Gaps</span>
                      </h4>
                      <div className="flex flex-wrap gap-2.5">
                        {report.missing_skills.length > 0 ? (
                          report.missing_skills.map((skill, idx) => (
                            <span 
                              key={idx} 
                              className="px-3.5 py-1.5 bg-slate-900 border border-slate-800 hover:border-accent-rose/30 text-slate-300 rounded-xl text-xs font-semibold font-mono tracking-wide hover:-translate-y-0.5 transition-all duration-200"
                            >
                              {skill}
                            </span>
                          ))
                        ) : (
                          <span className="text-slate-500 text-sm italic">No core skill gaps detected. You are ready to apply!</span>
                        )}
                      </div>
                    </div>
                  </div>

                  <hr className="border-slate-800" />

                  {/* Suggestions */}
                  <div className="space-y-4">
                    <h4 className="text-base font-bold text-white flex items-center gap-2">
                      <ListTodo className="w-5 h-5 text-primary-400" />
                      <span>Actionable Profile Suggestions</span>
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {report.improvement_suggestions.map((suggestion, idx) => (
                        <div key={idx} className="flex gap-4 p-4 bg-slate-950/20 border border-slate-800/60 rounded-xl hover:border-slate-800 transition-colors">
                          <div className="p-2 bg-emerald-500/10 rounded-lg text-emerald-400 shrink-0 self-start">
                            <CheckCircle className="w-4 h-4" />
                          </div>
                          <p className="text-sm text-slate-300 leading-relaxed font-medium">{suggestion}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'questions' && (
                <div className="space-y-8 animate-fadeIn">
                  {/* Technical Questions */}
                  <div className="space-y-4">
                    <h4 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2">
                      <Code2 className="w-5 h-5 text-accent-teal" />
                      <span>Role-Specific Technical Questions</span>
                    </h4>
                    <div className="space-y-4">
                      {report.technical_questions.map((item, idx) => {
                        const isExpanded = expandedQuestion === `tech-${idx}`;
                        return (
                          <div key={idx} className="bg-slate-950/20 border border-slate-800/60 rounded-xl overflow-hidden hover:border-slate-800 transition-colors">
                            <button
                              onClick={() => toggleQuestion(`tech-${idx}`)}
                              className="w-full p-4 text-left flex justify-between items-center gap-4 text-slate-200 hover:text-white transition-colors"
                            >
                              <span className="text-sm font-semibold">{item.q}</span>
                              {isExpanded ? <ChevronUp className="w-4 h-4 shrink-0 text-slate-400" /> : <ChevronDown className="w-4 h-4 shrink-0 text-slate-400" />}
                            </button>
                            {isExpanded && (
                              <div className="px-4 pb-4 animate-slideDown">
                                <div className="p-4 bg-slate-950/40 rounded-xl border border-slate-800/80 text-sm text-slate-300 leading-relaxed animate-fadeIn">
                                  <strong className="text-accent-teal font-display block mb-1 text-xs uppercase tracking-wider">Answer Guide / Key Concepts:</strong>
                                  {item.a_guide}
                                </div>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* HR Questions */}
                  <div className="space-y-4">
                    <h4 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2">
                      <HelpCircle className="w-5 h-5 text-accent-purple" />
                      <span>Behavioral & HR Prep Questions</span>
                    </h4>
                    <div className="space-y-4">
                      {report.hr_questions.map((item, idx) => {
                        const isExpanded = expandedQuestion === `hr-${idx}`;
                        return (
                          <div key={idx} className="bg-slate-950/20 border border-slate-800/60 rounded-xl overflow-hidden hover:border-slate-800 transition-colors">
                            <button
                              onClick={() => toggleQuestion(`hr-${idx}`)}
                              className="w-full p-4 text-left flex justify-between items-center gap-4 text-slate-200 hover:text-white transition-colors"
                            >
                              <span className="text-sm font-semibold">{item.q}</span>
                              {isExpanded ? <ChevronUp className="w-4 h-4 shrink-0 text-slate-400" /> : <ChevronDown className="w-4 h-4 shrink-0 text-slate-400" />}
                            </button>
                            {isExpanded && (
                              <div className="px-4 pb-4 animate-slideDown">
                                <div className="p-4 bg-slate-950/40 rounded-xl border border-slate-800/80 text-sm text-slate-300 leading-relaxed animate-fadeIn">
                                  <strong className="text-accent-purple font-display block mb-1 text-xs uppercase tracking-wider">Answer Guide / Evaluation Criteria:</strong>
                                  {item.a_guide}
                                </div>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'roadmap' && (
                <div className="space-y-6 animate-fadeIn">
                  <h4 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2 mb-6">
                    <Calendar className="w-5 h-5 text-accent-teal" />
                    <span>Curated Week-by-Week Learning Roadmap</span>
                  </h4>
                  <div className="relative border-l-2 border-slate-800 ml-4 pl-6 space-y-6">
                    {Object.entries(report.learning_roadmap).map(([week, details], idx) => (
                      <div key={week} className="relative group">
                        {/* Timeline dot */}
                        <div className="absolute -left-[31px] top-1 w-3.5 h-3.5 rounded-full bg-accent-teal border-4 border-slate-950 group-hover:bg-primary-400 transition-colors"></div>
                        <div className="p-4 bg-slate-950/20 border border-slate-800/60 rounded-2xl hover:border-slate-800 transition-all duration-300">
                          <h4 className="text-sm font-bold text-white font-display mb-1">{week}</h4>
                          <p className="text-xs text-slate-300 leading-relaxed">{details}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
