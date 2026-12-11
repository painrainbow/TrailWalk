import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../api/client";

export default function LogPage() {
  // Состояние для режима силы (по умолчанию калории)
  const [localStrengthMode, setLocalStrengthMode] = useState<
    "calories" | "exercises"
  >("calories");

  const [steps, setSteps] = useState("");
  const [caloriesIn, setCaloriesIn] = useState("");
  const [caloriesOut, setCaloriesOut] = useState("");
  const [pushups, setPushups] = useState("");
  const [pullups, setPullups] = useState("");
  const [squats, setSquats] = useState("");
  const [plank, setPlank] = useState("");

  const [pages, setPages] = useState("");
  const [finishedBook, setFinishedBook] = useState(false);
  const [bookPages, setBookPages] = useState("");

  const [loading, setLoading] = useState(false);
  const [checking, setChecking] = useState(true);
  const [alreadyLogged, setAlreadyLogged] = useState(false);

  const navigate = useNavigate();

  useEffect(() => {
    apiRequest("/characters/me")
      .then((char) => {
        if (char.today && char.today.steps > 0) {
          setAlreadyLogged(true);
        }
        // Ставим режим, который был выбран при создании (для удобства)
        if (char.strength_mode === "exercises") {
          setLocalStrengthMode("exercises");
        }
      })
      .catch((err) => {
        if (err.message.includes("404")) navigate("/");
      })
      .finally(() => setChecking(false));
  }, [navigate]);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const payload: any = {
        steps: parseInt(steps) || 0,
        pages_read: parseInt(pages) || 0,
        finished_book: finishedBook,
        book_total_pages: parseInt(bookPages) || 0,
        strength_mode: localStrengthMode, // <-- Отправляем выбранный режим
      };

      // Заполняем нужные поля в зависимости от режима
      if (localStrengthMode === "calories") {
        payload.calories_in = parseInt(caloriesIn) || 0;
        payload.calories_out = parseInt(caloriesOut) || 0;
        payload.exercises = {};
      } else {
        payload.calories_in = 0;
        payload.calories_out = 0;
        payload.exercises = {
          pushups: parseInt(pushups) || 0,
          pullups: parseInt(pullups) || 0,
          squats: parseInt(squats) || 0,
          plank_sec: parseInt(plank) || 0,
        };
      }

      await apiRequest("/logs", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      navigate("/map?animate=true");
    } catch (err: any) {
      alert(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (checking)
    return (
      <div className="min-h-screen bg-slate-900 text-white flex justify-center items-center">
        Проверка...
      </div>
    );

  if (alreadyLogged) {
    return (
      <div className="min-h-screen bg-slate-900 text-white p-6 flex flex-col justify-center items-center">
        <div className="bg-slate-800 p-8 rounded-2xl border border-slate-700 text-center max-w-sm w-full shadow-xl">
          <div className="text-5xl mb-4">🌙</div>
          <h2 className="text-xl font-bold text-emerald-400 mb-2">
            На сегодня всё!
          </h2>
          <p className="text-slate-400 mb-6 text-sm">
            Вы уже внесли свои данные. Отдохните и возвращайтесь завтра.
          </p>
          <button
            onClick={() => navigate("/dashboard")}
            className="w-full bg-slate-700 hover:bg-slate-600 py-3 rounded-xl font-bold transition-colors"
          >
            На главную
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6 pb-24">
      <div className="flex items-center mb-6">
        <button
          onClick={() => navigate("/dashboard")}
          className="text-slate-400 mr-4 p-2"
        >
          ←
        </button>
        <h1 className="text-2xl font-bold">Дневник</h1>
      </div>

      <div className="space-y-5">
        {/* Шаги */}
        <div>
          <label className="block text-sm mb-1 text-emerald-400 font-medium">
            Шаги
          </label>
          <input
            type="number"
            value={steps}
            onChange={(e) => setSteps(e.target.value)}
            className="w-full bg-slate-800 border border-slate-700 rounded-xl p-4 text-lg focus:border-emerald-500 outline-none"
            placeholder="0"
          />
        </div>

        {/* Сила с переключателем */}
        <div className="bg-slate-800/40 p-4 rounded-xl border border-slate-700/50">
          <h2 className="text-sm font-bold text-amber-400 mb-3">
            Как сегодня качаем Силу?
          </h2>

          {/* Переключатель */}
          <div className="grid grid-cols-2 gap-2 mb-4">
            <button
              onClick={() => setLocalStrengthMode("calories")}
              className={`py-2 rounded-lg text-sm font-medium transition-colors ${localStrengthMode === "calories" ? "bg-amber-600 text-white" : "bg-slate-800 text-slate-400"}`}
            >
              🍔 Калории
            </button>
            <button
              onClick={() => setLocalStrengthMode("exercises")}
              className={`py-2 rounded-lg text-sm font-medium transition-colors ${localStrengthMode === "exercises" ? "bg-amber-600 text-white" : "bg-slate-800 text-slate-400"}`}
            >
              💪 Упражнения
            </button>
          </div>

          {localStrengthMode === "calories" ? (
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Съедено (ккал)
                </label>
                <input
                  type="number"
                  value={caloriesIn}
                  onChange={(e) => setCaloriesIn(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Потрачено (ккал)
                </label>
                <input
                  type="number"
                  value={caloriesOut}
                  onChange={(e) => setCaloriesOut(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Отжимания
                </label>
                <input
                  type="number"
                  value={pushups}
                  onChange={(e) => setPushups(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Подтягивания
                </label>
                <input
                  type="number"
                  value={pullups}
                  onChange={(e) => setPullups(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Приседания
                </label>
                <input
                  type="number"
                  value={squats}
                  onChange={(e) => setSquats(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
              <div>
                <label className="block text-xs mb-1 text-slate-400">
                  Планка (сек)
                </label>
                <input
                  type="number"
                  value={plank}
                  onChange={(e) => setPlank(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-amber-500 outline-none"
                  placeholder="0"
                />
              </div>
            </div>
          )}
        </div>

        {/* Интеллект */}
        <div className="bg-slate-800/40 p-4 rounded-xl border border-slate-700/50 space-y-3">
          <div>
            <label className="block text-sm mb-1 text-blue-400 font-medium">
              Прочитано страниц
            </label>
            <input
              type="number"
              value={pages}
              onChange={(e) => setPages(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 focus:border-blue-500 outline-none"
              placeholder="0"
            />
          </div>
          <div className="flex items-center space-x-2 pt-2">
            <input
              type="checkbox"
              id="finishedBook"
              checked={finishedBook}
              onChange={(e) => setFinishedBook(e.target.checked)}
              className="w-4 h-4 accent-blue-500"
            />
            <label htmlFor="finishedBook" className="text-sm text-slate-300">
              Закончил книгу сегодня?
            </label>
          </div>
          {finishedBook && (
            <div>
              <label className="block text-xs mb-1 text-slate-400">
                Сколько страниц было в книге?
              </label>
              <input
                type="number"
                value={bookPages}
                onChange={(e) => setBookPages(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm focus:border-blue-500 outline-none"
                placeholder="300"
              />
            </div>
          )}
        </div>

        <button
          onClick={handleSubmit}
          disabled={loading || !steps}
          className="w-full bg-emerald-500 hover:bg-emerald-600 text-white text-lg font-bold py-4 rounded-xl mt-4 transition-transform active:scale-[0.98] disabled:opacity-50"
        >
          {loading ? "Сохранение..." : "Завершить день"}
        </button>
      </div>
    </div>
  );
}
