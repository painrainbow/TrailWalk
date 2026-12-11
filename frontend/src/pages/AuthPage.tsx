import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest, setToken } from "../api/client";

export default function AuthPage() {
  const [register, setRegister] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  async function submit(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setError("");
    try {
      const result = await apiRequest(register ? "/auth/register" : "/auth/login", {
        method: "POST", body: JSON.stringify({ email, password }),
      });
      setToken(result.access_token);
      navigate(register ? "/" : "/dashboard", { replace: true });
    } catch (e) { setError(e instanceof Error ? e.message : "Ошибка"); }
    finally { setBusy(false); }
  }
  return <main className="min-h-screen text-white p-6 flex flex-col justify-center">
    <h1 className="text-3xl font-bold text-emerald-500 mb-6">TrailWalk</h1>
    <h2 className="text-xl mb-4">{register ? "Регистрация" : "Вход"}</h2>
    <form onSubmit={submit} className="space-y-4">
      <label className="block">Электронная почта<input className="block w-full bg-slate-800 p-3 rounded-lg mt-1" type="email" autoComplete="email" required maxLength={254} value={email} onChange={e => setEmail(e.target.value)} /></label>
      <label className="block">Пароль (от 12 символов)<input className="block w-full bg-slate-800 p-3 rounded-lg mt-1" type="password" autoComplete={register ? "new-password" : "current-password"} required minLength={12} maxLength={128} value={password} onChange={e => setPassword(e.target.value)} /></label>
      {error && <p role="alert" className="text-red-400">{error}</p>}
      <button disabled={busy} className="w-full bg-emerald-600 rounded-lg p-3 font-bold">{busy ? "Загрузка…" : register ? "Зарегистрироваться" : "Войти"}</button>
      <button type="button" disabled={busy} className="text-emerald-400" onClick={() => {setRegister(!register);setError("");}}>{register ? "Уже есть аккаунт? Войти" : "Нет аккаунта? Регистрация"}</button>
    </form>
  </main>;
}
