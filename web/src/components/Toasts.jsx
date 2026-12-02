import { useEffect, useState } from "preact/hooks";

let push = () => {};
export const toast = (msg, ms = 2600) => push(msg, ms);

export function Toasts() {
  const [items, setItems] = useState([]);
  useEffect(() => {
    let n = 0;
    push = (msg, ms) => {
      const id = ++n;
      setItems((list) => [...list, { id, msg }]);
      setTimeout(() => setItems((list) => list.filter((t) => t.id !== id)), ms);
    };
  }, []);
  return (
    <div class="pointer-events-none fixed inset-x-0 bottom-5 z-20 flex flex-col items-center gap-2 px-4" role="status">
      {items.map((t) => (
        <div key={t.id} class="max-w-md animate-rise rounded-chip border-2 border-line bg-ink px-4 py-2 text-sm font-bold break-words text-paper shadow-sticker-sm">
          {t.msg}
        </div>
      ))}
    </div>
  );
}
