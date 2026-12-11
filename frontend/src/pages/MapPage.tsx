import { useEffect, useState, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { apiRequest } from "../api/client";

export default function MapPage() {
  const [mapData, setMapData] = useState<any>(null);
  const [char, setChar] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Анимация
  const [animatedPos, setAnimatedPos] = useState(0);
  const [isAnimating, setIsAnimating] = useState(false);

  // Активный узел (модалка)
  const [activeNode, setActiveNode] = useState<any>(null);
  const [isNodeLoading, setIsNodeLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const animationRef = useRef<number | null>(null);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const shouldAnimate = searchParams.get("animate") === "true";

  // Загрузка данных при старте
  useEffect(() => {
    Promise.all([apiRequest("/map"), apiRequest("/characters/me")])
      .then(([map, character]) => {
        setMapData(map);
        setChar(character);
        setAnimatedPos(character.distance_walked_m);

        if (shouldAnimate && character.today.remaining_today_m > 0) {
          startJourney(character.distance_walked_m, map.nodes, character);
        }
      })
      .catch((err) => {
        alert("Ошибка загрузки карты: " + err.message);
        navigate("/dashboard");
      })
      .finally(() => setLoading(false));

    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    };
  }, []);

  const startJourney = (start: number, nodes: any[], character: any) => {
    // Ищем ближайший узел строго впереди
    const nextNode = nodes.find((n: any) => n.position_m > start);
    let targetPos = start + character.today.remaining_today_m;

    // Если узел в пределах лимита, едем до него
    if (nextNode && nextNode.position_m <= targetPos) {
      targetPos = nextNode.position_m;
    }

    if (start === targetPos) return;

    setIsAnimating(true);
    const duration = 2000;
    const startTime = performance.now();

    const step = (currentTime: number) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);

      const current = start + (targetPos - start) * progress;
      setAnimatedPos(current);

      if (progress < 1) {
        animationRef.current = requestAnimationFrame(step);
      } else {
        setIsAnimating(false);
        // Если доехали ровно до узла — открываем его
        if (nextNode && Math.abs(targetPos - nextNode.position_m) < 1) {
          openNodeModal(nextNode.id);
        }
      }
    };
    animationRef.current = requestAnimationFrame(step);
  };

  const openNodeModal = async (nodeId: number) => {
    setIsNodeLoading(true);
    try {
      const nodeDetails = await apiRequest(`/map/nodes/${nodeId}`);
      setActiveNode(nodeDetails);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setIsNodeLoading(false);
    }
  };

  const handleChoice = async (choiceId: string) => {
    setIsSubmitting(true);
    try {
      await apiRequest(`/map/nodes/${activeNode.id}/complete`, {
        method: "POST",
        body: JSON.stringify({ choice_id: choiceId }),
      });

      setActiveNode(null); // Закрываем модалку

      // Перезапрашиваем профиль, чтобы узнать новые лимиты после штрафов
      const updatedChar = await apiRequest("/characters/me");
      setChar(updatedChar);

      // Продолжаем путь с текущей позиции (бэкенд уже списал дистанцию до узла)
      startJourney(updatedChar.distance_walked_m, mapData.nodes, updatedChar);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading || !char || !mapData)
    return <div className="text-white text-center mt-10">Загрузка...</div>;

  const maxDistanceToShow = 3000;
  const mapHeight = maxDistanceToShow;
  const charPositionBottom = Math.max(0, animatedPos);

  return (
    <div className="min-h-screen bg-slate-900 text-white pb-24">
      {/* Шапка */}
      <div className="sticky top-0 bg-slate-900/90 backdrop-blur z-10 p-4 border-b border-slate-800 flex justify-between items-center">
        <button
          onClick={() => navigate("/dashboard")}
          disabled={isAnimating || !!activeNode}
          className="text-slate-400 disabled:opacity-50"
        >
          ← Профиль
        </button>
        <h1 className="font-bold text-emerald-400">
          {isAnimating ? "В пути..." : "Карта"}
        </h1>
        <div className="text-xs bg-slate-800 px-2 py-1 rounded">
          {animatedPos.toFixed(0)} м
        </div>
      </div>

      {/* Карта */}
      <div className="relative w-full max-w-md mx-auto mt-10">
        <div
          className="relative bg-slate-800 border-l-4 border-slate-700 overflow-hidden"
          style={{ height: `${mapHeight}px`, borderRadius: "8px" }}
        >
          <div className="absolute left-1/2 top-0 bottom-0 w-1 border-l-2 border-dashed border-slate-600 -translate-x-1/2"></div>

          {/* Маркер */}
          <div
            className={`absolute left-1/2 -translate-x-1/2 z-20 ${isAnimating ? "" : "transition-all duration-300"}`}
            style={{ bottom: `${charPositionBottom}px` }}
          >
            <div className="w-12 h-12 bg-emerald-500 rounded-full flex items-center justify-center text-2xl shadow-[0_0_20px_rgba(16,185,129,0.8)] border-2 border-white">
              🧙‍♂️
            </div>
          </div>

          {/* Узлы */}
          {mapData.nodes.map((node: any) => {
            const distanceToNode = node.position_m - char.distance_walked_m;
            if (distanceToNode > maxDistanceToShow) return null;
            const isCompleted = char.distance_walked_m > node.position_m;
            const canReach = distanceToNode <= char.today.remaining_today_m;

            return (
              <div
                key={node.id}
                className="absolute left-1/2 -translate-x-1/2 flex flex-col items-center z-10"
                style={{ bottom: `${node.position_m}px` }}
              >
                <div
                  className={`w-12 h-12 rounded-full flex items-center justify-center text-2xl shadow-lg border-2 mb-8
                    ${isCompleted ? "bg-slate-600 border-slate-500 opacity-50" : canReach ? "bg-amber-500 border-amber-300 animate-pulse" : "bg-slate-700 border-slate-600 opacity-50"}`}
                >
                  {isCompleted ? "✅" : canReach ? "❗" : "🔒"}
                </div>
                <div
                  className={`absolute -bottom-6 text-xs font-bold whitespace-nowrap ${canReach && !isCompleted ? "text-amber-300" : "text-slate-500"}`}
                >
                  {node.title}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Нижняя плашка */}
      <div className="fixed bottom-0 left-0 right-0 max-w-md mx-auto p-4 bg-slate-900 border-t border-slate-800">
        {char.today.remaining_today_m > 0 ? (
          <div className="text-center">
            <p className="text-sm text-slate-400 mb-2">
              Осталось пройти:{" "}
              <span className="text-emerald-400 font-bold">
                {char.today.remaining_today_m} м
              </span>
            </p>
            <button
              onClick={() => navigate("/log")}
              className="w-full bg-slate-800 py-3 rounded-xl font-bold text-sm"
            >
              + Добавить активности
            </button>
          </div>
        ) : (
          <button
            onClick={() => navigate("/dashboard")}
            className="w-full bg-emerald-500 py-3 rounded-xl font-bold text-sm"
          >
            Завершить день
          </button>
        )}
      </div>

      {/* МОДАЛЬНОЕ ОКНО УЗЛА */}
      {activeNode && (
        <div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 backdrop-blur-sm">
          <div className="bg-slate-800 w-full max-w-sm rounded-2xl p-6 border border-slate-700 shadow-2xl animate-fade-in-up">
            {isNodeLoading ? (
              <div className="text-center py-10">Загрузка...</div>
            ) : (
              <>
                <h2 className="text-2xl font-bold text-amber-400 mb-2">
                  {activeNode.title}
                </h2>
                <p className="text-slate-300 mb-6">{activeNode.description}</p>

                <div className="space-y-3">
                  {activeNode.fallback && (
                    <button
                      onClick={() => handleChoice(activeNode.fallback.id)}
                      disabled={isSubmitting}
                      className="w-full bg-slate-700 hover:bg-slate-600 py-3 rounded-xl font-bold disabled:opacity-50"
                    >
                      {activeNode.fallback.label}
                    </button>
                  )}

                  {activeNode.choices.map((choice: any) => (
                    <button
                      key={choice.id}
                      onClick={() => handleChoice(choice.id)}
                      disabled={!choice.available || isSubmitting}
                      className={`w-full text-left p-4 rounded-xl border transition-all
                        ${!choice.available ? "bg-slate-800/50 border-slate-700 opacity-50" : "bg-slate-700 border-emerald-500 hover:bg-slate-600"}`}
                    >
                      <div className="font-bold">{choice.label}</div>
                      {choice.requirement && (
                        <div className="text-xs mt-1 text-slate-400">
                          Нужно:{" "}
                          {choice.requirement.stat === "strength"
                            ? "Сила"
                            : "Интеллект"}{" "}
                          {choice.requirement.min} (У вас:{" "}
                          {choice.current_value})
                        </div>
                      )}
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
