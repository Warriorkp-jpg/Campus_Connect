import { useEffect, useMemo, useState, type FormEvent, type ReactNode } from "react";
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, Bell, BriefcaseBusiness,
  Building2, Check, CheckCircle2, ChevronDown, CircleHelp, ClipboardList,
  FileCheck2, GraduationCap, LayoutDashboard, LogOut, Menu, Plus, Search,
  Settings, ShieldCheck, Sparkles, Users, X, Clock3, MapPin, IndianRupee,
  Mail, LockKeyhole, UserRound, BookOpen, ChartNoAxesCombined, CalendarDays,
  CircleCheck, CircleX, Eye, MoreHorizontal, SlidersHorizontal,
} from "lucide-react";
import {
  api, clearTokens, downloadFile, getToken, saveTokens, type Application, type College,
  type Drive, type Role, type User,
} from "./api";

type DashboardStats = Record<string, number>;
type Notice = { kind: "success" | "error"; text: string };

const roleNames: Record<Role, string> = { student: "Student", recruiter: "Recruiter", tpo: "TPO administrator" };
const roleHome: Record<Role, string> = { student: "Overview", recruiter: "Overview", tpo: "Overview" };

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(Boolean(getToken()));
  const [notice, setNotice] = useState<Notice | null>(null);
  const [authMode, setAuthMode] = useState<"login" | "register" | "verify">("login");
  const [verifyEmail, setVerifyEmail] = useState("");

  const refreshUser = async () => {
    const current = await api<User>("/accounts/me/");
    setUser(current);
  };

  useEffect(() => {
    if (!getToken()) { setChecking(false); return; }
    api<User>("/accounts/me/")
      .then(setUser)
      .catch(() => { clearTokens(); setUser(null); })
      .finally(() => setChecking(false));
  }, []);

  const signOut = () => {
    clearTokens();
    setUser(null);
    setNotice({ kind: "success", text: "You have been signed out." });
  };

  if (checking) return <div className="boot-screen"><div className="brand-mark"><GraduationCap size={25} /></div><span className="loader" /><p>Preparing your campus workspace…</p></div>;
  if (!user) return <AuthScreen
    mode={authMode}
    setMode={setAuthMode}
    verifyEmail={verifyEmail}
    setVerifyEmail={setVerifyEmail}
    onLogin={async (username, password) => {
      const tokens = await api<{ access: string; refresh: string }>("/accounts/login/", { method: "POST", body: JSON.stringify({ username, password }) });
      saveTokens(tokens.access, tokens.refresh);
      await refreshUser();
      setNotice({ kind: "success", text: "Welcome back to CampusConnect." });
    }}
    onRegistered={(email) => { setVerifyEmail(email); setAuthMode("verify"); }}
    onVerified={() => setAuthMode("login")}
    notice={notice}
  />;

  return <Workspace user={user} onSignOut={signOut} notice={notice} setNotice={setNotice} />;
}

