// Genie: the prompt at the top of the page, and the conversation under it.
import { type FormEvent, type ReactNode, useEffect, useRef, useState } from "react";
import { api, ApiError, type Cart, type Dish, type PlaceResult, type Preview, type SearchResult, type Step } from "./api";
import { DishFacts, DishPicture, Icon, RichText, rupees, VegMark } from "./bits";
import type { Pending } from "./Panel";
import { canListen, hush, speak, useVoice } from "./voice";

interface GenieEntry {
  kind: "genie";
  text: string;
  steps: (Step | { id: string; name: string; running: true })[];
  dishes: { dish: Dish; restaurant: string }[];
  /** The confirmation id that Genie asked about in this reply. */
  ask: string | null;
}
type Entry = { kind: "user" | "note" | "error"; text: string } | GenieEntry;

const RUNNING: Record<string, string> = {
  search_restaurants: "Searching",
  get_menu: "Opening the menu",
  add_to_cart: "Adding to the cart",
  update_cart_item: "Changing the cart",
  preview_order: "Checking the order",
  place_order: "Placing the order",
};

function suggestions(): string[] {
  const hour = new Date().getHours();
  const meal =
    hour < 5 ? "Something quick for a late night"
    : hour < 11 ? "Idli or dosa for breakfast"
    : hour < 16 ? "A filling lunch under ₹300"
    : hour < 19 ? "Chaat for an evening snack"
    : "A good dinner under ₹350";
  return [meal, "Something spicy in 30 minutes", "Surprise me under ₹200"];
}

function Steps({ entry }: { entry: GenieEntry }) {
  return (
    <ul className="steps">
      {entry.steps.map((step) =>
        "running" in step ? (
          <li key={step.id} className="running">
            {RUNNING[step.name] ?? "Working"}…
          </li>
        ) : (
          <li key={step.id} className={step.ok ? "ok" : "refused"}>
            <details>
              <summary>{step.summary}</summary>
              <pre>
                {step.name}({JSON.stringify(step.args)}){step.error && `\n${step.error}`}
              </pre>
            </details>
          </li>
        ),
      )}
    </ul>
  );
}

interface GenieProps {
  notes: string[];
  onResult: (tool: string, result: unknown) => void;
  onTurnEnd: () => void;
  onCutOff: () => void;
}

