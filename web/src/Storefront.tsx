// Restaurant list, filters and menus.
import { useDeferredValue, useEffect, useRef, useState } from "react";
import { api, type Dish, type Me, type Menu, type MenuDish, type SearchResult } from "./api";
import { DishFacts, DishPicture, Icon, rupees, useBackToClose, VegMark, words } from "./bits";

// Each cuisine with a dish that stands for it. All of these are vegetarian, because everyone sees them.
const CUISINES = [
  ["South Indian", "Idli Sambar"],
  ["North Indian", "Dal Makhani"],
  ["Biryani", "Veg Dum Biryani"],
  ["Chinese", "Veg Hakka Noodles"],
  ["Street Food", "Pav Bhaji"],
  ["Seafood", "Veg Thali (Coastal)"],
  ["Healthy", "Paneer Tikka Salad"],
  ["Desserts", "Gulab Jamun"],
] as const;
const QUICK = [
  { key: "fast", label: "Under 30 min", params: { max_eta_minutes: 30 } },
  { key: "cheap", label: "Under ₹200", params: { max_price: 200 } },
  { key: "top", label: "Rated 4+", params: { min_rating: 4 } },
  { key: "hot", label: "Spicy", params: { min_spice: 3 } },
];

type Add = (dish: Dish) => Promise<void>;

/** Bring a new view to the top of the screen, with the focus on its heading. */
function present(heading: HTMLElement | null) {
  heading?.closest("section")?.scrollIntoView({ block: "start" });
  heading?.focus({ preventScroll: true });
}

function DishRow({ dish, onAdd }: { dish: Dish | MenuDish; onAdd: Add }) {
  const [busy, setBusy] = useState(false);
  const blocked = "can_order" in dish && !dish.can_order ? dish.blocked_reason : null;
  return (
    <li className={blocked ? "dish blocked" : "dish"}>
      <DishPicture name={dish.name} />
      <div>
        <h4>
          <VegMark type={dish.veg_type} /> {dish.name}
        </h4>
        {blocked ? <p className="facts">{blocked}</p> : <DishFacts dish={dish} />}
      </div>
      <strong className="price">{rupees(dish.price)}</strong>
      {!blocked && (
        <button
          className="add"
          disabled={busy}
          aria-label={`Add ${dish.name}, ${rupees(dish.price)}`}
          onClick={() => {
            setBusy(true);
            void onAdd(dish).finally(() => setBusy(false));
          }}
        >
          Add
        </button>
      )}
    </li>
  );
}

function MenuView({ id, me, avoided, onBack, onAdd }: { id: string; me: Me; avoided: string; onBack: () => void; onAdd: Add }) {
  const [menu, setMenu] = useState<Menu | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api.menu(id).then(setMenu, (e: Error) => setError(e.message));
  }, [id, me, avoided]);
  const name = menu?.restaurant.name;
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => present(heading.current), [name]); // the button that opened the menu is gone
  const safe = menu?.dishes.filter((d) => d.can_order) ?? [];
  const blocked = menu?.dishes.filter((d) => !d.can_order) ?? [];
  return (
    <section className="store">
      <button className="quiet back" onClick={onBack}>
        ← All restaurants
      </button>
      {error && <p className="notice bad">{error}</p>}
      {menu && (
        <>
          <h2 className="title" ref={heading} tabIndex={-1}>
            {name}
          </h2>
          <p className="muted">
            {menu.restaurant.cuisine} · ★ {menu.restaurant.rating} · Hours {menu.restaurant.open_hours}
          </p>
          <ul className="dishes menu">
            {safe.map((d) => (
              <DishRow key={d.id} dish={d} onAdd={onAdd} />
            ))}
          </ul>
          {blocked.length > 0 && (
            <details className="blocked-list">
              <summary>{blocked.length} dishes are blocked for you</summary>
              <ul className="dishes menu">
                {blocked.map((d) => (
                  <DishRow key={d.id} dish={d} onAdd={onAdd} />
                ))}
              </ul>
            </details>
          )}
        </>
      )}
    </section>
  );
}