function AuthScreen(props: {
  mode: "login" | "register" | "verify";
  setMode: (mode: "login" | "register" | "verify") => void;
  verifyEmail: string;
  setVerifyEmail: (email: string) => void;
  onLogin: (username: string, password: string) => Promise<void>;
  onRegistered: (email: string) => void;
  onVerified: () => void;
  notice: Notice | null;
}) {
  const [role, setRole] = useState<"student" | "recruiter">("student");
  const [colleges, setColleges] = useState<College[]>([]);
  const [form, setForm] = useState({ username: "", email: "", password: "", college: "" });
  const [otp, setOtp] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  const resendOtp = async () => {
    setBusy(true); setError(""); setInfo("");
    try {
      await api("/accounts/resend-otp/", { method: "POST", body: JSON.stringify({ email: props.verifyEmail }) });
      setInfo("A fresh verification code has been sent. Check your email.");
    } catch (e) { setError(e instanceof Error ? e.message : "Could not resend the code."); }
    finally { setBusy(false); }
  };

  useEffect(() => { api<College[]>("/accounts/colleges/").then(setColleges).catch(() => setColleges([])); }, []);
  const submit = async (event: FormEvent) => {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      if (props.mode === "login") await props.onLogin(form.username, form.password);
      else if (props.mode === "register") {
        const body = role === "student"
          ? { username: form.username, email: form.email, password: form.password }
          : { username: form.username, email: form.email, password: form.password, college: Number(form.college) };
        await api(role === "student" ? "/accounts/register/student/" : "/accounts/register/recruiter/", { method: "POST", body: JSON.stringify(body) });
        props.onRegistered(form.email);
      } else {
        await api("/accounts/verify-otp/", { method: "POST", body: JSON.stringify({ email: props.verifyEmail, otp }) });
        props.onVerified();
      }
    } catch (e) { setError(e instanceof Error ? e.message : "Please try again."); }
    finally { setBusy(false); }
  };

  return <div className="auth-shell">
    <div className="auth-art">
      <div className="auth-brand"><div className="brand-mark"><GraduationCap size={25} /></div><span>Campus<span>Connect</span></span></div>
      <div className="auth-art-content">
        <div className="eyebrow light"><Sparkles size={14} /> YOUR NEXT CHAPTER STARTS HERE</div>
        <h1>Make your<br /><em>potential</em> visible.</h1>
        <p>One connected space for campus opportunities, career growth and meaningful outcomes.</p>
        <div className="art-stats">
          <div><strong>01</strong><span>Discover</span></div><div><strong>02</strong><span>Connect</span></div><div><strong>03</strong><span>Launch</span></div>
        </div>
      </div>
      <div className="auth-art-footer"><span>Built for ambitious campuses.</span><span>© 2026 CampusConnect</span></div>
      <div className="orb orb-one" /><div className="orb orb-two" />
    </div>
    <div className="auth-panel">
      <div className="auth-mobile-brand"><div className="brand-mark"><GraduationCap size={22} /></div><b>CampusConnect</b></div>
      <div className="auth-form-wrap">
        <div className="auth-kicker">{props.mode === "login" ? "WELCOME BACK" : props.mode === "register" ? "GET STARTED" : "ONE LAST STEP"}</div>
        <h2>{props.mode === "login" ? "Sign in to your account" : props.mode === "register" ? "Create your account" : "Verify your email"}</h2>
        <p className="muted">{props.mode === "login" ? "Your campus journey, all in one place." : props.mode === "register" ? "Join your college's placement community." : `Enter the 6-digit code sent to ${props.verifyEmail}.`}</p>
        {(props.notice || error || info) && <div className={error ? "notice error" : info ? "notice success" : `notice ${props.notice?.kind}`}>{error || info || props.notice?.text}</div>}
        <form onSubmit={submit} className="auth-form">
          {props.mode === "register" && <>
            <div className="role-switch">
              <button type="button" className={role === "student" ? "selected" : ""} onClick={() => setRole("student")}><GraduationCap size={16} /> Student</button>
              <button type="button" className={role === "recruiter" ? "selected" : ""} onClick={() => setRole("recruiter")}><BriefcaseBusiness size={16} /> Recruiter</button>
            </div>
            <label>Username<input required value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} placeholder="e.g. alex.morgan" /></label>
            <label>Email address<input required type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} placeholder="you@college.edu" /></label>
            {role === "recruiter" && <label>Associated college<select required value={form.college} onChange={e => setForm({ ...form, college: e.target.value })}><option value="">Select your college</option>{colleges.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>}
            <label>Password<input required minLength={8} type="password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} placeholder="At least 8 characters" /></label>
          </>}
          {props.mode === "login" && <>
            <label>Username<input required autoComplete="username" value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} placeholder="Enter your username" /></label>
            <label>Password<input required type="password" autoComplete="current-password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} placeholder="Enter your password" /></label>
          </>}
          {props.mode === "verify" && <><label>Email address<input readOnly value={props.verifyEmail} /></label><label>6-digit verification code<input required inputMode="numeric" maxLength={6} value={otp} onChange={e => setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))} placeholder="000000" className="otp-input" /></label></>}
          <button className="btn btn-primary btn-wide" disabled={busy}>{busy ? "Please wait…" : props.mode === "login" ? "Sign in" : props.mode === "register" ? "Create account" : "Verify email"} <ArrowRight size={17} /></button>
        </form>
        <div className="auth-switch">{props.mode === "login" ? <>New to CampusConnect? <button onClick={() => props.setMode("register")}>Create an account</button></> : props.mode === "register" ? <>Already have an account? <button onClick={() => props.setMode("login")}>Sign in</button></> : <>Verified already? <button onClick={() => props.setMode("login")}>Back to sign in</button></>}</div>
        {props.mode === "verify" && <button className="text-button auth-back" onClick={() => props.setMode("register")}>Use a different email</button>}
      </div>
      <div className="auth-legal">By continuing, you agree to your institution's placement policies.</div>
    </div>
  </div>;
}