const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Holds the conversation, so that the prompt and the replies can sit in different parts of the page. */
export function useGenie({ notes, onResult, onTurnEnd, onCutOff }: GenieProps) {
  const [entries, setEntries] = useState<Entry[]>([]);
  const [conversation, setConversation] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [voiceProblem, setVoiceProblem] = useState(""); // not in the log, where it would end a waiting question
  const [active, setActive] = useState(false); // the user has written in this visit
  const [away, setAway] = useState(false); // the prompt has scrolled out of view
  const prompt = useRef<HTMLFormElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const shownNotes = useRef(0);

  useEffect(() => {
    api.history().then(
      ({ conversation_id, messages }) => {
        setConversation((now) => now ?? conversation_id); // a message may already be on its way
        setEntries((now) => [
          ...messages.map((m): Entry => (m.role === "user" ? { kind: "user", text: m.text } : { kind: "genie", text: m.text, steps: m.trace, dishes: [], ask: null })),
          ...now,
        ]);
      },
      () => {}, // an empty chat is a fine starting point
    );
  }, []);

  useEffect(() => {
    const fresh = notes.slice(shownNotes.current);
    shownNotes.current = notes.length;
    if (fresh.length) setEntries((now) => [...now, ...fresh.map((text): Entry => ({ kind: "note", text }))]);
  }, [notes]);

  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => setAway(!entry!.isIntersecting));
    observer.observe(prompt.current!);
    return () => observer.disconnect();
  }, []);

  const toTop = () => scrollTo({ top: 0, behavior: calm() ? "instant" : "smooth" });

  /** Change the reply that is being written. */
  const update = (change: (entry: GenieEntry) => GenieEntry) =>
    setEntries((now) => {
      const index = now.findLastIndex((e) => e.kind === "genie");
      return now.map((e, i) => (i === index && e.kind === "genie" ? change(e) : e));
    });

  async function send(message: string, spoken = false) {
    if (busy || !message.trim()) return;
    voice.cancel();
    hush();
    setVoiceProblem("");
    let answer = "";
    setBusy(true);
    setActive(true);
    toTop(); // the reply appears under the prompt
    setDraft("");
    setEntries((now) => [...now, { kind: "user", text: message }, { kind: "genie", text: "", steps: [], dishes: [], ask: null }]);
    const fail = (text: string) => setEntries((now) => [...now, { kind: "error", text }]);
    const giveBack = () => setDraft((now) => now || message); // so nothing has to be typed again
    try {
      await api.chat(message, conversation, (event) => {
        if (event.type === "start") setConversation(event.conversation_id);
        else if (event.type === "text") {
          answer += event.text;
          update((e) => ({ ...e, text: e.text + event.text }));
        }
        else if (event.type === "tool_start") update((e) => ({ ...e, steps: [...e.steps, { id: event.id, name: event.name, running: true }] }));
        else if (event.type === "tool_end") {
          const { type: _, result, ...step } = event;
          if (step.ok) onResult(step.name, result);
          update((e) => {
            const next = { ...e, steps: e.steps.map((s) => (s.id === step.id ? step : s)) };
            if (!step.ok) return next;
            if (step.name === "search_restaurants") next.dishes = (result as SearchResult).results.flatMap((r) => r.dishes.slice(0, 1).map((dish) => ({ dish, restaurant: r.restaurant.name }))).slice(0, 3);
            if (step.name === "preview_order") next.ask = (result as Preview).confirmation_id;
            if (step.name === "place_order") next.ask = (result as PlaceResult).confirmation_id;
            return next;
          });
        } else if (event.type === "error") {
          fail(event.message);
          giveBack();
          if (event.code === "CHAT_ENDED" || event.code === "CHAT_NOT_FOUND") setConversation(null);
        }
      });
    } catch (e) {
      if (e instanceof ApiError && e.status > 0) {
        fail(e.message);
        giveBack();
      } else {
        // The server may still finish this turn, and even place the order.
        fail("The connection was lost. Check your cart and orders before you try again.");
        onCutOff();
      }
    } finally {
      // Drop a reply that never started, so no empty bubble is left behind.
      setEntries((now) => now.filter((e) => e.kind !== "genie" || e.text || e.steps.length));
      setBusy(false);
      onTurnEnd();
      if (spoken) speak(answer); // answer in the way the user asked
    }
  }

  const voice = useVoice(
    setDraft,
    (said) => void send(said, true),
    setVoiceProblem,
  );

  return {
    entries,
    draft,
    setDraft,
    busy,
    active,
    away,
    voice,
    voiceProblem,
    prompt,
    input,
    send,
    focus: () => {
      toTop();
      input.current?.focus({ preventScroll: true });
    },
    talk: () => {
      setVoiceProblem("");
      voice.toggle();
    },
    reset: () => {
      hush();
      setEntries([]);
      setConversation(null);
      setActive(false);
    },
  };
}
type Genie = ReturnType<typeof useGenie>;

