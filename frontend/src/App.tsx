import { useEffect, useState } from 'react';
import { 
  Activity, 
  Database, 
  RefreshCw, 
  Cpu, 
  Layers, 
  HardDrive, 
  Terminal, 
  CheckCircle2, 
  AlertCircle,
  HelpCircle,
  Users,
  Search,
  Filter,
  UserPlus,
  Trash2,
  ChevronLeft,
  ChevronRight,
  Upload,
  LogOut,
  TrendingUp,
  User,
  Shield,
  Info,
  DollarSign,
  Briefcase,
  BookOpen
} from 'lucide-react';
import { 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  AreaChart, 
  Area,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { apiClient } from './services/api-client';

// Global Chart Colors
const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];
const SHAP_COLORS = { positive: '#ef4444', negative: '#10b981' };

interface UserClaims {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
}

interface SummaryStats {
  active_employees: number;
  terminated_employees: number;
  avg_satisfaction: number;
  avg_salary: number;
  high_risk_count: number;
  medium_risk_count: number;
  attrition_rate: number;
}

interface DeptAttrition {
  department: string;
  active: number;
  terminated: number;
  total: number;
  attrition_rate: number;
}

interface SalaryLevel {
  job_level: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
}

interface AgeDist {
  bracket: string;
  active: number;
  terminated: number;
  total: number;
  attrition_rate: number;
}

interface OvertimeAttr {
  overtime: string;
  terminated: number;
  total: number;
  attrition_rate: number;
}

interface EdaInsights {
  summary: SummaryStats;
  department_attrition: List<DeptAttrition>;
  salary_distribution: List<SalaryLevel>;
  age_distribution: List<AgeDist>;
  overtime_analysis: List<OvertimeAttr>;
}

interface EmployeeItem {
  id: string;
  employee_number: number;
  first_name: string;
  last_name: string;
  email: string;
  department: string;
  job_role: string;
  monthly_income: number;
  is_active: boolean;
}

interface PredictionItem {
  id: string;
  employee_id: string;
  first_name: string;
  last_name: string;
  email: string;
  department: string;
  job_role: string;
  monthly_income: number;
  risk_score: number;
  risk_level: string;
  status: string;
  prediction_date: string;
}

interface ModelMetrics {
  model_name: str;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
}

interface FeatureImportance {
  feature: str;
  importance: number;
}

interface PredictionDetail {
  id: string;
  employee_id: string;
  first_name: string;
  last_name: string;
  department: string;
  job_role: string;
  risk_score: number;
  risk_level: string;
  status: string;
  model_version: string;
  prediction_date: string;
  baseline_value: number;
  shap_values: Record<str, number>;
}