function Workspace({ user, onSignOut, notice, setNotice }: {
  user: User; onSignOut: () => void; notice: Notice | null; setNotice: (notice: Notice | null) => void;
}) {
  const [page, setPage] = useState("Overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [search, setSearch] = useState("");
  const nav = user.role === "student"
    ? [{ name: "Overview", icon: LayoutDashboard }, { name: "Explore drives", icon: BriefcaseBusiness }, { name: "My applications", icon: ClipboardList }, { name: "My profile", icon: UserRound }]
    : user.role === "recruiter"
    ? (user.is_recruiter_approved ? [{ name: "Overview", icon: LayoutDashboard }, { name: "My drives", icon: BriefcaseBusiness }, { name: "Applicants", icon: Users }] : [{ name: "Overview", icon: LayoutDashboard }])
    : [{ name: "Overview", icon: LayoutDashboard }, { name: "Recruiter approvals", icon: ShieldCheck }, { name: "Students", icon: GraduationCap }, { name: "Placement drives", icon: BriefcaseBusiness }, { name: "Applications", icon: ClipboardList }];

  useEffect(() => { setMobileOpen(false); }, [page]);
  const go = (name: string) => { setPage(name); setSearch(""); };
  return <div className="app-shell">
    <aside className={mobileOpen ? "sidebar open" : "sidebar"}>
      <div className="sidebar-brand"><div className="brand-mark"><GraduationCap size={23} /></div><span>Campus<span>Connect</span></span></div>
      <div className="workspace-label">WORKSPACE</div>
      <div className="college-chip"><div className="college-icon"><Building2 size={17} /></div><div><strong>{user.college_name || "Campus workspace"}</strong><small>{roleNames[user.role]} portal</small></div><ChevronDown size={15} /></div>
      <nav className="side-nav">{nav.map(item => <button key={item.name} className={page === item.name ? "nav-item active" : "nav-item"} onClick={() => go(item.name)}><item.icon size={18} strokeWidth={1.9} /><span>{item.name}</span>{item.name === "Recruiter approvals" && <span className="nav-dot" />}</button>)}</nav>
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={17} /></div><strong>Need a hand?</strong><p>Find your way around CampusConnect.</p><button onClick={() => setNotice({ kind: "success", text: "For support, contact your college placement office." })}>Get support <ArrowRight size={13} /></button></div><button className="nav-item settings-link" onClick={() => setNotice({ kind: "success", text: "Workspace settings will be available soon." })}><Settings size={18} /> Settings</button><div className="sidebar-user"><div className="avatar">{initials(user.username)}</div><div className="sidebar-user-info"><strong>{user.username}</strong><small>{user.email}</small></div><button className="icon-button" title="Sign out" onClick={onSignOut}><LogOut size={17} /></button></div></div>
    </aside>
    {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}
    <main className="main-area">
      <header className="topbar"><div className="topbar-left"><button className="mobile-menu icon-button" onClick={() => setMobileOpen(true)}><Menu size={20} /></button><div className="breadcrumb">Workspace <span>/</span> <strong>{page}</strong></div></div><div className="topbar-actions"><div className="top-search"><Search size={16} /><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search this page…" /></div><button className="icon-button notification-button" title="Notifications" onClick={() => setNotice({ kind: "success", text: "You're all caught up." })}><Bell size={18} /><i /></button><div className="top-avatar">{initials(user.username)}</div></div></header>
      <div className="page-wrap">
        {notice && <div className={`notice global-notice ${notice.kind}`}>{notice.kind === "success" ? <CheckCircle2 size={17} /> : <CircleX size={17} />}{notice.text}<button onClick={() => setNotice(null)}><X size={15} /></button></div>}
        {page === "Overview" && <Dashboard user={user} onNavigate={go} setNotice={setNotice} />}
        {page === "Explore drives" && user.role === "student" && <DrivesPage role="student" search={search} setNotice={setNotice} />}
        {page === "My drives" && user.role === "recruiter" && <DrivesPage role="recruiter" search={search} setNotice={setNotice} />}
        {page === "Placement drives" && user.role === "tpo" && <DrivesPage role="tpo" search={search} setNotice={setNotice} />}
        {page === "My applications" && user.role === "student" && <ApplicationsPage role="student" search={search} setNotice={setNotice} />}
        {page === "Applicants" && user.role === "recruiter" && <ApplicationsPage role="recruiter" search={search} setNotice={setNotice} />}
        {page === "Applications" && user.role === "tpo" && <ApplicationsPage role="tpo" search={search} setNotice={setNotice} />}
        {page === "Recruiter approvals" && user.role === "tpo" && <ApprovalsPage search={search} setNotice={setNotice} />}
        {page === "Students" && user.role === "tpo" && <StudentsPage search={search} />}
        {page === "My profile" && user.role === "student" && <ProfilePage user={user} setNotice={setNotice} />}
      </div>
      <footer className="app-footer"><span>© 2026 CampusConnect</span><span>Designed to move careers forward <Sparkles size={13} /></span></footer>
    </main>
  </div>;
}

function Dashboard({ user, onNavigate, setNotice }: { user: User; onNavigate: (page: string) => void; setNotice: (n: Notice) => void }) {
  const [stats, setStats] = useState<DashboardStats>({});
  const [drives, setDrives] = useState<Drive[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [pending, setPending] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    if (user.role === "recruiter" && !user.is_recruiter_approved) { setLoading(false); return; }
    const endpoint = user.role === "student" ? "/applications/" : user.role === "recruiter" ? "/dashboard/recruiter/" : "/dashboard/tpo/";
    const jobs: Promise<any>[] = [api(endpoint), api("/drives/")];
    if (user.role === "tpo") jobs.push(api("/accounts/recruiters/pending/"));
    Promise.all(jobs).then(results => {
      if (user.role === "student") { setApplications(results[0]); setDrives(results[1]); setStats({ applications: results[0].length, opportunities: results[1].length }); }
      else { setStats(results[0]); setDrives(results[1]); if (user.role === "tpo") setPending(results[2]); }
    }).catch(e => setNotice({ kind: "error", text: e.message })).finally(() => setLoading(false));
  }, [user.role]);
  const greeting = new Date().getHours() < 12 ? "Good morning" : new Date().getHours() < 18 ? "Good afternoon" : "Good evening";
  const cards = user.role === "student"
    ? [{ label: "Open opportunities", value: stats.opportunities ?? "—", icon: BriefcaseBusiness, tone: "blue", note: "Available to explore" }, { label: "Applications sent", value: stats.applications ?? "—", icon: FileCheck2, tone: "green", note: "Your career activity" }, { label: "Current CGPA", value: user.cgpa ?? "Add profile", icon: ChartNoAxesCombined, tone: "violet", note: "Out of 10.0" }, { label: "Backlogs", value: user.backlogs ?? "—", icon: BookOpen, tone: "amber", note: "Academic record" }]
    : user.role === "recruiter"
    ? [{ label: "Total drives", value: stats.total_drives ?? 0, icon: BriefcaseBusiness, tone: "blue", note: "Created by your team" }, { label: "Applications", value: stats.total_applications ?? 0, icon: Users, tone: "green", note: "Candidate submissions" }, { label: "Shortlisted", value: stats.shortlisted ?? 0, icon: CheckCircle2, tone: "violet", note: "Moving forward" }, { label: "Selected", value: stats.selected ?? 0, icon: GraduationCap, tone: "amber", note: "Successful outcomes" }]
    : [{ label: "Students", value: stats.students ?? 0, icon: GraduationCap, tone: "blue", note: "In your institution" }, { label: "Active drives", value: stats.active_drives ?? 0, icon: BriefcaseBusiness, tone: "green", note: `${stats.total_drives ?? 0} total drives` }, { label: "Applications", value: stats.total_applications ?? 0, icon: ClipboardList, tone: "violet", note: "Across all drives" }, { label: "Placed students", value: stats.selected ?? 0, icon: TrophyIcon, tone: "amber", note: "Selected candidates" }];
  return <div className="dashboard-page">
    <div className="welcome-row"><div><div className="eyebrow"><Sparkles size={14} /> YOUR CAMPUS, CONNECTED</div><h1>{greeting}, {user.username.split(" ")[0]}<span className="wave">✦</span></h1><p>{user.role === "student" ? "Your next opportunity could be one click away. Here's your progress." : user.role === "recruiter" ? "Here’s what’s happening with your hiring activity." : "A clear view of your institution’s placement ecosystem."}</p></div><div className="welcome-date"><CalendarDays size={16} /> {new Date().toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" })}</div></div>
    {user.role === "recruiter" && !user.is_recruiter_approved && <div className="approval-banner"><div className="approval-banner-icon"><Clock3 size={20} /></div><div><strong>Your recruiter account is awaiting TPO approval</strong><p>Once approved, you can publish drives and manage applicants.</p></div><span className="status-pill pending">Pending review</span></div>}
    {user.role === "student" && (user.cgpa === null || user.backlogs === null || !user.roll_number) && <div className="approval-banner profile-banner"><div className="approval-banner-icon"><UserRound size={20} /></div><div><strong>Complete your student profile</strong><p>Add your academic details to check eligibility for placement drives.</p></div><button className="btn btn-secondary btn-small" onClick={() => onNavigate("My profile")}>Complete profile <ArrowRight size={14} /></button></div>}
    <div className="metric-grid">{cards.map((card, i) => <div className="metric-card" key={card.label}><div className="metric-top"><span>{card.label}</span><div className={`metric-icon ${card.tone}`}><card.icon size={18} /></div></div><div className="metric-value">{loading ? <span className="skeleton" /> : card.value}</div><div className="metric-note"><span className="metric-dot" />{card.note}</div></div>)}</div>
    <div className="dashboard-grid">
      <section className="panel main-panel"><div className="panel-heading"><div><h3>{user.role === "student" ? "Recommended opportunities" : user.role === "recruiter" ? "Your latest placement drives" : "Placement activity"}</h3><p>{user.role === "student" ? "Explore opportunities from your college." : "A quick look at the latest activity."}</p></div><button className="text-button" onClick={() => onNavigate(user.role === "student" ? "Explore drives" : user.role === "recruiter" ? "My drives" : "Placement drives")}>View all <ArrowRight size={15} /></button></div>
        {loading ? <LoadingRows /> : drives.length ? <div className="opportunity-list">{drives.slice(0, 4).map(d => <div className="opportunity-row" key={d.id}><CompanyAvatar name={d.company_name} /><div className="opportunity-info"><strong>{d.company_name}</strong><span>{d.job_title} · {d.location || "Location flexible"}</span></div><div className="opportunity-meta"><strong>{d.package || "Package not listed"}</strong><span>Min. CGPA {d.minimum_cgpa}</span></div><button className="icon-button row-arrow" onClick={() => onNavigate(user.role === "student" ? "Explore drives" : user.role === "recruiter" ? "My drives" : "Placement drives")}><ArrowUpRight size={17} /></button></div>)}</div> : <EmptyState title="No placement drives yet" detail="New opportunities will appear here when they are published." />}
      </section>
      <section className="panel side-panel"><div className="panel-heading"><div><h3>{user.role === "student" ? "Application snapshot" : user.role === "recruiter" ? "Hiring pipeline" : "Action centre"}</h3><p>{user.role === "student" ? "Your application journey." : "Stay on top of what needs attention."}</p></div></div>
        {user.role === "student" ? <div className="snapshot-list">{["APPLIED", "SHORTLISTED", "SELECTED", "REJECTED"].map(s => <div className="snapshot-item" key={s}><span className={`snapshot-dot ${s.toLowerCase()}`} />{titleCase(s)}<strong>{applications.filter(a => a.status === s).length}</strong></div>)}</div>
        : user.role === "recruiter" ? <div className="pipeline"><div className="pipeline-total"><strong>{stats.total_applications ?? 0}</strong><span>Total candidates</span></div>{["applied", "shortlisted", "selected", "rejected"].map(s => <div className="pipeline-line" key={s}><span>{titleCase(s)}</span><div className="pipeline-track"><i style={{ width: `${Math.min(100, ((stats[s] || 0) / Math.max(1, stats.total_applications || 1)) * 100)}%` }} /></div><b>{stats[s] || 0}</b></div>)}</div>
        : <div className="action-stack"><button onClick={() => onNavigate("Recruiter approvals")}><span className="action-icon amber"><ShieldCheck size={17} /></span><span><strong>Review recruiters</strong><small>{stats.pending_recruiters ?? 0} pending approvals</small></span><ArrowRight size={16} /></button><button onClick={() => onNavigate("Students")}><span className="action-icon blue"><GraduationCap size={17} /></span><span><strong>Student directory</strong><small>View enrolled students</small></span><ArrowRight size={16} /></button><button onClick={() => onNavigate("Applications")}><span className="action-icon green"><ClipboardList size={17} /></span><span><strong>Application records</strong><small>{stats.total_applications ?? 0} submissions</small></span><ArrowRight size={16} /></button></div>}
      </section>
    </div>
    {user.role === "tpo" && <section className="panel recent-panel"><div className="panel-heading"><div><h3>Recruiter requests</h3><p>Verified companies waiting for your review.</p></div><button className="text-button" onClick={() => onNavigate("Recruiter approvals")}>Review requests <ArrowRight size={15} /></button></div>{pending.length ? pending.slice(0, 3).map(p => <div className="opportunity-row" key={p.id}><CompanyAvatar name={p.username} /><div className="opportunity-info"><strong>{p.username}</strong><span>{p.email}</span></div><span className="status-pill pending">Awaiting approval</span></div>) : <EmptyState title="You're all caught up" detail="No verified recruiter requests need attention." />}</section>}
  </div>;
}

function DrivesPage({ role, search, setNotice }: { role: Role; search: string; setNotice: (n: Notice) => void }) {
  const [drives, setDrives] = useState<Drive[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ company_name: "", job_title: "", description: "", location: "", package: "", minimum_cgpa: "0", maximum_backlogs: "0", deadline: "" });
  const load = () => {
    setLoading(true);
    Promise.all([api<Drive[]>("/drives/"), role === "student" ? api<Application[]>("/applications/") : Promise.resolve([] as Application[])])
      .then(([d, a]) => { setDrives(d); setApplications(a); })
      .catch(e => setNotice({ kind: "error", text: e.message })).finally(() => setLoading(false));
  };
  useEffect(load, [role]);
  const filtered = drives.filter(d => `${d.company_name} ${d.job_title} ${d.location}`.toLowerCase().includes(search.toLowerCase()));
  const appliedIds = new Set(applications.map(a => a.drive));
  const createDrive = async (e: FormEvent) => {
    e.preventDefault(); setSaving(true);
    try {
      await api("/drives/", { method: "POST", body: JSON.stringify({ ...form, minimum_cgpa: Number(form.minimum_cgpa), maximum_backlogs: Number(form.maximum_backlogs), deadline: new Date(form.deadline).toISOString() }) });
      setShowCreate(false); setForm({ company_name: "", job_title: "", description: "", location: "", package: "", minimum_cgpa: "0", maximum_backlogs: "0", deadline: "" });
      setNotice({ kind: "success", text: "Placement drive published successfully." }); load();
    } catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Could not create drive." }); }
    finally { setSaving(false); }
  };
  const apply = async (id: number) => {
    try { await api("/applications/", { method: "POST", body: JSON.stringify({ drive: id }) }); setNotice({ kind: "success", text: "Your application has been submitted." }); load(); }
    catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Application failed." }); }
  };
  const toggleDrive = async (drive: Drive) => {
    try { await api(`/drives/${drive.id}/`, { method: "PATCH", body: JSON.stringify({ is_active: !drive.is_active }) }); setNotice({ kind: "success", text: drive.is_active ? "Drive closed." : "Drive reopened." }); load(); }
    catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Could not update drive." }); }
  };
  return <div className="content-page"><PageHeading eyebrow={role === "student" ? "FIND YOUR NEXT STEP" : role === "recruiter" ? "HIRING WORKSPACE" : "COLLEGE OPPORTUNITIES"} title={role === "student" ? "Explore placement drives" : role === "recruiter" ? "Your placement drives" : "Placement drive management"} description={role === "student" ? "Discover roles that match your academic profile and career goals." : role === "recruiter" ? "Create opportunities and manage the hiring lifecycle." : "Monitor every opportunity published for your institution."} action={role === "recruiter" ? <button className="btn btn-primary" onClick={() => setShowCreate(true)}><Plus size={17} /> Create a drive</button> : undefined} />
    <div className="filter-bar"><div className="filter-count"><SlidersHorizontal size={16} /> <strong>{filtered.length}</strong> {filtered.length === 1 ? "opportunity" : "opportunities"}</div><span className="muted small">{role === "student" ? "Only active drives from your college are shown." : "Manage opportunities and hiring activity."}</span></div>
    {loading ? <div className="drive-grid">{[1,2,3].map(i => <div className="drive-card skeleton-card" key={i} />)}</div> : filtered.length ? <div className="drive-grid">{filtered.map(d => <article className={d.is_active ? "drive-card" : "drive-card inactive"} key={d.id}><div className="drive-card-top"><CompanyAvatar name={d.company_name} large /><span className={d.is_active ? "status-pill open" : "status-pill closed"}>{d.is_active ? "Active" : "Closed"}</span></div><h3>{d.job_title}</h3><div className="drive-company">{d.company_name}</div><p className="drive-description">{d.description}</p><div className="drive-facts"><span><IndianRupee size={14} />{d.package || "Not disclosed"}</span><span><MapPin size={14} />{d.location || "Flexible"}</span><span><ChartNoAxesCombined size={14} />CGPA {d.minimum_cgpa}+</span></div><div className="drive-card-footer"><div><small>APPLICATION DEADLINE</small><strong>{new Date(d.deadline).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}</strong></div>{role === "student" ? <button disabled={!d.is_active || appliedIds.has(d.id)} className={appliedIds.has(d.id) ? "btn btn-applied" : "btn btn-primary btn-small"} onClick={() => apply(d.id)}>{appliedIds.has(d.id) ? <><Check size={14} /> Applied</> : "Apply now"}</button> : <div className="drive-manage"><span>{d.applications_count ?? 0} applicants</span><button className="btn btn-secondary btn-small" onClick={() => toggleDrive(d)}>{d.is_active ? "Close drive" : "Reopen"}</button></div>}</div></article>)}</div> : <EmptyState title="No matching placement drives" detail={role === "student" ? "Check back soon — new opportunities are added by approved recruiters." : "Create your first drive to start receiving applications."} />}
    {showCreate && <Modal title="Create a placement drive" subtitle="Share a new opportunity with eligible students." onClose={() => setShowCreate(false)}><form className="modal-form" onSubmit={createDrive}><div className="form-grid"><label>Company name<input required value={form.company_name} onChange={e => setForm({ ...form, company_name: e.target.value })} placeholder="e.g. Acme Technologies" /></label><label>Job title<input required value={form.job_title} onChange={e => setForm({ ...form, job_title: e.target.value })} placeholder="e.g. Software Engineer" /></label><label>Location<input value={form.location} onChange={e => setForm({ ...form, location: e.target.value })} placeholder="Remote / Bengaluru" /></label><label>Package<input value={form.package} onChange={e => setForm({ ...form, package: e.target.value })} placeholder="e.g. 6 LPA" /></label><label>Minimum CGPA<input type="number" min="0" max="10" step=".01" required value={form.minimum_cgpa} onChange={e => setForm({ ...form, minimum_cgpa: e.target.value })} /></label><label>Maximum backlogs<input type="number" min="0" required value={form.maximum_backlogs} onChange={e => setForm({ ...form, maximum_backlogs: e.target.value })} /></label><label className="full-field">Application deadline<input type="datetime-local" required value={form.deadline} onChange={e => setForm({ ...form, deadline: e.target.value })} /></label><label className="full-field">Role description<textarea required rows={4} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} placeholder="Describe the role, responsibilities and required skills…" /></label></div><div className="modal-actions"><button type="button" className="btn btn-secondary" onClick={() => setShowCreate(false)}>Cancel</button><button disabled={saving} className="btn btn-primary">{saving ? "Publishing…" : "Publish drive"} <ArrowRight size={15} /></button></div></form></Modal>}
  </div>;
}

