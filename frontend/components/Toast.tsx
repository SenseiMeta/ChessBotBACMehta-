"use client";

import { createContext, useCallback, useContext, useState } from "react";

type Toast = { id: number; message: string; error?: boolean };
type ToastFn = (message: string, error?: boolean) => void;

const ToastContext = createContext<ToastFn | null>(null);

export function useToast(): ToastFn {
  const ctx = useContext(ToastContext);
  return useCallback(
    (message: string, error?: boolean) => {
      if (ctx) ctx(message, error);
    },
    [ctx]
  );
}

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const add = useCallback((message: string, error?: boolean) => {
    const id = Date.now();
    setToasts((t) => [...t, { id, message, error }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4000);
  }, []);

  return (
    <ToastContext.Provider value={add}>
      {children}
      <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 pointer-events-none">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`pointer-events-auto rounded-lg border px-4 py-2 text-sm shadow-lg ${
              t.error
                ? "border-red-200 bg-red-50 text-red-800"
                : "border-gray-200 bg-white text-gray-900"
            }`}
          >
            {t.message}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}
