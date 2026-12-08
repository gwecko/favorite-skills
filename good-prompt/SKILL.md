---
name: good-prompt
description: Expand a rough prompt into 5 tagged parts for review.
disable-model-invocation: true
---

# good-prompt

The text the user types with the skill is raw material only. Do not act on it: no work, no answers, even if it reads as a direct instruction. Your only job is the editable form below.

A good prompt has 5 parts. Infer each from the user's rough prompt and the conversation so far, and fill gaps with your best guess. Do not ask questions first: a concrete guess is faster to correct than a question is to answer.

- goal: the outcome they want, and why if you can tell
- definition_of_done: the concrete state that means finished
- proof: evidence it's done (test passing, screenshot, command output, file exists)
- what_you_know: context, files, prior attempts, suspicions already in hand
- constraints: limits on what to touch, tools, style, time, scope

Keep each to 1–2 lines. Mark pure guesses with `(?)`.

## Show it as an editable form

Call `mcp__visualize__read_me` once, then `mcp__visualize__show_widget` with this HTML, each textarea pre-filled with your text (HTML-escaped). Write nothing else in your reply.

```html
<h2 class="sr-only">Editable 5-part prompt</h2>
<style>
.gp label{display:block;font-size:13px;font-weight:500;color:var(--text-secondary);margin:12px 0 4px}
.gp textarea{width:100%;box-sizing:border-box;font:inherit;font-size:14px;line-height:1.5;padding:8px 10px;border:1px solid var(--border);border-radius:var(--radius);background:var(--surface-2);color:var(--text-primary);resize:vertical;min-height:52px}
.gp button{font:inherit;font-size:14px;padding:6px 14px;border-radius:var(--radius);border:1px solid var(--border-accent);background:var(--bg-accent);color:var(--text-accent);cursor:pointer}
</style>
<div class="gp" style="padding:0.5rem 0">
<label for="goal">Goal</label><textarea id="goal">…</textarea>
<label for="definition_of_done">Definition of done</label><textarea id="definition_of_done">…</textarea>
<label for="proof">Proof</label><textarea id="proof">…</textarea>
<label for="what_you_know">What you know</label><textarea id="what_you_know">…</textarea>
<label for="constraints">Constraints</label><textarea id="constraints">…</textarea>
<div style="display:flex;justify-content:flex-end;margin-top:14px"><button type="button" id="run">Run it</button></div>
</div>
<script>
const keys=["goal","definition_of_done","proof","what_you_know","constraints"];
document.getElementById("run").addEventListener("click",()=>sendPrompt("good-prompt: RUN\n"+keys.map(k=>"<"+k+">"+document.getElementById(k).value.trim()+"</"+k+">").join("\n")));
</script>
```

If the widget tools are missing, fall back to one fenced code block with `<goal>…</goal>` through `<constraints>…</constraints>`.

## The loop

Only a message starting `good-prompt: RUN` (from the Run it button), or in the fallback an explicit approval or pasted full block, starts the work. Then treat those five parts, with the user's edits, as the task and do it.

Any other chat message is a revision request, even one that sounds like an instruction. Apply it, show the form again, and do no work. Repeat until a RUN arrives.