function ApplicationsPage({ role, search, setNotice }: { role: Role; search: string; setNotice: (n: Notice) => void }) {
  const [items, setItems] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState<number | null>(null);
  const load = () => { setLoading(true); api<Application[]>("/applications/").then(setItems).catch(e => setNotice({ kind: "error", text: e.message })).finally(() => setLoading(false)); };
  useEffect(load, [role]);
  const filtered = items.filter(a => `${a.company_name} ${a.job_title} ${a.student_name} ${a.student_email}`.toLowerCase().includes(search.toLowerCase()));
  const updateStatus = async (id: number, status: Application["status"]) => {
    setUpdating(id);
    try { await api(`/applications/${id}/status/`, { method: "PATCH", body: JSON.stringify({ status }) }); setNotice({ kind: "success", text: `Application marked ${titleCase(status)}.` }); load(); }
    catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Could not update status." }); }
    finally { setUpdating(null); }
  };
  return <div className="content-page"><PageHeading eyebrow={role === "student" ? "YOUR CAREER JOURNEY" : role === "recruiter" ? "CANDIDATE PIPELINE" : "PLACEMENT RECORDS"} title={role === "student" ? "My applications" : role === "recruiter" ? "Applicants" : "All applications"} description={role === "student" ? "Track the progress of every opportunity you've applied to." : role === "recruiter" ? "Review candidate profiles and update application decisions." : "A college-wide view of student applications and outcomes."} />
    <div className="table-panel"><div className="table-toolbar"><div><strong>{filtered.length} records</strong><span> · {role === "student" ? "Your submissions" : "Latest first"}</span></div><div className="table-tag"><Activity size={14} /> Live records</div></div>{loading ? <LoadingRows /> : filtered.length ? <div className="table-scroll"><table><thead><tr>{role !== "student" && <th>STUDENT</th>}<th>OPPORTUNITY</th>{role !== "student" && <th>ACADEMICS</th>}{role !== "student" && <th>RESUME</th>}<th>APPLIED ON</th><th>STATUS</th>{role === "recruiter" && <th>ACTION</th>}</tr></thead><tbody>{filtered.map(a => <tr key={a.id}>{role !== "student" && <td><div className="person-cell"><div className="avatar small-avatar">{initials(a.student_name)}</div><div><strong>{a.student_name}</strong><small>{a.student_email}</small></div></div></td>}<td><div className="table-primary">{a.job_title}</div><div className="table-secondary">{a.company_name}</div></td>{role !== "student" && <td><div className="table-primary">{a.student_cgpa ?? "—"} CGPA</div><div className="table-secondary">{a.student_branch || "Branch not added"} · {a.student_backlogs ?? "—"} backlogs</div></td>}{role !== "student" && <td>{a.student_has_resume ? <button className="resume-link resume-button" onClick={() => downloadFile(`/accounts/students/${a.student_id}/resume/`, `${a.student_name}-resume`).catch(e => setNotice({ kind: "error", text: e.message }))}>Download <ArrowUpRight size={13} /></button> : <span className="muted small">Not uploaded</span>}</td>}<td>{new Date(a.applied_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}</td><td><StatusPill status={a.status} /></td>{role === "recruiter" && <td>{a.status === "REJECTED" || a.status === "SELECTED" ? <span className="muted small">Finalised</span> : <select className="status-select" disabled={updating === a.id} value="" onChange={e => updateStatus(a.id, e.target.value as Application["status"])}><option value="" disabled>Update status</option><option value="SHORTLISTED">Shortlist</option><option value="SELECTED">Select</option><option value="REJECTED">Reject</option></select>}</td>}</tr>)}</tbody></table></div> : <EmptyState title="No applications to show" detail={role === "student" ? "When you apply to a placement drive, it will appear here." : "Applications will appear as students apply to your drives."} />}</div>
  </div>;
}

function ApprovalsPage({ search, setNotice }: { search: string; setNotice: (n: Notice) => void }) {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState<number | null>(null);
  const load = () => { setLoading(true); api<any[]>("/accounts/recruiters/pending/").then(setItems).catch(e => setNotice({ kind: "error", text: e.message })).finally(() => setLoading(false)); };
  useEffect(load, []);
  const filtered = items.filter(r => `${r.username} ${r.email}`.toLowerCase().includes(search.toLowerCase()));
  const approve = async (id: number) => { setBusy(id); try { await api(`/accounts/recruiters/${id}/approve/`, { method: "POST" }); setNotice({ kind: "success", text: "Recruiter approved. They can now publish placement drives." }); load(); } catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Approval failed." }); } finally { setBusy(null); } };
  return <div className="content-page"><PageHeading eyebrow="TRUST & ACCESS" title="Recruiter approvals" description="Verify company accounts before they can publish opportunities to your students." /><div className="approval-summary"><div className="approval-summary-icon"><ShieldCheck size={22} /></div><div><strong>Keep your placement network trusted</strong><p>Only verified email accounts appear here. Approving a recruiter grants access to drive creation and applicant management.</p></div><span className="status-pill pending">{items.length} awaiting review</span></div><div className="table-panel"><div className="table-toolbar"><div><strong>Pending requests</strong><span> · {filtered.length} recruiters</span></div></div>{loading ? <LoadingRows /> : filtered.length ? <div className="table-scroll"><table><thead><tr><th>RECRUITER</th><th>EMAIL</th><th>COLLEGE</th><th>EMAIL STATUS</th><th>ACTION</th></tr></thead><tbody>{filtered.map(r => <tr key={r.id}><td><div className="person-cell"><div className="avatar small-avatar">{initials(r.username)}</div><strong>{r.username}</strong></div></td><td>{r.email}</td><td>{r.college_name}</td><td><span className="status-pill success"><CheckCircle2 size={12} /> Verified</span></td><td><button className="btn btn-primary btn-small" disabled={busy === r.id} onClick={() => approve(r.id)}>{busy === r.id ? "Approving…" : <><Check size={14} /> Approve</>}</button></td></tr>)}</tbody></table></div> : <EmptyState title="No pending requests" detail="All verified recruiter requests have been reviewed." />}</div></div>;
}

function StudentsPage({ search }: { search: string }) {
  const [students, setStudents] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  useEffect(() => { api<User[]>("/accounts/students/").then(setStudents).catch(() => setStudents([])).finally(() => setLoading(false)); }, []);
  const filtered = students.filter(s => `${s.username} ${s.email} ${s.roll_number} ${s.branch}`.toLowerCase().includes(search.toLowerCase()));
  return <div className="content-page"><PageHeading eyebrow="CAMPUS DIRECTORY" title="Student directory" description="A consolidated view of students registered in your institution." /><div className="table-panel"><div className="table-toolbar"><div><strong>{filtered.length} students</strong><span> · Your institution</span></div></div>{loading ? <LoadingRows /> : filtered.length ? <div className="table-scroll"><table><thead><tr><th>STUDENT</th><th>ROLL NUMBER</th><th>BRANCH</th><th>CGPA</th><th>BACKLOGS</th><th>EMAIL</th></tr></thead><tbody>{filtered.map(s => <tr key={s.id}><td><div className="person-cell"><div className="avatar small-avatar">{initials(s.username)}</div><strong>{s.username}</strong></div></td><td>{s.roll_number || "—"}</td><td>{s.branch || "—"}</td><td><strong>{s.cgpa ?? "—"}</strong></td><td>{s.backlogs ?? "—"}</td><td>{s.email}</td></tr>)}</tbody></table></div> : <EmptyState title="No student records found" detail="Student accounts will appear here after registration." />}</div></div>;
}

function ProfilePage({ user, setNotice }: { user: User; setNotice: (n: Notice) => void }) {
  const [form, setForm] = useState({ roll_number: user.roll_number || "", branch: user.branch || "", cgpa: user.cgpa || "", backlogs: user.backlogs === null ? "" : String(user.backlogs) });
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [resumeUploaded, setResumeUploaded] = useState(user.resume_uploaded);
  const [saving, setSaving] = useState(false);
  const submit = async (e: FormEvent) => {
    e.preventDefault(); setSaving(true);
    try {
      const body = new FormData();
      body.append("roll_number", form.roll_number);
      body.append("branch", form.branch);
      if (form.cgpa !== "") body.append("cgpa", form.cgpa);
      if (form.backlogs !== "") body.append("backlogs", form.backlogs);
      if (resumeFile) body.append("resume", resumeFile);
      const updated = await api<{ resume_uploaded: boolean }>("/accounts/student/profile/", { method: "PATCH", body });
      setResumeUploaded(updated.resume_uploaded);
      setResumeFile(null);
      setNotice({ kind: "success", text: "Your academic profile has been updated." });
    } catch (e) { setNotice({ kind: "error", text: e instanceof Error ? e.message : "Could not save profile." }); }
    finally { setSaving(false); }
  };
  return <div className="content-page"><PageHeading eyebrow="YOUR INFORMATION" title="My profile" description="Keep your academic details up to date so eligibility checks stay accurate." /><div className="profile-layout"><section className="profile-card"><div className="profile-cover"><div className="profile-avatar">{initials(user.username)}</div></div><div className="profile-identity"><h3>{user.username}</h3><p>{user.email}</p><span className="status-pill success"><CheckCircle2 size={12} /> Email verified</span></div><div className="profile-details"><div><span>College</span><strong>{user.college_name}</strong></div><div><span>Account type</span><strong>Student</strong></div><div><span>Resume</span>{resumeUploaded ? <button className="resume-link resume-button" onClick={() => downloadFile(`/accounts/students/${user.id}/resume/`, `${user.username}-resume`).catch(e => setNotice({ kind: "error", text: e.message }))}>Download uploaded resume <ArrowUpRight size={13} /></button> : <strong>Not uploaded</strong>}</div></div></section><section className="panel profile-form-panel"><div className="panel-heading"><div><h3>Academic information</h3><p>These details are used to determine drive eligibility.</p></div></div><form className="modal-form" onSubmit={submit}><div className="form-grid"><label>Roll number<input value={form.roll_number} onChange={e => setForm({ ...form, roll_number: e.target.value })} placeholder="Your college roll number" /></label><label>Branch / department<input value={form.branch} onChange={e => setForm({ ...form, branch: e.target.value })} placeholder="e.g. Computer Science" /></label><label>Current CGPA<input type="number" min="0" max="10" step=".01" value={form.cgpa} onChange={e => setForm({ ...form, cgpa: e.target.value })} placeholder="Out of 10" /></label><label>Active backlogs<input type="number" min="0" value={form.backlogs} onChange={e => setForm({ ...form, backlogs: e.target.value })} placeholder="0" /></label><label className="full-field">Resume (PDF, DOC or DOCX · max 5 MB)<input type="file" accept=".pdf,.doc,.docx" onChange={e => setResumeFile(e.target.files?.[0] || null)} /></label></div><div className="modal-actions"><button className="btn btn-primary" disabled={saving}>{saving ? "Saving…" : "Save changes"} <Check size={15} /></button></div></form></section></div></div>;
}
function PageHeading({ eyebrow, title, description, action }: { eyebrow: string; title: string; description: string; action?: ReactNode }) {
  return <div className="page-heading"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>{action}</div>;
}
function Modal({ title, subtitle, onClose, children }: { title: string; subtitle: string; onClose: () => void; children: ReactNode }) {
  return <div className="modal-backdrop" onMouseDown={e => { if (e.target === e.currentTarget) onClose(); }}><div className="modal"><div className="modal-header"><div><h2>{title}</h2><p>{subtitle}</p></div><button className="icon-button" onClick={onClose}><X size={19} /></button></div>{children}</div></div>;
}
function StatusPill({ status }: { status: string }) {
  const cls = status.toLowerCase();
  return <span className={`status-pill ${cls}`}>{status === "APPLIED" ? <Clock3 size={12} /> : status === "SHORTLISTED" ? <CheckCircle2 size={12} /> : status === "SELECTED" ? <Check size={12} /> : <CircleX size={12} />}{titleCase(status)}</span>;
}
function CompanyAvatar({ name, large = false }: { name: string; large?: boolean }) {
  const colors = ["#e9efff", "#e8f7f1", "#fff1e7", "#f1ebff", "#e8f4fb"];
  const index = name.split("").reduce((n, c) => n + c.charCodeAt(0), 0) % colors.length;
  return <div className={large ? "company-avatar large" : "company-avatar"} style={{ background: colors[index] }}>{name.trim().slice(0, 1).toUpperCase()}</div>;
}
function EmptyState({ title, detail }: { title: string; detail: string }) { return <div className="empty-state"><div className="empty-icon"><BriefcaseBusiness size={22} /></div><strong>{title}</strong><p>{detail}</p></div>; }
function LoadingRows() { return <div className="loading-rows">{[1,2,3].map(n => <div className="loading-row" key={n}><span className="skeleton" /><span className="skeleton" /><span className="skeleton" /></div>)}</div>; }
function TrophyIcon({ size = 18 }: { size?: number }) { return <GraduationCap size={size} />; }
function initials(name: string) { return name.split(/[\s._-]+/).filter(Boolean).slice(0, 2).map(p => p[0]).join("").toUpperCase(); }
function titleCase(value: string) { return value.toLowerCase().replace(/\b\w/g, c => c.toUpperCase()); }

export default App;
