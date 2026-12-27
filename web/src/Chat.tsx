// Genie: a big prompt at first, and a chat box from the first message on.
import { type FormEvent, type KeyboardEvent, useEffect, useLayoutEffect, useRef, useState } from "react";
import { api, ApiError, type Cart, type PlaceResult, type Preview, type SeenDish, type Step } from "./api";
import { DishFacts, DishPicture, Icon, RichText, rupees, Stepper, VegMark } from "./bits";
import { mentioned } from "./mentions";
import type { Pending } from "./Panel";
import { canListen, hush, speak, useVoice } from "./voice";

interface GenieEntry {
  kind: "genie";
  text: string;
  steps: (Step | { id: string; name: string; running: true })[];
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
  const [ready, setReady] = useState(false); // earlier messages have been looked up
  const [away, setAway] = useState(false); // the prompt has scrolled out of view
  const prompt = useRef<HTMLFormElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const shownNotes = useRef(0);

  useEffect(() => {
    api.history().then(
      ({ conversation_id, messages }) => {
        setConversation((now) => now ?? conversation_id); // a message may already be on its way
        setEntries((now) => [
          ...messages.map((m): Entry => (m.role === "user" ? { kind: "user", text: m.text } : { kind: "genie", text: m.text, steps: m.trace, ask: null })),
          ...now,
        ]);
      },
      () => {}, // an empty chat is a fine starting point
    ).finally(() => setReady(true));
  }, []);

  useEffect(() => {
    const fresh = notes.slice(shownNotes.current);
    shownNotes.current = notes.length;
    if (fresh.length) setEntries((now) => [...now, ...fresh.map((text): Entry => ({ kind: "note", text }))]);
  }, [notes]);

  // Order updates alone are not a conversation. The cart panel shows them as well.
  const talking = entries.some((e) => e.kind !== "note");
  useEffect(() => {
    if (!prompt.current) return;
    const observer = new IntersectionObserver(([entry]) => setAway(!entry!.isIntersecting));
    observer.observe(prompt.current);
    return () => observer.disconnect();
  }, [ready, talking]); // the prompt moves into the chat box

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
    toTop();
    setDraft("");
    setEntries((now) => [...now, { kind: "user", text: message }, { kind: "genie", text: "", steps: [], ask: null }]);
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
    ready,
    talking,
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
    },
  };
}
type Genie = ReturnType<typeof useGenie>;

/** The text field with its buttons. Enter sends, and Shift with Enter starts a new line. */
function Prompt({ genie, big = false }: { genie: Genie; big?: boolean }) {
  const { voice, busy, draft } = genie;
  const send = (event: FormEvent) => {
    event.preventDefault();
    if (draft.trim()) void genie.send(draft);
    else genie.input.current?.focus();
  };
  const onKeyDown = (event: KeyboardEvent) => {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) send(event);
  };
  return (
    <>
      {genie.voiceProblem && <p className="notice bad" role="alert">{genie.voiceProblem}</p>}
      <form ref={genie.prompt} className={big ? "prompt big" : "prompt"} onSubmit={send}>
        <textarea
          ref={genie.input}
          rows={big ? 2 : 1}
          value={draft}
          maxLength={1000}
          placeholder={voice.listening ? "Listening…" : big ? "Tell Genie in your own words. Hinglish is fine too." : "Reply to Genie"}
          aria-label="Message to Genie"
          readOnly={voice.listening}
          onChange={(e) => genie.setDraft(e.target.value)}
          onKeyDown={onKeyDown}
        />
        {canListen && (
          <button type="button" className="round mic" disabled={busy} aria-pressed={voice.listening} aria-label={voice.listening ? "Stop listening" : "Speak to Genie"} onClick={genie.talk}>
            <Icon name="mic" />
          </button>
        )}
        {big ? (
          <button className="primary">Ask Genie</button>
        ) : (
          <button className="round send" aria-label="Send" disabled={busy || !draft.trim()}>
            <Icon name="send" size={22} />
          </button>
        )}
      </form>
    </>
  );
}

function VoiceLanguage({ genie: { voice } }: { genie: Genie }) {
  if (!canListen) return null;
  return (
    <button className="quiet" disabled={voice.listening} title="The language you speak" onClick={voice.switchLanguage}>
      Voice: {voice.language === "en-IN" ? "English" : "हिन्दी"}
    </button>
  );
}

/** What a new user sees. */
export function GenieHero({ genie }: { genie: Genie }) {
  return (
    <section className="hero" aria-label="Ask Genie">
      <img className="plate left" src="/hero-idli.svg" alt="" />
      <img className="plate right" src="/hero-dosa.svg" alt="" />
      <h1>What do you feel like eating?</h1>
      <Prompt genie={genie} big />
      <div className="suggestions">
        {suggestions().map((s) => (
          <button key={s} onClick={() => void genie.send(s)}>
            {s}
          </button>
        ))}
      </div>
      <VoiceLanguage genie={genie} />
    </section>
  );
}

