// Finds the dishes that Genie names in a reply, so that each one can have a button.
import type { SeenDish } from "./api";

const SIZE = / \((?:regular|large|combo|special)\)$/;
const MOST = 6;

/** Every place where `word` stands on its own in `text`. */
function places(text: string, word: string): number[] {
  const found: number[] = [];
  for (let at = text.indexOf(word); at >= 0; at = text.indexOf(word, at + word.length)) {
    const around = (text[at - 1] ?? " ") + (text[at + word.length] ?? " ");
    if (!/[a-z0-9]/.test(around)) found.push(at);
  }
  return found;
}

/**
 * `seen` lists the dishes from the tool results, the newest last. Many dishes share a name, so the
 * price and the restaurant that stand near the name decide which one Genie means.
 */
export function mentioned(reply: string, seen: SeenDish[]): SeenDish[] {
  let text = reply.toLowerCase().replaceAll("*", " ");
  const original = text;
  const newestFirst = [...new Map(seen.map((d) => [d.id, d])).values()].reverse();
  const restaurants = [...new Set(newestFirst.map((d) => d.restaurant))].flatMap((name) =>
    places(original, name.toLowerCase()).map((at) => ({ name, at })),
  );

  const full = (d: SeenDish) => d.name.toLowerCase();
  const short = (d: SeenDish) => full(d).replace(SIZE, ""); // Genie may leave out "(Regular)"
  const picked: { at: number; dish: SeenDish }[] = [];
  // Long names first, so that "Masala Dosa" is not found inside "Mysore Masala Dosa".
  const names = [...new Set(newestFirst.flatMap((d) => [full(d), short(d)]))].sort((a, b) => b.length - a.length);
  for (const name of names) {
    for (const at of places(text, name)) {
      text = text.slice(0, at) + "#".repeat(name.length) + text.slice(at + name.length);
      // What belongs to this dish: the rest of its line, up to the next price at most.
      const line = original.slice(at + name.length).split("\n")[0]!;
      const price = line.match(/₹\s?([\d,]+)/)?.[1]?.replaceAll(",", "");
      const after = restaurants.filter((r) => r.at > at && r.at < at + name.length + line.length).sort((a, b) => a.at - b.at)[0];
      const before = restaurants.filter((r) => r.at < at).sort((a, b) => b.at - a.at)[0];
      const score = (d: SeenDish) =>
        (d.restaurant === after?.name ? 4 : 0) + (String(d.price) === price ? 3 : 0) + (d.restaurant === before?.name ? 2 : 0) + (full(d) === name ? 1 : 0);
      const best = newestFirst
        .filter((d) => (full(d) === name || short(d) === name) && !picked.some((p) => p.dish.id === d.id))
        .sort((a, b) => score(b) - score(a))[0];
      if (best) picked.push({ at, dish: best });
    }
  }
  return picked
    .sort((a, b) => a.at - b.at)
    .map((p) => p.dish)
    .slice(0, MOST);
}