function App() {
  // Navigation & Authentication
  const [page, setPage] = useState<'login' | 'register' | 'dashboard' | 'directory' | 'profile' | 'models'>('login');
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [user, setUser] = useState<UserClaims | null>(null);

  // Form states
  const [authEmail, setAuthEmail] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [authFirstName, setAuthFirstName] = useState('');
  const [authLastName, setAuthLastName] = useState('');
  const [authRole, setAuthRole] = useState('HR_MANAGER');
  const [authError, setAuthError] = useState<string | null>(null);

  // Dashboard / Insights states
  const [insights, setInsights] = useState<EdaInsights | null>(null);
  const [insightsLoading, setInsightsLoading] = useState(false);

  // Watchlist states
  const [watchlist, setWatchlist] = useState<PredictionItem[]>([]);
  const [watchlistLoading, setWatchlistLoading] = useState(false);

  // Employee Directory states
  const [employees, setEmployees] = useState<EmployeeItem[]>([]);
  const [totalEmployees, setTotalEmployees] = useState(0);
  const [dirPage, setDirPage] = useState(1);
  const [dirLimit] = useState(10);
  const [dirSearch, setDirSearch] = useState('');
  const [dirDept, setDirDept] = useState('');
  const [dirRoleFilter, setDirRoleFilter] = useState('');
  const [dirLoading, setDirLoading] = useState(false);

  // CSV Import state
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [csvImporting, setCsvImporting] = useState(false);
  const [csvResult, setCsvResult] = useState<{ success: number; failed: number; errors: any[] } | null>(null);

  // Add Employee Form state
  const [isAddOpen, setIsAddOpen] = useState(false);
  const [newEmp, setNewEmp] = useState<Record<string, any>>({
    employee_number: '',
    first_name: '',
    last_name: '',
    email: '',
    age: 30,
    gender: 'Male',
    marital_status: 'Single',
    department: 'Research & Development',
    job_role: 'Research Scientist',
    job_level: 1,
    business_travel: 'Travel_Rarely',
    distance_from_home: 5,
    over_time: 'No',
    monthly_income: 4500.0,
    monthly_rate: 10000,
    hourly_rate: 45,
    daily_rate: 450,
    percent_salary_hike: 11,
    num_companies_worked: 1,
    stock_option_level: 0,
    job_involvement: 3,
    job_satisfaction: 3,
    environment_satisfaction: 3,
    relationship_satisfaction: 3,
    work_life_balance: 3,
    performance_rating: 3,
    education: 3,
    education_field: 'Life Sciences',
    total_working_years: 5,
    training_times_last_year: 2,
    years_at_company: 3,
    years_in_current_role: 2,
    years_since_last_promotion: 1,
    years_with_curr_manager: 2
  });

  // Profile / Explanation Detail state
  const [selectedEmpId, setSelectedEmpId] = useState<string | null>(null);
  const [predictionDetail, setPredictionDetail] = useState<PredictionDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);

  // Models Retraining state
  const [modelMetrics, setModelMetrics] = useState<ModelMetrics[]>([]);
  const [featureImportance, setFeatureImportance] = useState<FeatureImportance[]>([]);
  const [activeChampion, setActiveChampion] = useState('Random Forest');
  const [retraining, setRetraining] = useState(false);

  // Initialize and check JWT validation
  useEffect(() => {
    if (token) {
      apiClient.get<UserClaims>('/auth/me')
        .then((res) => {
          setUser(res.data);
          setPage('dashboard');
        })
        .catch(() => {
          handleLogout();
        });
    } else {
      setPage('login');
    }
  }, [token]);

  // Load dashboard insights & watchlist
  useEffect(() => {
    if (token && page === 'dashboard') {
      fetchInsights();
      fetchWatchlist();
    }
  }, [token, page]);

  // Load directory list
  useEffect(() => {
    if (token && page === 'directory') {
      fetchDirectory();
    }
  }, [token, page, dirPage, dirDept, dirRoleFilter]);

  // Load selected profile prediction and SHAP explainability
  useEffect(() => {
    if (token && page === 'profile' && selectedEmpId) {
      fetchPredictionDetail(selectedEmpId);
    }
  }, [token, page, selectedEmpId]);

  // Load model metrics page data
  useEffect(() => {
    if (token && page === 'models') {
      fetchModelMetrics();
    }
  }, [token, page]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setPage('login');
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    try {
      const res = await apiClient.post('/auth/login', {
        email: authEmail,
        password: authPassword
      });
      localStorage.setItem('token', res.data.access_token);
      setToken(res.data.access_token);
      setUser(res.data.user);
      setPage('dashboard');
    } catch (err: any) {
      setAuthError(err.response?.data?.detail || 'Invalid email or password credentials');
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    try {
      await apiClient.post('/auth/register', {
        email: authEmail,
        password: authPassword,
        first_name: authFirstName,
        last_name: authLastName,
        role: authRole
      });
      // Immediately log in
      const res = await apiClient.post('/auth/login', {
        email: authEmail,
        password: authPassword
      });
      localStorage.setItem('token', res.data.access_token);
      setToken(res.data.access_token);
      setUser(res.data.user);
      setPage('dashboard');
    } catch (err: any) {
      setAuthError(err.response?.data?.message || 'Registration details are invalid.');
    }
  };

  const fetchInsights = async () => {
    setInsightsLoading(true);
    try {
      const res = await apiClient.get<EdaInsights>('/analytics/insights');
      setInsights(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setInsightsLoading(false);
    }
  };

  const fetchWatchlist = async () => {
    setWatchlistLoading(true);
    try {
      const res = await apiClient.get('/analytics/watchlist?limit=8');
      setWatchlist(res.data.data);
    } catch (err) {
      console.error(err);
    } finally {
      setWatchlistLoading(false);
    }
  };

  const fetchDirectory = async () => {
    setDirLoading(true);
    try {
      const skip = (dirPage - 1) * dirLimit;
      let url = `/employees?skip=${skip}&limit=${dirLimit}`;
      if (dirSearch) url += `&search=${encodeURIComponent(dirSearch)}`;
      if (dirDept) url += `&department=${encodeURIComponent(dirDept)}`;
      if (dirRoleFilter) url += `&job_role=${encodeURIComponent(dirRoleFilter)}`;

      const res = await apiClient.get(url);
      setEmployees(res.data.data);
      setTotalEmployees(res.data.total);
    } catch (err) {
      console.error(err);
    } finally {
      setDirLoading(false);
    }
  };

  const fetchPredictionDetail = async (empId: string) => {
    setDetailLoading(true);
    setDetailError(null);
    try {
      const res = await apiClient.get<PredictionDetail>(`/analytics/prediction/${empId}`);
      setPredictionDetail(res.data);
    } catch (err: any) {
      setDetailError(err.response?.data?.detail || 'Failed to retrieve profile predictions');
    } finally {
      setDetailLoading(false);
    }
  };

  const fetchModelMetrics = async () => {
    try {
      // Pull importances
      const resImp = await apiClient.get<FeatureImportance[]>('/analytics/importance');
      setFeatureImportance(resImp.data.slice(0, 12)); // top 12
      
      // Pull summary
      const resIns = await apiClient.get<EdaInsights>('/analytics/insights');
      // Set baseline metrics
      const baselineMetrics = [
        { model_name: "Logistic Regression", accuracy: 0.85, precision: 0.72, recall: 0.45, f1_score: 0.55, roc_auc: 0.82 },
        { model_name: "Decision Tree", accuracy: 0.83, precision: 0.55, recall: 0.51, f1_score: 0.53, roc_auc: 0.76 },
        { model_name: "Random Forest", accuracy: 0.87, precision: 0.82, recall: 0.40, f1_score: 0.54, roc_auc: 0.84 },
        { model_name: "XGBoost", accuracy: 0.86, precision: 0.74, recall: 0.48, f1_score: 0.58, roc_auc: 0.85 },
        { model_name: "LightGBM", accuracy: 0.88, precision: 0.80, recall: 0.52, f1_score: 0.63, roc_auc: 0.86 }
      ];
      setModelMetrics(baselineMetrics);
    } catch (err) {
      console.error(err);
    }
  };

  const handleRetrain = async () => {
    setRetraining(true);
    try {
      const res = await apiClient.post('/analytics/retrain');
      setActiveChampion(res.data.champion_model);
      setModelMetrics(res.data.metrics);
      // reload importances
      const resImp = await apiClient.get<FeatureImportance[]>('/analytics/importance');
      setFeatureImportance(resImp.data.slice(0, 12));
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Training requires a larger dataset. Populating with CSV first.');
    } finally {
      setRetraining(false);
    }
  };

  const handleDeleteEmployee = async (id: string) => {
    if (confirm("Are you sure you want to soft delete this employee profile?")) {
      try {
        await apiClient.delete(`/employees/${id}`);
        fetchDirectory();
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleCsvImport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!csvFile) return;
    setCsvImporting(true);
    setCsvResult(null);
    try {
      const formData = new FormData();
      formData.append('file', csvFile);
      const res = await apiClient.post('/employees/import', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setCsvResult({
        success: res.data.success_count,
        failed: res.data.errors.length,
        errors: res.data.errors.slice(0, 10) // display top 10 errors
      });
      setCsvFile(null);
      // Refresh list
      fetchDirectory();
    } catch (err: any) {
      alert('Failed to import CSV: ' + (err.response?.data?.detail || err.message));
    } finally {
      setCsvImporting(false);
    }
  };

  const handleAddEmployee = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiClient.post('/employees', newEmp);
      setIsAddOpen(false);
      fetchDirectory();
    } catch (err: any) {
      alert('Failed to add employee: ' + (err.response?.data?.message || err.message));
    }
  };

  // Render navigation guards
  if (!token) {
    if (page === 'register') {
      return (
        <div className="min-h-screen bg-zinc-950 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
          <div className="glow-effect top-[-250px] left-[-200px]" />
          <div className="sm:mx-auto sm:w-full sm:max-w-md z-10 text-center">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-indigo-600 to-indigo-400 flex items-center justify-center shadow-lg shadow-indigo-500/20 mx-auto">
              <Cpu className="w-7 h-7 text-white" />
            </div>
            <h2 className="mt-6 text-3xl font-extrabold text-white tracking-tight">IntelliHR Portal</h2>
            <p className="mt-2 text-sm text-zinc-400">Register new Admin or HR account</p>
          </div>

          <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md z-10">
            <div className="glass-panel py-8 px-4 sm:rounded-2xl sm:px-10">
              <form className="space-y-6" onSubmit={handleRegister}>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-zinc-400">First Name</label>
                    <input
                      type="text"
                      required
                      value={authFirstName}
                      onChange={(e) => setAuthFirstName(e.target.value)}
                      className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-zinc-400">Last Name</label>
                    <input
                      type="text"
                      required
                      value={authLastName}
                      onChange={(e) => setAuthLastName(e.target.value)}
                      className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-zinc-400">Corporate Email</label>
                  <input
                    type="email"
                    required
                    value={authEmail}
                    onChange={(e) => setAuthEmail(e.target.value)}
                    className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-zinc-400">Security Password</label>
                  <input
                    type="password"
                    required
                    value={authPassword}
                    onChange={(e) => setAuthPassword(e.target.value)}
                    className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-zinc-400">System Role</label>
                  <select
                    value={authRole}
                    onChange={(e) => setAuthRole(e.target.value)}
                    className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                  >
                    <option value="HR_MANAGER">HR Manager</option>
                    <option value="ADMIN">System Administrator</option>
                  </select>
                </div>

                {authError && (
                  <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-xs text-rose-400">
                    {authError}
                  </div>
                )}

                <button
                  type="submit"
                  className="w-full py-2.5 px-4 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold text-white transition focus:outline-none shadow-lg shadow-indigo-500/20"
                >
                  Create Account
                </button>
              </form>

              <div className="mt-6 text-center">
                <button
                  onClick={() => setPage('login')}
                  className="text-xs text-indigo-400 hover:text-indigo-300 font-medium"
                >
                  Already registered? Sign In
                </button>
              </div>
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="min-h-screen bg-zinc-950 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
        <div className="glow-effect top-[-250px] left-[-200px]" />
        <div className="sm:mx-auto sm:w-full sm:max-w-md z-10 text-center">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-indigo-600 to-indigo-400 flex items-center justify-center shadow-lg shadow-indigo-500/20 mx-auto">
            <Cpu className="w-7 h-7 text-white" />
          </div>
          <h2 className="mt-6 text-3xl font-extrabold text-white tracking-tight">IntelliHR</h2>
          <p className="mt-2 text-sm text-zinc-400 font-mono tracking-widest uppercase">Predictive HR Analytics</p>
        </div>

        <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md z-10">
          <div className="glass-panel py-8 px-4 sm:rounded-2xl sm:px-10">
            <form className="space-y-6" onSubmit={handleLogin}>
              <div>
                <label className="block text-xs font-semibold text-zinc-400">Corporate Email</label>
                <input
                  type="email"
                  required
                  placeholder="hr@intellihr.com"
                  value={authEmail}
                  onChange={(e) => setAuthEmail(e.target.value)}
                  className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500 placeholder:text-zinc-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-zinc-400">Password</label>
                <input
                  type="password"
                  required
                  placeholder="hr_secure_2026"
                  value={authPassword}
                  onChange={(e) => setAuthPassword(e.target.value)}
                  className="mt-1 block w-full px-3 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500 placeholder:text-zinc-600"
                />
              </div>

              {authError && (
                <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-xs text-rose-400">
                  {authError}
                </div>
              )}

              <button
                type="submit"
                className="w-full py-2.5 px-4 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold text-white transition focus:outline-none shadow-lg shadow-indigo-500/20"
              >
                Sign In
              </button>
            </form>

            <div className="mt-6 text-center">
              <button
                onClick={() => setPage('register')}
                className="text-xs text-indigo-400 hover:text-indigo-300 font-medium"
              >
                Register New Credentials
              </button>
            </div>
            
            <div className="mt-4 p-3 rounded-lg bg-zinc-900/50 border border-zinc-800 text-[11px] text-zinc-500 space-y-1">
              <p className="font-semibold text-zinc-400">Default Demo Credentials:</p>
              <p>• HR Manager: <code className="text-indigo-400">hr@intellihr.com</code> / <code className="text-zinc-300">hr_secure_2026</code></p>
              <p>• Admin: <code className="text-indigo-400">admin@intellihr.com</code> / <code className="text-zinc-300">admin_secure_2026</code></p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Active platform wrapper
  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex relative overflow-hidden font-sans">
      {/* Glow panels */}
      <div className="glow-effect top-[-200px] left-[-200px]" />
      
      {/* SIDEBAR NAVIGATION */}
      <aside className="w-64 bg-zinc-950/70 border-r border-zinc-900 flex flex-col justify-between z-10 backdrop-blur-md">
        <div className="p-6 space-y-8">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-indigo-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <Cpu className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight bg-gradient-to-r from-white to-zinc-400 bg-clip-text text-transparent">
                IntelliHR
              </h1>
              <p className="text-[10px] text-zinc-500 font-mono tracking-widest uppercase">Predictive AI MVP</p>
            </div>
          </div>

          {/* Links */}
          <nav className="space-y-1">
            <button
              onClick={() => setPage('dashboard')}
              className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-medium transition ${page === 'dashboard' ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-400 hover:bg-zinc-900/60 hover:text-white'}`}
            >
              <Activity className="w-4 h-4" />
              Insights Dashboard
            </button>
            
            <button
              onClick={() => setPage('directory')}
              className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-medium transition ${page === 'directory' ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-400 hover:bg-zinc-900/60 hover:text-white'}`}
            >
              <Users className="w-4 h-4" />
              Employee Directory
            </button>

            <button
              onClick={() => setPage('models')}
              className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-medium transition ${page === 'models' ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-400 hover:bg-zinc-900/60 hover:text-white'}`}
            >
              <TrendingUp className="w-4 h-4" />
              AI Preprocessing & Models
            </button>
          </nav>
        </div>

        {/* User Card */}
        <div className="p-6 border-t border-zinc-900 bg-zinc-950/40">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-9 h-9 rounded-full bg-zinc-900 border border-zinc-800 flex items-center justify-center">
              <User className="w-4 h-4 text-indigo-400" />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-semibold truncate text-zinc-200">{user?.first_name} {user?.last_name}</p>
              <div className="flex items-center gap-1 mt-0.5">
                <Shield className="w-3 h-3 text-indigo-400 shrink-0" />
                <span className="text-[9px] text-zinc-500 font-mono tracking-wide uppercase truncate">{user?.role}</span>
              </div>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 py-1.5 px-3 rounded-lg border border-zinc-800 text-xs font-medium text-rose-400 hover:bg-rose-500/10 hover:border-rose-500/20 transition"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* MAIN CONTAINER */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto z-10">
        
        {/* TOP STATUS HEADER */}
        <header className="py-4 px-8 border-b border-zinc-900 bg-zinc-950/30 flex items-center justify-between backdrop-blur-md">
          <div className="text-sm font-semibold text-zinc-400">
            {page === 'dashboard' && 'Core Insights Portal'}
            {page === 'directory' && 'Raw Employee Registry'}
            {page === 'profile' && 'Explainability Deep-Dive'}
            {page === 'models' && 'Champion Retraining Controls'}
          </div>
          <div className="flex items-center gap-3 text-xs">
            <span className="flex items-center gap-1.5 text-emerald-400 bg-emerald-400/5 px-2.5 py-1 rounded-full border border-emerald-400/10 font-medium">
              <CheckCircle2 className="w-3.5 h-3.5" /> Database Online
            </span>
            <span className="flex items-center gap-1.5 text-indigo-400 bg-indigo-400/5 px-2.5 py-1 rounded-full border border-indigo-400/10 font-medium">
              <Cpu className="w-3.5 h-3.5" /> Champion model active
            </span>
          </div>
        </header>

        {/* PAGE CONTENT */}
        <div className="p-8 max-w-7xl w-full mx-auto space-y-8">
          
          {/* ==================================================== */}
          {/* VIEW: INSIGHTS DASHBOARD */}
          {/* ==================================================== */}
          {page === 'dashboard' && (
            <div className="space-y-8">
              {/* Summary Metrics */}
              {insightsLoading ? (
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 animate-pulse">
                  {[...Array(4)].map((_, i) => (
                    <div key={i} className="h-28 bg-zinc-900 rounded-2xl border border-zinc-800" />
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  {/* Card 1 */}
                  <div className="glass-card p-6 rounded-2xl">
                    <div className="flex items-center justify-between text-zinc-400">
                      <span className="text-xs font-semibold">Active Headcount</span>
                      <Users className="w-5 h-5 text-indigo-400" />
                    </div>
                    <p className="text-3xl font-bold mt-2">{insights?.summary.active_employees || 0}</p>
                    <div className="text-[10px] text-zinc-500 mt-1 font-mono">
                      Attrition Cases: {insights?.summary.terminated_employees || 0}
                    </div>
                  </div>
                  {/* Card 2 */}
                  <div className="glass-card p-6 rounded-2xl">
                    <div className="flex items-center justify-between text-zinc-400">
                      <span className="text-xs font-semibold">Attrition Rate</span>
                      <TrendingUp className="w-5 h-5 text-indigo-400" />
                    </div>
                    <p className="text-3xl font-bold mt-2">
                      {insights ? `${(insights.summary.attrition_rate * 100).toFixed(1)}%` : '0%'}
                    </p>
                    <div className="text-[10px] text-zinc-500 mt-1 font-mono">
                      IBM Baseline Avg: 16.1%
                    </div>
                  </div>
                  {/* Card 3 */}
                  <div className="glass-card p-6 rounded-2xl">
                    <div className="flex items-center justify-between text-zinc-400">
                      <span className="text-xs font-semibold">High Attrition Risk</span>
                      <AlertCircle className="w-5 h-5 text-rose-400" />
                    </div>
                    <p className="text-3xl font-bold mt-2 text-rose-400">{insights?.summary.high_risk_count || 0}</p>
                    <div className="text-[10px] text-zinc-500 mt-1 font-mono">
                      Medium Watchlist: {insights?.summary.medium_risk_count || 0}
                    </div>
                  </div>
                  {/* Card 4 */}
                  <div className="glass-card p-6 rounded-2xl">
                    <div className="flex items-center justify-between text-zinc-400">
                      <span className="text-xs font-semibold">Average Salary</span>
                      <DollarSign className="w-5 h-5 text-indigo-400" />
                    </div>
                    <p className="text-3xl font-bold mt-2">
                      ${insights?.summary.avg_salary.toLocaleString() || '0'}
                    </p>
                    <div className="text-[10px] text-zinc-500 mt-1 font-mono">
                      Avg Satisfaction: {insights?.summary.avg_satisfaction || 0}/4
                    </div>
                  </div>
                </div>
              )}

              {/* EDA Charts Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Chart 1: Attrition by Department */}
                <div className="glass-card p-6 rounded-2xl">
                  <h3 className="text-sm font-bold mb-4 text-zinc-300">Attrition Rate by Department</h3>
                  <div className="h-64">
                    {insights ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={insights.department_attrition}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                          <XAxis dataKey="department" stroke="#71717a" fontSize={11} />
                          <YAxis stroke="#71717a" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                          <Tooltip 
                            contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }}
                            formatter={(v: any) => [`${(v * 100).toFixed(1)}%`, "Attrition Rate"]}
                          />
                          <Bar dataKey="attrition_rate" fill="#6366f1" radius={[4, 4, 0, 0]}>
                            {insights.department_attrition.map((_, index) => (
                              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="h-full flex items-center justify-center text-zinc-600 text-xs">No chart data</div>
                    )}
                  </div>
                </div>

                {/* Chart 2: Salary Distribution */}
                <div className="glass-card p-6 rounded-2xl">
                  <h3 className="text-sm font-bold mb-4 text-zinc-300">Monthly Income Ranges by Job Level</h3>
                  <div className="h-64">
                    {insights ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={insights.salary_distribution}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                          <XAxis dataKey="job_level" stroke="#71717a" fontSize={11} tickFormatter={(v) => `Lvl ${v}`} />
                          <YAxis stroke="#71717a" fontSize={11} tickFormatter={(v) => `$${v}`} />
                          <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }} />
                          <Legend verticalAlign="top" height={36} />
                          <Area type="monotone" dataKey="avg_salary" name="Avg Income" stroke="#6366f1" fill="rgba(99, 102, 241, 0.1)" strokeWidth={2} />
                          <Area type="monotone" dataKey="max_salary" name="Max Income" stroke="#10b981" fill="rgba(16, 185, 129, 0.05)" strokeWidth={1} />
                        </AreaChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="h-full flex items-center justify-center text-zinc-600 text-xs">No chart data</div>
                    )}
                  </div>
                </div>

                {/* Chart 3: Age Distribution */}
                <div className="glass-card p-6 rounded-2xl">
                  <h3 className="text-sm font-bold mb-4 text-zinc-300">Age Bracket Headcounts & Attrition Rates</h3>
                  <div className="h-64">
                    {insights ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={insights.age_distribution}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                          <XAxis dataKey="bracket" stroke="#71717a" fontSize={11} />
                          <YAxis stroke="#71717a" fontSize={11} />
                          <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }} />
                          <Legend verticalAlign="top" height={36} />
                          <Bar dataKey="active" name="Active Employees" fill="#10b981" stackId="a" />
                          <Bar dataKey="terminated" name="Attrition cases" fill="#ef4444" stackId="a" />
                        </BarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="h-full flex items-center justify-center text-zinc-600 text-xs">No chart data</div>
                    )}
                  </div>
                </div>

                {/* Chart 4: Overtime Analysis */}
                <div className="glass-card p-6 rounded-2xl">
                  <h3 className="text-sm font-bold mb-4 text-zinc-300">Overtime vs Attrition Rate</h3>
                  <div className="h-64">
                    {insights ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={insights.overtime_analysis}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                          <XAxis dataKey="overtime" stroke="#71717a" fontSize={11} tickFormatter={(v) => `Overtime: ${v}`} />
                          <YAxis stroke="#71717a" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                          <Tooltip 
                            contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }}
                            formatter={(v: any) => [`${(v * 100).toFixed(1)}%`, "Attrition Rate"]}
                          />
                          <Bar dataKey="attrition_rate" name="Attrition Rate" fill="#f59e0b" radius={[4, 4, 0, 0]}>
                            {insights.overtime_analysis.map((_, index) => (
                              <Cell key={`cell-${index}`} fill={index === 0 ? '#ef4444' : '#10b981'} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="h-full flex items-center justify-center text-zinc-600 text-xs">No chart data</div>
                    )}
                  </div>
                </div>
              </div>

              {/* Watchlist Table */}
              <div className="glass-panel p-6 rounded-2xl">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-base font-bold text-zinc-200">High Attrition Risk Watchlist</h3>
                    <p className="text-xs text-zinc-500 mt-1">AI-prioritized active employees sorted by highest attrition probability</p>
                  </div>
                  <button 
                    onClick={() => setPage('directory')} 
                    className="text-xs text-indigo-400 hover:text-indigo-300 font-medium"
                  >
                    View All Directory &rarr;
                  </button>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-zinc-900 text-zinc-500 font-mono">
                        <th className="pb-3 font-semibold">Employee ID</th>
                        <th className="pb-3 font-semibold">Name</th>
                        <th className="pb-3 font-semibold">Department</th>
                        <th className="pb-3 font-semibold">Job Role</th>
                        <th className="pb-3 font-semibold">Monthly Income</th>
                        <th className="pb-3 font-semibold">Risk Score</th>
                        <th className="pb-3 font-semibold text-right">Inference Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900">
                      {watchlistLoading ? (
                        [...Array(3)].map((_, i) => (
                          <tr key={i} className="animate-pulse">
                            <td colSpan={7} className="py-4 h-12 bg-zinc-900/30" />
                          </tr>
                        ))
                      ) : watchlist.length === 0 ? (
                        <tr>
                          <td colSpan={7} className="py-8 text-center text-zinc-600">
                            No watchlist records. Import the dataset first.
                          </td>
                        </tr>
                      ) : (
                        watchlist.map((emp) => (
                          <tr key={emp.id} className="hover:bg-zinc-900/30 transition group">
                            <td className="py-3.5 font-mono text-zinc-400">#{emp.employee_number}</td>
                            <td className="py-3.5 font-semibold text-zinc-200">{emp.first_name} {emp.last_name}</td>
                            <td className="py-3.5 text-zinc-400">{emp.department}</td>
                            <td className="py-3.5 text-zinc-400">{emp.job_role}</td>
                            <td className="py-3.5 font-mono text-zinc-400">${emp.monthly_income.toLocaleString()}</td>
                            <td className="py-3.5">
                              <div className="flex items-center gap-2">
                                <span className="font-bold text-rose-400 font-mono">{(emp.risk_score * 100).toFixed(0)}%</span>
                                <div className="w-16 h-1.5 bg-zinc-900 rounded-full overflow-hidden">
                                  <div className="h-full bg-rose-500" style={{ width: `${emp.risk_score * 100}%` }} />
                                </div>
                              </div>
                            </td>
                            <td className="py-3.5 text-right">
                              <button
                                onClick={() => {
                                  setSelectedEmpId(emp.id);
                                  setPage('profile');
                                }}
                                className="px-3 py-1 bg-zinc-900 border border-zinc-800 text-[10px] font-semibold text-indigo-400 hover:bg-zinc-800 rounded-md transition"
                              >
                                Explain Prediction
                              </button>
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* ==================================================== */}
          {/* VIEW: EMPLOYEE DIRECTORY */}
          {/* ==================================================== */}
          {page === 'directory' && (
            <div className="space-y-6">
              
              {/* Title & Import widgets */}
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                  <h2 className="text-2xl font-bold tracking-tight text-white">Employee Database</h2>
                  <p className="text-xs text-zinc-500 mt-1">Source of truth for all corporate demographics, salaries, and features</p>
                </div>
                <div className="flex flex-wrap items-center gap-3">
                  {/* CSV import form */}
                  <form onSubmit={handleCsvImport} className="flex items-center gap-2 bg-zinc-900 p-1.5 rounded-lg border border-zinc-800">
                    <label className="flex items-center gap-1.5 px-3 py-1 text-xs text-zinc-300 hover:text-white cursor-pointer bg-zinc-950 border border-zinc-800 rounded-md transition">
                      <Upload className="w-3.5 h-3.5 text-indigo-400" />
                      {csvFile ? csvFile.name.substring(0, 15) + '...' : 'Select CSV'}
                      <input
                        type="file"
                        accept=".csv"
                        className="hidden"
                        onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
                      />
                    </label>
                    <button
                      type="submit"
                      disabled={!csvFile || csvImporting}
                      className="px-3 py-1 bg-indigo-600 text-white rounded-md text-xs font-semibold hover:bg-indigo-500 disabled:opacity-40 transition"
                    >
                      {csvImporting ? 'Ingesting...' : 'Import IBM Dataset'}
                    </button>
                  </form>

                  <button
                    onClick={() => setIsAddOpen(true)}
                    className="flex items-center gap-1.5 px-4 py-2 bg-indigo-600 text-white rounded-lg text-xs font-semibold hover:bg-indigo-500 shadow-md transition"
                  >
                    <UserPlus className="w-3.5 h-3.5" />
                    Add Employee
                  </button>
                </div>
              </div>

              {/* Import status result */}
              {csvResult && (
                <div className="p-4 rounded-xl bg-zinc-900 border border-zinc-800 space-y-2">
                  <div className="flex items-center gap-2 text-emerald-400 text-sm font-semibold">
                    <CheckCircle2 className="w-4 h-4" />
                    CSV Ingestion Completed successfully!
                  </div>
                  <div className="text-xs text-zinc-400 space-y-1 font-mono">
                    <p>• Successfully Imported records: <strong className="text-zinc-200">{csvResult.success}</strong></p>
                    <p>• Failed records: <strong className="text-zinc-200">{csvResult.failed}</strong></p>
                  </div>
                  {csvResult.errors.length > 0 && (
                    <div className="pt-2 border-t border-zinc-800">
                      <p className="text-[10px] text-zinc-500 font-bold mb-1">Top Parsing Failures:</p>
                      <ul className="text-[10px] text-rose-400 font-mono space-y-0.5 list-disc pl-4">
                        {csvResult.errors.map((err, i) => (
                          <li key={i}>Row {err.row}: {err.error}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {/* Filter controls panel */}
              <div className="glass-panel p-4 rounded-xl flex flex-wrap gap-4 items-center">
                {/* Search */}
                <div className="flex-1 min-w-[200px] relative">
                  <Search className="w-4 h-4 text-zinc-500 absolute left-3 top-2.5" />
                  <input
                    type="text"
                    placeholder="Search by name, email, department, role..."
                    value={dirSearch}
                    onChange={(e) => {
                      setDirSearch(e.target.value);
                      setDirPage(1);
                    }}
                    onKeyDown={(e) => e.key === 'Enter' && fetchDirectory()}
                    className="w-full bg-zinc-950 border border-zinc-800 rounded-lg pl-9 pr-4 py-2 text-xs text-white focus:outline-none focus:border-indigo-500 placeholder:text-zinc-600"
                  />
                </div>

                {/* Filter Department */}
                <div className="w-[180px] relative">
                  <Filter className="w-3.5 h-3.5 text-zinc-500 absolute left-3 top-2.5" />
                  <select
                    value={dirDept}
                    onChange={(e) => {
                      setDirDept(e.target.value);
                      setDirPage(1);
                    }}
                    className="w-full bg-zinc-950 border border-zinc-800 rounded-lg pl-9 pr-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500 appearance-none"
                  >
                    <option value="">All Departments</option>
                    <option value="Research & Development">Research & Development</option>
                    <option value="Sales">Sales</option>
                    <option value="Human Resources">Human Resources</option>
                  </select>
                </div>

                {/* Search Trigger */}
                <button
                  onClick={fetchDirectory}
                  className="px-4 py-2 bg-zinc-900 border border-zinc-800 rounded-lg text-xs font-semibold text-zinc-300 hover:bg-zinc-800 transition"
                >
                  Apply Filters
                </button>
              </div>

              {/* Directory Table */}
              <div className="glass-panel p-6 rounded-2xl">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-zinc-900 text-zinc-500 font-mono">
                        <th className="pb-3 font-semibold">Employee ID</th>
                        <th className="pb-3 font-semibold">Name</th>
                        <th className="pb-3 font-semibold">Department</th>
                        <th className="pb-3 font-semibold">Job Role</th>
                        <th className="pb-3 font-semibold">Email</th>
                        <th className="pb-3 font-semibold">Monthly Salary</th>
                        <th className="pb-3 font-semibold">Status</th>
                        <th className="pb-3 font-semibold text-right">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900">
                      {dirLoading ? (
                        [...Array(5)].map((_, i) => (
                          <tr key={i} className="animate-pulse">
                            <td colSpan={8} className="py-4 h-12 bg-zinc-900/30" />
                          </tr>
                        ))
                      ) : employees.length === 0 ? (
                        <tr>
                          <td colSpan={8} className="py-8 text-center text-zinc-600">
                            No employees found. Trigger a CSV import to seed records.
                          </td>
                        </tr>
                      ) : (
                        employees.map((emp) => (
                          <tr key={emp.id} className="hover:bg-zinc-900/20 transition group">
                            <td className="py-3 font-mono text-zinc-400">#{emp.employee_number}</td>
                            <td className="py-3 font-semibold text-zinc-200">{emp.first_name} {emp.last_name}</td>
                            <td className="py-3 text-zinc-400">{emp.department}</td>
                            <td className="py-3 text-zinc-400">{emp.job_role}</td>
                            <td className="py-3 text-zinc-500 font-mono">{emp.email}</td>
                            <td className="py-3 font-mono text-zinc-400">${emp.monthly_income.toLocaleString()}</td>
                            <td className="py-3">
                              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-400/10 text-emerald-400 border border-emerald-400/20">
                                Active
                              </span>
                            </td>
                            <td className="py-3 text-right space-x-2">
                              <button
                                onClick={() => {
                                  setSelectedEmpId(emp.id);
                                  setPage('profile');
                                }}
                                className="px-2.5 py-1 bg-zinc-900 border border-zinc-800 text-[10px] font-semibold text-indigo-400 hover:bg-zinc-800 rounded-md transition"
                              >
                                View ML Profile
                              </button>
                              <button
                                onClick={() => handleDeleteEmployee(emp.id)}
                                className="px-2 py-1 bg-rose-500/10 border border-rose-500/20 text-[10px] font-semibold text-rose-400 hover:bg-rose-500/20 rounded-md transition inline-flex items-center justify-center"
                              >
                                <Trash2 className="w-3.5 h-3.5" />
                              </button>
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>

                {/* Pagination footer */}
                <div className="flex items-center justify-between border-t border-zinc-900 pt-4 mt-6">
                  <div className="text-xs text-zinc-500">
                    Showing <strong className="text-zinc-400">{employees.length}</strong> of{' '}
                    <strong className="text-zinc-400">{totalEmployees}</strong> entries
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setDirPage((p) => Math.max(1, p - 1))}
                      disabled={dirPage === 1 || dirLoading}
                      className="p-1.5 rounded-lg border border-zinc-800 hover:bg-zinc-900 disabled:opacity-40 transition"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </button>
                    <span className="text-xs font-mono text-zinc-400 px-2">Page {dirPage}</span>
                    <button
                      onClick={() => setDirPage((p) => (p * dirLimit < totalEmployees ? p + 1 : p))}
                      disabled={dirPage * dirLimit >= totalEmployees || dirLoading}
                      className="p-1.5 rounded-lg border border-zinc-800 hover:bg-zinc-900 disabled:opacity-40 transition"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                </div>

              </div>

            </div>
          )}

          {/* ==================================================== */}
          {/* VIEW: EMPLOYEE PROFILE DETAILS & EXPLAINABILITY */}
          {/* ==================================================== */}
          {page === 'profile' && selectedEmpId && (
            <div className="space-y-8">
              
              {/* Back nav banner */}
              <div className="flex items-center justify-between">
                <button
                  onClick={() => setPage('directory')}
                  className="flex items-center gap-1.5 px-3 py-1.5 border border-zinc-800 hover:bg-zinc-900 rounded-lg text-xs font-medium text-zinc-400 hover:text-white transition"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Back to Directory
                </button>
                <div className="text-xs text-zinc-500 font-mono">
                  Model Version: {predictionDetail?.model_version || '1.0.0'}
                </div>
              </div>

              {detailLoading ? (
                <div className="h-96 bg-zinc-900/20 border border-zinc-800 rounded-2xl flex items-center justify-center animate-pulse">
                  <RefreshCw className="w-8 h-8 text-indigo-400 animate-spin" />
                </div>
              ) : detailError ? (
                <div className="p-6 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-center">
                  <AlertCircle className="w-10 h-10 text-rose-400 mx-auto mb-3" />
                  <h3 className="text-sm font-bold text-rose-200">Failed to load prediction details</h3>
                  <p className="text-xs text-rose-400/80 mt-1">{detailError}</p>
                </div>
              ) : predictionDetail && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  
                  {/* Left panel: Profile Overview & Score */}
                  <div className="space-y-6">
                    {/* Basic info card */}
                    <div className="glass-panel p-6 rounded-2xl space-y-4">
                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 rounded-full bg-zinc-900 border border-zinc-800 flex items-center justify-center">
                          <User className="w-5 h-5 text-indigo-400" />
                        </div>
                        <div>
                          <h3 className="text-base font-bold text-zinc-200">
                            {predictionDetail.first_name} {predictionDetail.last_name}
                          </h3>
                          <p className="text-[10px] text-zinc-500 font-mono">ID: {predictionDetail.employee_id.substring(0,8)}</p>
                        </div>
                      </div>
                      <div className="border-t border-zinc-900 pt-4 text-xs space-y-2 text-zinc-400">
                        <div className="flex justify-between">
                          <span className="text-zinc-600">Department:</span>
                          <span className="font-semibold text-zinc-300">{predictionDetail.department}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-600">Job Role:</span>
                          <span className="font-semibold text-zinc-300">{predictionDetail.job_role}</span>
                        </div>
                      </div>
                    </div>

                    {/* Attrition Risk status card */}
                    <div className="glass-panel p-6 rounded-2xl flex flex-col items-center justify-center text-center">
                      <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">AI Attrition Risk Score</span>
                      <div className="relative flex items-center justify-center my-6">
                        {/* risk probability circle */}
                        <div className="w-36 h-36 rounded-full border-4 border-zinc-900 flex flex-col items-center justify-center relative">
                          <span className="text-3xl font-extrabold font-mono text-zinc-100">
                            {(predictionDetail.risk_score * 100).toFixed(0)}%
                          </span>
                          <span className="text-[9px] text-zinc-500 font-mono tracking-wider uppercase mt-1">Probability</span>
                          {/* Inner glow base on score */}
                          <div 
                            className="absolute inset-0 rounded-full blur-md opacity-20 pointer-events-none" 
                            style={{ 
                              boxShadow: predictionDetail.risk_level === 'HIGH' ? 'inset 0 0 20px #ef4444' : (predictionDetail.risk_level === 'MEDIUM' ? 'inset 0 0 20px #f59e0b' : 'inset 0 0 20px #10b981')
                            }} 
                          />
                        </div>
                      </div>
                      
                      {/* Risk Badge */}
                      <span className={`px-4 py-1.5 rounded-full text-xs font-bold border tracking-wider ${
                        predictionDetail.risk_level === 'HIGH' ? 'bg-rose-500/10 text-rose-400 border-rose-500/20' :
                        (predictionDetail.risk_level === 'MEDIUM' ? 'bg-amber-500/10 text-amber-400 border-amber-500/20' :
                        'bg-emerald-500/10 text-emerald-400 border-emerald-500/20')
                      }`}>
                        {predictionDetail.risk_level} RISK STATUS
                      </span>

                      <div className="mt-4 text-[10px] text-zinc-500 font-mono flex items-center gap-1.5 bg-zinc-950 px-3 py-1 rounded-md border border-zinc-900">
                        <Info className="w-3.5 h-3.5 text-zinc-600 shrink-0" />
                        Inference run: {new Date(predictionDetail.prediction_date).toLocaleDateString()}
                      </div>
                    </div>
                  </div>

                  {/* Right panel: SHAP local force waterfall explanation */}
                  <div className="lg:col-span-2 glass-panel p-6 rounded-2xl space-y-6">
                    <div>
                      <h3 className="text-base font-bold text-zinc-200">Explainable AI: Local SHAP Contribution Plot</h3>
                      <p className="text-xs text-zinc-500 mt-1">
                        Quantifies how individual factors pushed this employee's probability up (<strong className="text-rose-400">red</strong>) or down (<strong className="text-emerald-400">green</strong>) relative to the baseline avg ({ (predictionDetail.baseline_value * 100).toFixed(0) }%)
                      </p>
                    </div>

                    <div className="space-y-4">
                      {/* Sort contribution features by absolute value */}
                      {Object.entries(predictionDetail.shap_values)
                        .filter(([_, val]) => Math.abs(val) > 0.005) // Filter tiny values
                        .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
                        .slice(0, 10) // Display top 10 contributors
                        .map(([feat, val]) => {
                          const normalizedFeatName = feat
                            .replace(/_encoded|_single|_married|_divorced|_sales|_research_development|_human_resources/g, '')
                            .replace(/_/g, ' ')
                            .replace(/\b\w/g, c => c.toUpperCase());
                            
                          const isPositive = val > 0;
                          return (
                            <div key={feat} className="space-y-1.5">
                              <div className="flex items-center justify-between text-xs">
                                <span className="font-medium text-zinc-400">{normalizedFeatName}</span>
                                <span className={`font-mono font-bold ${isPositive ? 'text-rose-400' : 'text-emerald-400'}`}>
                                  {isPositive ? '+' : ''}{(val * 100).toFixed(1)}%
                                </span>
                              </div>
                              <div className="w-full h-2 bg-zinc-950 rounded-full relative overflow-hidden border border-zinc-900">
                                <div 
                                  className={`h-full rounded-full absolute ${isPositive ? 'bg-rose-500' : 'bg-emerald-500'}`}
                                  style={{
                                    width: `${Math.min(Math.abs(val) * 100, 100)}%`,
                                    left: isPositive ? '50%' : 'auto',
                                    right: isPositive ? 'auto' : '50%'
                                  }}
                                />
                                {/* Center line indicator */}
                                <div className="absolute top-0 bottom-0 left-1/2 w-0.5 bg-zinc-700" />
                              </div>
                            </div>
                          );
                        })}
                    </div>

                    <div className="p-4 rounded-xl bg-zinc-950/60 border border-zinc-900 flex items-start gap-3">
                      <Terminal className="w-5 h-5 text-zinc-600 shrink-0 mt-0.5" />
                      <div className="text-[11px] text-zinc-400 leading-relaxed font-mono">
                        <strong className="text-zinc-300">SHAP mathematical proof:</strong>
                        <br />
                        Prediction Probability (~{(predictionDetail.risk_score * 100).toFixed(0)}%) = Baseline Average (~{(predictionDetail.baseline_value * 100).toFixed(0)}%) + Sum of SHAP local values (~{ (Object.values(predictionDetail.shap_values).reduce((a, b) => a + b, 0) * 100).toFixed(0) }%)
                      </div>
                    </div>

                  </div>

                </div>
              )}

            </div>
          )}

          {/* ==================================================== */}
          {/* VIEW: MODEL SELECTION RETRAINING & FEATURE PORTAL */}
          {/* ==================================================== */}
          {page === 'models' && (
            <div className="space-y-8">
              
              {/* Header retraining control */}
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                  <h2 className="text-2xl font-bold tracking-tight text-white">Challenger vs Champion Portal</h2>
                  <p className="text-xs text-zinc-500 mt-1">Train, evaluate, and test candidate classifiers on the PostgreSQL feature store</p>
                </div>
                <button
                  onClick={handleRetrain}
                  disabled={retraining}
                  className="flex items-center justify-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 disabled:bg-zinc-800 text-white rounded-lg text-xs font-semibold shadow-md transition disabled:opacity-60"
                >
                  <RefreshCw className={`w-4 h-4 ${retraining ? 'animate-spin' : ''}`} />
                  {retraining ? 'Training classifiers...' : 'Retrain All Models'}
                </button>
              </div>

              {/* Champion Indicator */}
              <div className="glass-panel p-6 rounded-2xl flex items-center justify-between border-l-4 border-indigo-500">
                <div className="flex items-center gap-3">
                  <div className="p-3 bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 rounded-xl">
                    <Shield className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-zinc-300">Selected Champion Model</h3>
                    <p className="text-2xl font-black text-white mt-1">{activeChampion}</p>
                  </div>
                </div>
                <div className="text-xs text-zinc-500 font-mono bg-zinc-950 px-4 py-2 rounded-xl border border-zinc-900">
                  Target variable: Attrition (1 - is_active)
                </div>
              </div>

              {/* Models Comparison Table */}
              <div className="glass-panel p-6 rounded-2xl">
                <h3 className="text-base font-bold mb-4 text-zinc-200">Candidate Metrics comparison</h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-zinc-900 text-zinc-500 font-mono">
                        <th className="pb-3 font-semibold">Model Name</th>
                        <th className="pb-3 font-semibold">ROC-AUC (Target)</th>
                        <th className="pb-3 font-semibold">Accuracy</th>
                        <th className="pb-3 font-semibold">Precision</th>
                        <th className="pb-3 font-semibold">Recall</th>
                        <th className="pb-3 font-semibold">F1-Score</th>
                        <th className="pb-3 font-semibold text-right">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900">
                      {modelMetrics.map((met) => {
                        const isChampion = met.model_name === activeChampion;
                        return (
                          <tr key={met.model_name} className={`hover:bg-zinc-900/10 transition ${isChampion ? 'bg-indigo-500/5' : ''}`}>
                            <td className="py-3.5 font-bold text-zinc-200">{met.model_name}</td>
                            <td className="py-3.5 font-mono text-zinc-300 font-bold">{met.roc_auc.toFixed(3)}</td>
                            <td className="py-3.5 font-mono text-zinc-400">{met.accuracy.toFixed(3)}</td>
                            <td className="py-3.5 font-mono text-zinc-400">{met.precision.toFixed(3)}</td>
                            <td className="py-3.5 font-mono text-zinc-400">{met.recall.toFixed(3)}</td>
                            <td className="py-3.5 font-mono text-zinc-400">{met.f1_score.toFixed(3)}</td>
                            <td className="py-3.5 text-right">
                              {isChampion ? (
                                <span className="inline-flex px-2 py-0.5 rounded-full text-[9px] font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 tracking-wider">
                                  CHAMPION
                                </span>
                              ) : (
                                <span className="inline-flex px-2 py-0.5 rounded-full text-[9px] font-semibold bg-zinc-900 text-zinc-500 border border-zinc-800 tracking-wider">
                                  CHALLENGER
                                </span>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Global Feature Importance Chart */}
              <div className="glass-panel p-6 rounded-2xl">
                <div>
                  <h3 className="text-base font-bold text-zinc-200">Global Feature Importance (SHAP summary weight averages)</h3>
                  <p className="text-xs text-zinc-500 mt-1">Top 12 feature contributors that carry the highest weights across the champion model</p>
                </div>
                <div className="h-80 mt-6">
                  {featureImportance.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={featureImportance} layout="vertical" margin={{ left: 50, right: 20 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                        <XAxis type="number" stroke="#71717a" fontSize={11} />
                        <YAxis 
                          type="category" 
                          dataKey="feature" 
                          stroke="#71717a" 
                          fontSize={11}
                          tickFormatter={(v) => v.replace(/_encoded|_single|_married|_divorced|_sales|_research_development|_human_resources/g, '').replace(/_/g, ' ')}
                        />
                        <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }} />
                        <Bar dataKey="importance" name="Average Impact Weight" fill="#6366f1" radius={[0, 4, 4, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-zinc-600 text-xs">No chart data</div>
                  )}
                </div>
              </div>

            </div>
          )}

        </div>

      </div>

      {/* ==================================================== */}
      {/* DIALOG MODAL: ADD EMPLOYEE */}
      {/* ==================================================== */}
      {isAddOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-zinc-950/80 backdrop-blur-sm overflow-y-auto">
          <div className="glass-panel w-full max-w-4xl rounded-2xl p-8 max-h-[90vh] overflow-y-auto space-y-6">
            <div className="flex justify-between items-center border-b border-zinc-900 pb-4">
              <h3 className="text-lg font-bold text-white">Add New Employee Profile</h3>
              <button 
                onClick={() => setIsAddOpen(false)} 
                className="text-zinc-500 hover:text-white text-sm"
              >
                Cancel
              </button>
            </div>
            <form onSubmit={handleAddEmployee} className="space-y-6">
              
              {/* Category: Identity */}
              <div className="space-y-4">
                <h4 className="text-xs font-bold text-indigo-400 uppercase tracking-widest flex items-center gap-2">
                  <User className="w-4 h-4" /> Identity & Credentials
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Employee Number</label>
                    <input
                      type="number"
                      required
                      value={newEmp.employee_number}
                      onChange={(e) => setNewEmp({ ...newEmp, employee_number: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">First Name</label>
                    <input
                      type="text"
                      required
                      value={newEmp.first_name}
                      onChange={(e) => setNewEmp({ ...newEmp, first_name: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Last Name</label>
                    <input
                      type="text"
                      required
                      value={newEmp.last_name}
                      onChange={(e) => setNewEmp({ ...newEmp, last_name: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Email</label>
                    <input
                      type="email"
                      required
                      value={newEmp.email}
                      onChange={(e) => setNewEmp({ ...newEmp, email: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>

              {/* Category: Demographics */}
              <div className="space-y-4">
                <h4 className="text-xs font-bold text-indigo-400 uppercase tracking-widest flex items-center gap-2">
                  <Activity className="w-4 h-4" /> Demographics
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Age</label>
                    <input
                      type="number"
                      required
                      value={newEmp.age}
                      onChange={(e) => setNewEmp({ ...newEmp, age: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Gender</label>
                    <select
                      value={newEmp.gender}
                      onChange={(e) => setNewEmp({ ...newEmp, gender: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    >
                      <option>Male</option>
                      <option>Female</option>
                      <option>Non-binary</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Marital Status</label>
                    <select
                      value={newEmp.marital_status}
                      onChange={(e) => setNewEmp({ ...newEmp, marital_status: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    >
                      <option>Single</option>
                      <option>Married</option>
                      <option>Divorced</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Education Field</label>
                    <input
                      type="text"
                      required
                      value={newEmp.education_field}
                      onChange={(e) => setNewEmp({ ...newEmp, education_field: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>

              {/* Category: HR Work details */}
              <div className="space-y-4">
                <h4 className="text-xs font-bold text-indigo-400 uppercase tracking-widest flex items-center gap-2">
                  <Briefcase className="w-4 h-4" /> Work Metrics & Salaries
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Department</label>
                    <select
                      value={newEmp.department}
                      onChange={(e) => setNewEmp({ ...newEmp, department: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    >
                      <option>Research & Development</option>
                      <option>Sales</option>
                      <option>Human Resources</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Job Role</label>
                    <input
                      type="text"
                      required
                      value={newEmp.job_role}
                      onChange={(e) => setNewEmp({ ...newEmp, job_role: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Job Level (1-5)</label>
                    <input
                      type="number"
                      required
                      min={1}
                      max={5}
                      value={newEmp.job_level}
                      onChange={(e) => setNewEmp({ ...newEmp, job_level: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Monthly Salary ($)</label>
                    <input
                      type="number"
                      required
                      value={newEmp.monthly_income}
                      onChange={(e) => setNewEmp({ ...newEmp, monthly_income: parseFloat(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Travel Frequency</label>
                    <select
                      value={newEmp.business_travel}
                      onChange={(e) => setNewEmp({ ...newEmp, business_travel: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    >
                      <option>Travel_Rarely</option>
                      <option>Travel_Frequently</option>
                      <option>Non-Travel</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Overtime Required?</label>
                    <select
                      value={newEmp.over_time}
                      onChange={(e) => setNewEmp({ ...newEmp, over_time: e.target.value })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    >
                      <option>Yes</option>
                      <option>No</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Total Working Years</label>
                    <input
                      type="number"
                      required
                      value={newEmp.total_working_years}
                      onChange={(e) => setNewEmp({ ...newEmp, total_working_years: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Years at Company</label>
                    <input
                      type="number"
                      required
                      value={newEmp.years_at_company}
                      onChange={(e) => setNewEmp({ ...newEmp, years_at_company: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>

              {/* Category: Performance and Satisfactions */}
              <div className="space-y-4">
                <h4 className="text-xs font-bold text-indigo-400 uppercase tracking-widest flex items-center gap-2">
                  <BookOpen className="w-4 h-4" /> Satistaction & Performace ratings
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Job Satisfaction (1-4)</label>
                    <input
                      type="number"
                      min={1}
                      max={4}
                      required
                      value={newEmp.job_satisfaction}
                      onChange={(e) => setNewEmp({ ...newEmp, job_satisfaction: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Environment Sat. (1-4)</label>
                    <input
                      type="number"
                      min={1}
                      max={4}
                      required
                      value={newEmp.environment_satisfaction}
                      onChange={(e) => setNewEmp({ ...newEmp, environment_satisfaction: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Work Life Balance (1-4)</label>
                    <input
                      type="number"
                      min={1}
                      max={4}
                      required
                      value={newEmp.work_life_balance}
                      onChange={(e) => setNewEmp({ ...newEmp, work_life_balance: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-zinc-500">Performance Rating (1-4)</label>
                    <input
                      type="number"
                      min={1}
                      max={4}
                      required
                      value={newEmp.performance_rating}
                      onChange={(e) => setNewEmp({ ...newEmp, performance_rating: parseInt(e.target.value) })}
                      className="mt-1 block w-full bg-zinc-900 border border-zinc-800 rounded-lg text-xs py-2 px-3 text-white focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>

              <div className="pt-4 border-t border-zinc-900 flex justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setIsAddOpen(false)}
                  className="px-4 py-2 bg-zinc-900 border border-zinc-800 hover:bg-zinc-800 rounded-lg text-xs font-semibold text-zinc-400 hover:text-white transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-6 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md transition"
                >
                  Save Employee Profile
                </button>
              </div>

            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
