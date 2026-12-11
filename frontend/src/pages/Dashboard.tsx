import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest, clearToken } from "../api/client";

export default function Dashboard() {
  const [char, setChar] = useState<any>(null);
  const navigate = useNavigate();

  useEffect(() => {
    apiRequest("/characters/me")
      .then(setChar)
      .catch(() => {
        window.location.href = "/";
      });
  }, []);

  if (!char)
    return (
      <div className="min-h-screen bg-slate-900 text-white flex justify-center items-center">
        Загрузка...
      </div>
    );

  return (
    <div className="min-h-screen bg-slate-900 text-white p-4 pb-20">
      <button className="text-sm text-slate-400 mb-4" onClick={async () => {
        try { await apiRequest("/auth/logout", { method: "POST" }); }
        finally { clearToken(); navigate("/login", { replace: true }); }
      }}>Выйти</button>
      {/* Шапка с аватаром */}
      <div className="flex items-center space-x-4 mb-6">
        <div className="w-16 h-16 bg-slate-700 rounded-full flex items-center justify-center text-3xl shadow-lg border-2 border-emerald-500">
          🧙‍♂️
        </div>
        <div>
          <h1 className="text-xl font-bold">{char.name}</h1>
          <p className="text-sm text-slate-400">
            Путь: {char.progress_percent.toFixed(1)}%
          </p>
        </div>
      </div>

      {/* Прогресс-бар карты */}
      <div className="mb-6">
        <div className="flex justify-between text-xs text-slate-400 mb-1">
          <span>Старт</span>
          <span>Финиш (100 км)</span>
        </div>
        <div className="h-3 bg-slate-800 rounded-full overflow-hidden">
          <div
            className="h-full bg-emerald-500 rounded-full"
            style={{ width: `${Math.max(1, char.progress_percent)}%` }}
          ></div>
        </div>
      </div>

      {/* Характеристики */}
      <div className="bg-slate-800 rounded-xl p-4 mb-4 shadow-lg">
        <h2 className="text-slate-300 font-bold mb-3 border-b border-slate-700 pb-2">
          Характеристики
        </h2>
        <div className="grid grid-cols-3 gap-2 text-center">
          <div>
            <div className="text-emerald-400 text-xs mb-1">Выносливость</div>
            <div className="text-2xl font-black">{char.levels.endurance}</div>
            <div className="text-[10px] text-slate-500">
              {char.xp.endurance} XP
            </div>
          </div>
          <div>
            <div className="text-red-400 text-xs mb-1">Сила</div>
            <div className="text-2xl font-black">{char.levels.strength}</div>
            <div className="text-[10px] text-slate-500">
              {char.xp.strength} XP
            </div>
          </div>
          <div>
            <div className="text-blue-400 text-xs mb-1">Интеллект</div>
            <div className="text-2xl font-black">{char.levels.intellect}</div>
            <div className="text-[10px] text-slate-500">
              {char.xp.intellect} XP
            </div>
          </div>
        </div>
      </div>

      {/* Статы на сегодня */}
      <div className="bg-slate-800 rounded-xl p-4 mb-6 shadow-lg">
        <h2 className="text-amber-400 font-bold mb-2 flex justify-between">
          <span>Сегодня</span>
          <span>
            {char.today.distance_walked_today_m} /{" "}
            {char.today.effective_limit_m} м
          </span>
        </h2>
        <div className="h-2 bg-slate-900 rounded-full overflow-hidden mb-3">
          <div
            className="h-full bg-amber-500"
            style={{
              width: `${(char.today.distance_walked_today_m / (char.today.effective_limit_m || 1)) * 100}%`,
            }}
          ></div>
        </div>
        <p className="text-xs text-slate-400">
          Осталось пройти:{" "}
          <span className="text-white font-bold">
            {char.today.remaining_today_m} м
          </span>
        </p>
      </div>

      <div className="mt-8 text-center">
        <button
          onClick={() => {
            if (
              confirm(
                "Начать заново? Весь прогресс этого профиля будет потерян.",
              )
            ) {
              localStorage.removeItem("trailwalk_device_id");
              localStorage.removeItem("trailwalk_strength_mode");
              window.location.href = "/";
            }
          }}
          className="text-xs text-red-400 hover:text-red-300 underline"
        >
          Сбросить профиль (Создать другого персонажа)
        </button>
      </div>

      {/* Кнопки навигации (фиксируем внизу экрана) */}
      <div className="fixed bottom-0 left-0 right-0 p-4 bg-slate-900 border-t border-slate-800 flex justify-center space-x-4">
        <button
          onClick={() => navigate("/log")}
          className="flex-1 bg-slate-800 hover:bg-slate-700 text-white font-bold py-3 rounded-lg border border-slate-700 transition-colors"
        >
          + Внести данные
        </button>
        <button
          onClick={() => navigate("/map")}
          className="flex-1 bg-emerald-500 hover:bg-emerald-600 text-white font-bold py-3 rounded-lg transition-colors"
        >
          🗺️ На карту
        </button>
      </div>
    </div>
  );
}