/** `avoided` lists the allergies in force. It changes when the user tells Genie about one. */
export function Storefront({ me, avoided, onAdd }: { me: Me; avoided: string; onAdd: Add }) {
  const [text, setText] = useState("");
  const [cuisine, setCuisine] = useState("");
  const [quick, setQuick] = useState<string[]>([]);
  const [result, setResult] = useState<SearchResult | null>(null);
  const [nearby, setNearby] = useState<string[]>([]); // cuisines with something for this user, as not every city has all
  const [error, setError] = useState("");
  const [open, setOpen] = useState<string | null>(null);
  const query = useDeferredValue(text.trim());

  // A new city can lack the chosen cuisine, and then its button would be gone.
  useEffect(() => setCuisine(""), [me]);

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(() => {
      const extra = Object.assign({}, ...QUICK.filter((q) => quick.includes(q.key)).map((q) => q.params));
      api.search({ query, cuisine, ...extra }, controller.signal).then(
        (found) => {
          setResult(found);
          if (!query && !cuisine && !quick.length) setNearby(found.results.map((r) => r.restaurant.cuisine));
          setError("");
        },
        (e: Error) => e.name !== "AbortError" && setError(e.message),
      );
    }, 200);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query, cuisine, quick, me, avoided]);

  const heading = useRef<HTMLHeadingElement>(null);
  const back = () => {
    setOpen(null);
    requestAnimationFrame(() => present(heading.current));
  };
  useBackToClose(open !== null, back);
  if (open) return <MenuView id={open} me={me} avoided={avoided} onBack={back} onAdd={onAdd} />;

  const hidden = result?.hidden;
  return (
    <section className="store">
      <h2 className="title" ref={heading} tabIndex={-1}>
        Open near {me.area === "City centre" ? me.city : me.area}
      </h2>
      <div className="cuisines" role="group" aria-label="Cuisine">
        {CUISINES.filter(([name]) => nearby.includes(name)).map(([name, dish]) => (
          <button key={name} aria-pressed={cuisine === name} onClick={() => setCuisine(cuisine === name ? "" : name)}>
            <DishPicture name={dish} />
            {name}
          </button>
        ))}
      </div>
      <div className="filters">
        <div className="search">
          <Icon name="search" />
          <input type="search" placeholder="Search dishes or restaurants" aria-label="Search dishes or restaurants" value={text} onChange={(e) => setText(e.target.value)} />
        </div>
        <div className="quick">
          {QUICK.map((q) => (
            <button
              key={q.key}
              className="chip"
              aria-pressed={quick.includes(q.key)}
              onClick={() => setQuick(quick.includes(q.key) ? quick.filter((k) => k !== q.key) : [...quick, q.key])}
            >
              {q.label}
            </button>
          ))}
        </div>
      </div>
      {error && <p className="notice bad">{error}</p>}
      {hidden && hidden.allergen + hidden.diet > 0 && (
        <p className="shield">
          <Icon name="shield" size={18} />
          {hidden.allergen + hidden.diet} dishes hidden to match your profile
          {hidden.allergens_involved.length > 0 && ` (${hidden.allergens_involved.map(words).join(", ")})`}
        </p>
      )}
      {result && result.results.length === 0 && (
        <div className="empty">
          <h3>Nothing matches yet</h3>
          <p>Remove a filter, or ask Genie for something close.</p>
        </div>
      )}
      <div className="restaurants">
        {result?.results.map(({ restaurant: r, dishes }) => (
          <article key={r.id}>
            <header>
              <div>
                <h3>{r.name}</h3>
                <p className="muted">
                  {r.cuisine} · from {Math.min(...dishes.map((d) => d.eta_minutes ?? 99))} min
                </p>
              </div>
              <span className="rating">★ {r.rating}</span>
            </header>
            <ul className="dishes">
              {dishes.map((d) => (
                <DishRow key={d.id} dish={d} onAdd={onAdd} />
              ))}
            </ul>
            <button className="quiet" onClick={() => setOpen(r.id)}>
              See full menu
            </button>
          </article>
        ))}
      </div>
    </section>
  );
}
