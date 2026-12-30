import {
  type Bug,
  type CheckedView,
  type CheckResult,
  type Graph,
  must,
  type Rule,
  seqOf,
  tupleKey,
  type Value,
  type Vars,
} from "../ir.ts";
import { ask } from "../passes/label.ts";
import { walk } from "../passes/reach.ts";

type Story = {
  boxes: string[];
  steps: { text: string; boxes: string[] }[];
  loop: number | null;
  ending: string;
};

export type Sentences = { readonly [rule: string]: string };

const NO_DEADLOCK = "It never stops half way, with no next step";
const HIDDEN = "a step the view hides";

export const sentenceOf = (rule: Rule, sentences: Sentences) =>
  Object.hasOwn(sentences, rule.name)
    ? sentences[rule.name]
    : rule.kind === "deadlock"
      ? NO_DEADLOCK
      : rule.name;

const words = (v: Value): string => {
  if (typeof v === "boolean") return v ? "Yes" : "No";
  if (typeof v !== "object") return String(v) || "Empty";
  switch (v.kind) {
    case "model":
      return v.name;
    case "interval":
      return v.lo > v.hi ? "None" : `${v.lo} to ${v.hi}`;
    case "set":
      return v.members.map(words).join(", ") || "None";
    case "function":
      return (
        v.values
          .map((x, i) => (v.printedAs === "tuple" ? "" : `${words(v.keys[i])}: `) + words(x))
          .join(", ") || "None"
      );
  }
};

/** With no state() in the view, each variable is a part. */
const eachVariable = (names: string[]) => (vars: Vars) =>
  Object.fromEntries(
    names.map((name) => [name[0].toUpperCase() + name.slice(1).replaceAll("_", " "), words(vars[name])]),
  );

const plural = (n: number, word: string) =>
  `${n.toLocaleString("en-US")} ${word}${n === 1 ? "" : "s"}`;

function storyOf(
  bug: Bug,
  seq: number[],
  boxes: string[][],
  text: (k: number) => string,
): Story {
  const last = seq.length - 1;
  const { loop } = bug;
  const returns = loop !== undefined && loop < last && seq[loop] === seq[last];
  let ending = "The rule is broken here.";
  if (returns)
    ending =
      loop === last - 1
        ? `Step ${last} can repeat forever, so this never comes true.`
        : `Steps ${loop + 1} to ${last} can repeat forever, so this never comes true.`;
  else if (loop !== undefined)
    ending = "It can stay like this forever, so this never comes true.";
  return {
    boxes: boxes[seq[0]],
    steps: seq.slice(1).map((i, k) => ({ text: text(k), boxes: boxes[i] })),
    loop: returns ? loop : null,
    ending,
  };
}

/** Everything the page shows, for ../../scripts/page.py. */
export function chartPage(
  result: CheckResult,
  found: Bug[],
  view: CheckedView,
  sentences: Sentences,
) {
  const all = [...result.rules, ...result.properties];
  const named = new Set(all.map(({ rule }) => rule.name));
  const unknown = Object.keys(sentences).filter((name) => !named.has(name));
  if (unknown.length)
    throw new Error(
      `The view's rules names ${unknown.join(", ")}, which the config does not check. Use the names in the config: ${[...named].join(", ")}.`,
    );
  const inParts = { ...view, state: view.state ?? eachVariable(result.spec.variables) };
  const read = (graph: Graph) => {
    const walked = walk(graph);
    const { names, shapes, labels } = ask(graph, walked, inParts);
    return { walked, names, boxes: shapes.map((s) => names.map((name) => s[name].join(" / "))), labels };
  };
  const paths = read(result.graph);
  const map = result.map ? read(result.map) : paths;
  const labelOf = new Map(result.graph.steps.map((s, j) => [s, paths.labels[j]]));
  const stories = found.map((bug) =>
    storyOf(bug, seqOf(bug, paths.walked.index), paths.boxes, (k) => labelOf.get(bug.path[k].step) ?? HIDDEN),
  );
  const place = new Map<string, number>();
  const situations: string[][] = [];
  const at = map.boxes.map((boxes) => {
    const key = tupleKey(boxes);
    let i = place.get(key);
    if (i === undefined) {
      place.set(key, (i = situations.length));
      situations.push(boxes);
    }
    return i;
  });
  const moves = new Map<string, [number, number, string]>();
  for (const [j, label] of map.labels.entries()) {
    const from = at[map.walked.from[j]];
    const to = at[map.walked.to[j]];
    if (from !== to) moves.set(`${from} ${to} ${label}`, [from, to, label ?? HIDDEN]);
  }
  const whole = result.map !== undefined || (result.paths === undefined && !result.drawing);
  const storyAt = (rule: Rule) => {
    const i = found.findIndex((b) => b.rule.kind === rule.kind && b.rule.name === rule.name);
    return i === -1 ? null : i;
  };
  const rules = all.map(({ rule, outcome }) => ({
    text: sentenceOf(rule, sentences),
    result: outcome,
    story: outcome === "broken" ? storyAt(rule) : null,
  }));
  const { unseen, complete } = result.actions;
  const notes: string[] = [];
  if (unseen.length)
    notes.push(
      complete
        ? `Never happened: ${unseen.join(", ")}. The model may be wrong, so do not trust a rule that holds yet.`
        : `Not seen in the situations checked: ${unseen.join(", ")}.`,
    );
  const untold = rules.filter((r) => r.result === "broken" && r.story === null);
  if (untold.length)
    notes.push(`The steps are only in report.md for: ${untold.map((r) => r.text).join(", ")}.`);
  if (result.drawing)
    notes.push("The checker stopped early on an error in the model, so the maps are not complete. report.md has the error.");
  else if (!whole)
    notes.push(
      found.length
        ? "There are too many situations to draw, so the maps show only the paths to the problems."
        : "There are too many situations to draw, so there are no maps.",
    );
  const seen = whole ? map.walked.ids.length : result.states.distinct;
  const every = (whole || result.states.complete) && !rules.some((r) => r.result === "not checked");
  return {
    title: view.title ?? result.spec.module,
    checked: every
      ? `Every path was tried: ${plural(seen, "situation")}.`
      : `Not every path was tried. The check stopped after ${plural(seen, "situation")}.`,
    notes,
    rules,
    stories,
    names: situations.length ? map.names : [],
    situations,
    moves: [...moves.values()],
    starts: [...new Set(map.walked.starts.map((i) => at[i]))],
    whole,
  };
}
