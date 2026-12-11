import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api/client";

export default function Onboarding() {
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleCreate = async () => {
    if (!name.trim()) {
      setError("Введите имя");
      return;
    }
    setLoading(true);
    setError("");

    try {
      // Отправляем дефолтный режим, его можно будет поменять в логах
      await apiRequest("/characters", {
        method: "POST",
        body: JSON.stringify({ name, strength_mode: "calories" }),
      });
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6 flex flex-col justify-center">
      <h1 className="text-3xl font-bold mb-2 text-emerald-500">TrailWalk</h1>
      <p className="text-slate-400 mb-8">
        Начни свой путь к здоровью в формате RPG
      </p>

      <div className="space-y-4">
        <div>
          <label className="block text-sm mb-1 text-slate-300">
            Как тебя зовут, путник?
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-emerald-500"
            placeholder="Введи имя..."
          />
        </div>

        {error && <p className="text-red-400 text-sm">{error}</p>}

        <button
          onClick={handleCreate}
          disabled={loading}
          className="w-full bg-emerald-500 hover:bg-emerald-600 text-white font-bold py-3 rounded-lg mt-4 transition-colors disabled:opacity-50"
        >
          {loading ? "Создаем..." : "Начать приключение"}
        </button>
      </div>
    </div>
  );
}