export function GenieHero({ genie }: { genie: Genie }) {
  const { voice, busy, draft } = genie;
  function submit(event: FormEvent) {
    event.preventDefault();
    void genie.send(draft);
  }
  return (
    <section className={genie.active ? "hero compact" : "hero"} aria-label="Ask Genie">
      <img className="plate left" src="/hero-idli.svg" alt="" />
      <img className="plate right" src="/hero-dosa.svg" alt="" />
      <h1>What do you feel like eating?</h1>
      <form ref={genie.prompt} className="prompt" onSubmit={submit}>
        <input
          ref={genie.input}
          value={draft}
          maxLength={1000}
          placeholder={voice.listening ? "Listening…" : "A dish, a mood or a budget"}
          aria-label="Message to Genie"
          readOnly={voice.listening}
          onChange={(e) => genie.setDraft(e.target.value)}
        />
        {canListen && (
          <button type="button" className="round mic" disabled={busy} aria-pressed={voice.listening} aria-label={voice.listening ? "Stop listening" : "Speak to Genie"} onClick={genie.talk}>
            <Icon name="mic" />
          </button>
        )}
        <button className="round send" aria-label="Send" disabled={busy || !draft.trim()}>
          <Icon name="send" size={22} />
        </button>
      </form>
      {genie.voiceProblem && <p className="notice bad" role="alert">{genie.voiceProblem}</p>}
      {!genie.active && (
        <div className="suggestions">
          {suggestions().map((s) => (
            <button key={s} onClick={() => void genie.send(s)}>
              {s}
            </button>
          ))}
        </div>
      )}
      <div className="extras">
        <span>Hinglish is fine too.</span>
        {canListen && (
          <button disabled={voice.listening} title="The language you speak" onClick={voice.switchLanguage}>
            Voice: {voice.language === "en-IN" ? "English" : "हिन्दी"}
          </button>
        )}
        {genie.entries.length > 0 && (
          <button disabled={busy} onClick={genie.reset}>
            New chat
          </button>
        )}
      </div>
    </section>
  );
}

interface TalkProps {
  genie: Genie;
  cart: Cart | null;
  pending: Pending | null;
  onAdd: (dish: Dish) => Promise<void>;
}

/** Shows the latest question and its reply. Earlier messages stay folded away. */
export function GenieTalk({ genie, cart, pending, onAdd }: TalkProps) {
  const { entries, busy, send } = genie;
  if (!entries.length) return null;
  // Order updates can arrive at any time. They do not end the talk about the next order.
  const last = entries.findLast((e) => e.kind !== "note");
  const start = Math.max(0, entries.findLastIndex((e) => e.kind === "user"));

  const show = (entry: Entry, i: number): ReactNode => {
    if (entry.kind !== "genie") return <p key={i} className={`bubble ${entry.kind}`}>{entry.text}</p>;
    const live = entry === last && !busy;
    return (
      <div key={i} className="reply">
        {entry.steps.length > 0 && <Steps entry={entry} />}
        {entry.text && <RichText text={entry.text} />}
        {entry === last && busy && !entry.text && !entry.steps.some((s) => "running" in s) && <p className="thinking">Thinking…</p>}
        {live && entry.dishes.length > 0 && !entry.ask && (
          <ul className="picks">
            {entry.dishes.map(({ dish: d, restaurant }) => (
              <li key={d.id}>
                <DishPicture name={d.name} />
                <h3>
                  <VegMark type={d.veg_type} /> {d.name}
                </h3>
                <p className="muted">{restaurant}</p>
                <DishFacts dish={d} />
                <div className="buy">
                  <strong className="price">{rupees(d.price)}</strong>
                  <button className="add" aria-label={`Add ${d.name}`} onClick={() => void onAdd(d)}>
                    Add
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
        {/* Only while this confirmation is the current one: any change to the cart ends it. */}
        {live && cart && entry.ask && entry.ask === pending?.confirmationId && (
          <div className="ask">
            <p>
              {pending.second
                ? `${rupees(cart.total)} is a large order, so please confirm once more.`
                : `${rupees(cart.total)}${cart.eta_minutes ? `, about ${cart.eta_minutes} min` : ""}`}
            </p>
            <button className="primary" onClick={() => void send(pending.second ? "Yes, confirm the large order" : "Yes, place the order")}>
              {pending.second ? "Yes, I am sure" : "Yes, place order"}
            </button>
          </div>
        )}
      </div>
    );
  };

  return (
    <section className="talk" aria-label="Chat with Genie">
      {start > 0 && (
        <details className="earlier">
          <summary>Earlier messages</summary>
          <div>{entries.slice(0, start).map(show)}</div>
        </details>
      )}
      <div className="log" role="log" aria-live="polite" aria-busy={busy}>
        {entries.slice(start).map((entry, i) => show(entry, start + i))}
      </div>
    </section>
  );
}
