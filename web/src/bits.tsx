// Components that several screens share.
import { Fragment, type ReactNode, useEffect, useLayoutEffect, useRef } from "react";
import type { Dish, Issue } from "./api";

export const rupees = (n: number) => `₹${n.toLocaleString("en-IN")}`;
export const words = (s: string) => s.replaceAll("_", " ").toLowerCase();
export const DIET_LABEL = { veg: "Veg", jain: "Jain", eggetarian: "Eggetarian", nonveg: "Non-veg" };

const VEG_LABEL = { veg: "Vegetarian", egg: "Contains egg", nonveg: "Non-vegetarian" };

/** The square-and-dot mark used on Indian food labels. */
export function VegMark({ type }: { type: Dish["veg_type"] }) {
  return <span className={`vegmark ${type}`} role="img" aria-label={VEG_LABEL[type]} title={VEG_LABEL[type]} />;
}

const ICONS = {
  mic: "M9 6a3 3 0 0 1 6 0v5a3 3 0 0 1-6 0ZM5 11a7 7 0 0 0 14 0M12 18v3",
  send: "M12 19V5M6 11l6-6 6 6",
  pin: "M12 21c5-5.500 7-8.500 7-11.500a7 7 0 0 0-14 0C5 12.500 7 15.500 12 21ZM12 7.500a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z",
  shield: "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6ZM9 12l2 2 4-4",
  bag: "M5 8h14l-1 12H6ZM9 8a3 3 0 0 1 6 0",
  search: "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14ZM20 20l-4-4",
};

export function Icon({ name, size = 20 }: { name: keyof typeof ICONS; size?: number }) {
  return (
    <svg className="icon" viewBox="0 0 24 24" width={size} height={size} aria-hidden="true">
      <path d={ICONS[name]} />
    </svg>
  );
}

const NO_PICTURE = "/dishes/plate.webp";

/** The picture for a dish. Every size of a dish shares one, and an unknown dish gets an empty plate. */
export function DishPicture({ name }: { name: string }) {
  const file = name
    .replace(/ \((Regular|Large|Combo|Special)\)$/, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim()
    .replaceAll(" ", "-");
  return (
    <img
      className="picture"
      src={`/dishes/${file}.webp`}
      alt=""
      width={400}
      height={400}
      loading="lazy"
      onError={(e) => {
        if (!e.currentTarget.src.endsWith(NO_PICTURE)) e.currentTarget.src = NO_PICTURE;
      }}
    />
  );
}

export function Spice({ level }: { level: number }) {
  if (!level) return null;
  return (
    <span className="spice" role="img" aria-label={`Spice level ${level} of 5`} title={`Spice level ${level} of 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <i key={n} className={n <= level ? "on" : ""} />
      ))}
    </span>
  );
}

export function Stepper({ name, quantity, disabled, onChange }: { name: string; quantity: number; disabled: boolean; onChange: (quantity: number) => void }) {
  return (
    <span className="stepper">
      <button disabled={disabled} aria-label={`One less ${name}`} onClick={() => onChange(quantity - 1)}>
        −
      </button>
      <span aria-label="Quantity">{quantity}</span>
      <button disabled={disabled} aria-label={`One more ${name}`} onClick={() => onChange(quantity + 1)}>
        +
      </button>
    </span>
  );
}

export function DishFacts({ dish }: { dish: Pick<Dish, "rating" | "eta_minutes" | "spice_level" | "allergens"> }) {
  return (
    <p className="facts">
      <span>★ {dish.rating}</span>
      {dish.eta_minutes !== null && <span>{dish.eta_minutes} min</span>}
      <Spice level={dish.spice_level} />
      {dish.allergens.length > 0 && <span className="contains">Contains {dish.allergens.map(words).join(", ")}</span>}
    </p>
  );
}

export function Issues({ items, tone }: { items: Issue[]; tone: "bad" | "warn" }) {
  return items.map((issue) => (
    <p key={issue.code + issue.message} className={`notice ${tone}`}>
      {issue.message}
    </p>
  ));
}

function bold(line: string): ReactNode {
  return line.split(/\*\*(.+?)\*\*/g).map((part, i) => (i % 2 ? <strong key={i}>{part}</strong> : <Fragment key={i}>{part}</Fragment>));
}

/** Shows paragraphs, bullets and bold only. Everything else stays plain text. */
export function RichText({ text }: { text: string }) {
  return text
    .split(/\n{2,}/)
    .filter((block) => block.trim())
    .map((block, i) => {
      const lines = block.split("\n").filter((line) => line.trim());
      const bullet = /^\s*(?:[-*•]|\d+\.)\s+/;
      const groups: { list: boolean; lines: string[] }[] = [];
      for (const line of lines) {
        const list = bullet.test(line);
        const last = groups.at(-1);
        if (last?.list === list) last.lines.push(line.replace(bullet, ""));
        else groups.push({ list, lines: [line.replace(bullet, "")] });
      }
      return (
        <Fragment key={i}>
          {groups.map((group, j) =>
            group.list ? (
              <ul key={j}>
                {group.lines.map((line, k) => (
                  <li key={k}>{bold(line)}</li>
                ))}
              </ul>
            ) : (
              <p key={j}>{bold(group.lines.join("\n"))}</p>
            ),
          )}
        </Fragment>
      );
    });
}

const layer = () => (history.state as { layer?: number } | null)?.layer ?? 0;

/** The Back button closes what was opened last, instead of leaving the site. */
export function useBackToClose(open: boolean, close: () => void) {
  const latest = useRef(close);
  const leaving = useRef(0);
  useEffect(() => {
    latest.current = close;
  });
  useEffect(() => {
    if (!open) return;
    if (leaving.current) {
      clearTimeout(leaving.current); // opened again at once, so the history entry is still there
      leaving.current = 0;
    } else history.pushState({ layer: layer() + 1 }, "");
    const mine = layer();
    const onBack = () => layer() < mine && latest.current();
    addEventListener("popstate", onBack);
    return () => {
      removeEventListener("popstate", onBack);
      // Closed with a button: remove the history entry as well.
      leaving.current = window.setTimeout(() => {
        leaving.current = 0;
        if (layer() >= mine) history.back();
      });
    };
  }, [open]);
}

export function Dialog({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useLayoutEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close(); // gives the focus back to the button that opened it
  }, []);
  useBackToClose(true, () => ref.current?.close());
  return (
    <dialog ref={ref} onClose={() => !ref.current?.open && onClose()} aria-label={title}>
      <header>
        <h2>{title}</h2>
        <button className="quiet" onClick={() => ref.current?.close()}>
          Close
        </button>
      </header>
      {children}
    </dialog>
  );
}
