export const API_BASE = import.meta.env.VITE_API_URL || "/api";

export type Role = "student" | "recruiter" | "tpo";
export type User = {
  id: number;
  username: string;
  email: string;
  role: Role;
  college: number | null;
  college_name: string | null;
  is_email_verified: boolean;
  is_recruiter_approved: boolean;
  roll_number: string;
  branch: string;
  cgpa: string | null;
  backlogs: number | null;
  resume_uploaded: boolean;
};
export type Drive = {
  id: number;
  company_name: string;
  job_title: string;
  description: string;
  location: string;
  package: string;
  minimum_cgpa: string;
  maximum_backlogs: number;
  deadline: string;
  is_active: boolean;
  recruiter_name: string;
  college_name: string;
  applications_count: number;
};
export type Application = {
  id: number;
  drive: number;
  company_name: string;
  job_title: string;
  drive_deadline: string;
  student_name: string;
  student_email: string;
  student_roll_number: string;
  student_branch: string;
  student_cgpa: string | null;
  student_backlogs: number | null;
  student_id: number;
  student_has_resume: boolean;
  status: "APPLIED" | "SHORTLISTED" | "REJECTED" | "SELECTED";
  applied_at: string;
};
export type College = { id: number; name: string; email_domain: string };

export function getToken() {
  return localStorage.getItem("cc_access");
}
export function saveTokens(access: string, refresh: string) {
  localStorage.setItem("cc_access", access);
  localStorage.setItem("cc_refresh", refresh);
}
export function clearTokens() {
  localStorage.removeItem("cc_access");
  localStorage.removeItem("cc_refresh");
}

async function refreshAccessToken(): Promise<string | null> {
  const refresh = localStorage.getItem("cc_refresh");
  if (!refresh) return null;
  try {
    const response = await fetch(`${API_BASE}/accounts/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!response.ok) return null;
    const payload = await response.json();
    if (!payload.access) return null;
    localStorage.setItem("cc_access", payload.access);
    return payload.access as string;
  } catch {
    return null;
  }
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const send = (token: string | null) => {
    const headers = new Headers(options.headers || {});
    if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
    if (token) headers.set("Authorization", `Bearer ${token}`);
    return fetch(`${API_BASE}${path}`, { ...options, headers });
  };

  let response = await send(getToken());
  if (response.status === 401 && !path.includes("/accounts/token/refresh/")) {
    const refreshed = await refreshAccessToken();
    if (refreshed) response = await send(refreshed);
    else clearTokens();
  }

  const payload = response.status === 204 ? null : await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof payload === "object" && payload !== null
      ? Object.entries(payload).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : String(value)}`).join(" · ")
      : "Something went wrong. Please try again.";
    throw new Error(message || "Request failed.");
  }
  return payload as T;
}


export async function downloadFile(path: string, filename: string) {
  const send = (token: string | null) => fetch(`${API_BASE}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  let response = await send(getToken());
  if (response.status === 401) {
    const refreshed = await refreshAccessToken();
    if (refreshed) response = await send(refreshed);
    else clearTokens();
  }
  if (!response.ok) throw new Error("Could not download this file. Check your access and try again.");
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
