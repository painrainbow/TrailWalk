const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
export const getToken = () => sessionStorage.getItem("trailwalk_token");
export const setToken = (token: string) => sessionStorage.setItem("trailwalk_token", token);
export const clearToken = () => sessionStorage.removeItem("trailwalk_token");
export async function apiRequest(endpoint: string, options: RequestInit = {}) {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${API_URL}${endpoint}`, { ...options, headers });
  if (!response.ok) {
    if (response.status === 401 && !endpoint.startsWith("/auth/")) {
      clearToken();
      window.location.replace("/login");
    }
    const data = await response.json().catch(() => ({}));
    throw new Error(typeof data.detail === "string" ? data.detail : "Проверьте введенные данные");
  }
  return response.status === 204 ? null : response.json();
}