interface ChatProps {
  genie: Genie;
  cart: Cart | null;
  pending: Pending | null;
  busy: boolean;
  onAdd: (dish: { id: string; name: string }) => Promise<void>;
  onQuantity: (dishId: string, quantity: number) => void;
}

/** The dishes that Genie recommends in a reply, each with a button. */
function Picks({ dishes, cart, busy, onAdd, onQuantity }: { dishes: SeenDish[] } & Omit<ChatProps, "genie" | "pending">) {
  return (
    <ul className="picks">
      {dishes.map((d) => {
        const inCart = cart?.items.find((i) => i.dish_id === d.id)?.quantity ?? 0;
        return (
          <li key={d.id}>
            <DishPicture name={d.name} />
            <div>
              <h3>
                <VegMark type={d.veg_type} /> {d.name}
              </h3>
              <p className="muted">
                <span>{d.restaurant}</span> <strong className="price">{rupees(d.price)}</strong>
              </p>
              <DishFacts dish={d} />
            </div>
            {inCart ? (
              <Stepper name={d.name} quantity={inCart} disabled={busy} onChange={(quantity) => onQuantity(d.id, quantity)} />
            ) : (
              <button className="add" disabled={busy} aria-label={`Add ${d.name} from ${d.restaurant}, ${rupees(d.price)}`} onClick={() => void onAdd(d)}>
                Add
              </button>
            )}
          </li>
        );
      })}
    </ul>
  );
}

/** Which dishes get a button under this reply. */
function picksFor(entries: Entry[], index: number): SeenDish[] {
  const entry = entries[index] as GenieEntry;
  const steps = entry.steps.filter((s): s is Step => !("running" in s));
  if (steps.some((s) => s.ok && ["place_order", "track_order", "cancel_order"].includes(s.name))) return [];
  // Genie can name a dish that it found a few messages ago.
  const seen = entries.slice(0, index + 1).flatMap((e) => (e.kind === "genie" ? e.steps.flatMap((s) => ("dishes" in s && s.dishes) || []) : []));
  const named = mentioned(entry.text, seen);
  if (named.length || entry.ask) return named;
  // No name in the text, for example in a Hindi reply: show the best dish of each restaurant found.
  const found = steps.findLast((s) => s.name === "search_restaurants")?.dishes ?? [];
  return found.filter((d, i) => found.findIndex((other) => other.restaurant === d.restaurant) === i).slice(0, 3);
}

/** The whole conversation, with the prompt at the bottom. */
export function GenieChat({ genie, cart, pending, ...actions }: ChatProps) {
  const { entries, busy, send, input } = genie;
  const log = useRef<HTMLDivElement>(null);
  const atEnd = useRef(true); // stay where the user is if they have scrolled up to read
  const last = entries.findLast((e) => e.kind !== "note"); // order updates do not end the talk about the next order
  const sent = entries.filter((e) => e.kind === "user").length;

  useLayoutEffect(() => {
    atEnd.current = true;
  }, [sent]);
  const toEnd = () => {
    if (atEnd.current) log.current!.scrollTop = log.current!.scrollHeight;
  };
  useLayoutEffect(toEnd, [entries, sent, busy, pending]);
  useEffect(() => {
    const observer = new ResizeObserver(toEnd); // for example when a phone is turned
    observer.observe(log.current!);
    return () => observer.disconnect();
  }, []);
  // The prompt has just moved here from the top. On a phone this would open the keyboard again.
  useEffect(() => {
    if (busy && matchMedia("(hover: hover)").matches) input.current?.focus({ preventScroll: true });
  }, []);

  return (
    <section className="chat" aria-label="Chat with Genie">
      <header>
        <img className="plate" src="/hero-idli.svg" alt="" />
        <h1>Genie</h1>
        <VoiceLanguage genie={genie} />
        <button className="quiet" disabled={busy} onClick={genie.reset}>
          New chat
        </button>
      </header>
      <div
        ref={log}
        className="log"
        role="log"
        aria-live="polite"
        aria-busy={busy}
        tabIndex={0}
        onScroll={(e) => {
          const { scrollHeight, scrollTop, clientHeight } = e.currentTarget;
          atEnd.current = scrollHeight - scrollTop - clientHeight < 60;
        }}
      >
        {entries.map((entry, i) => {
          if (entry.kind !== "genie") return <p key={i} className={`bubble ${entry.kind}`}>{entry.text}</p>;
          const writing = entry === last && busy;
          const picks = writing ? [] : picksFor(entries, i);
          return (
            <div key={i} className="reply">
              {entry.steps.length > 0 && <Steps entry={entry} />}
              {entry.text && (
                <div className="bubble genie">
                  <RichText text={entry.text} />
                </div>
              )}
              {writing && !entry.text && !entry.steps.some((s) => "running" in s) && <p className="thinking">Thinking…</p>}
              {picks.length > 0 && <Picks dishes={picks} cart={cart} {...actions} />}
              {/* Only while this confirmation is the current one: any change to the cart ends it. */}
              {entry === last && !busy && cart && entry.ask && entry.ask === pending?.confirmationId && (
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
        })}
      </div>
      <Prompt genie={genie} />
    </section>
  );
}
