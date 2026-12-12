import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { setTimeout as delay } from "node:timers/promises";
import ts from "typescript";

async function moduleUrl(path, imports = {}) {
  let source = await readFile(new URL(`../${path}`, import.meta.url), "utf8");
  for (const [name, value] of Object.entries(imports)) source = source.replaceAll(`"${name}"`, `"${value}"`);
  const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 } });
  return `data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`;
}
const pollUrl = await moduleUrl("src/entities/story/api/poll-story.ts");
const { createSseStorySubscription } = await import(await moduleUrl("src/entities/story/api/sse-story.ts", { "./poll-story": pollUrl }));
const { mapStory } = await import(await moduleUrl("src/entities/story/model/adapter.ts"));
const dto = (status) => ({ storyId: "id", status, title: null, repo: { owner: "a", name: "b" }, chapters: [] });
const state = (status) => mapStory(dto(status));

for (const terminal of ["DONE", "FAILED"]) {
  test(`SSE receives progress and closes on ${terminal}`, async () => {
    let callbacks;
    let closed = 0;
    const received = [];
    const stop = createSseStorySubscription({ getStory: async () => state("PENDING"), mapStory,
      openStream: (_, handlers) => { callbacks = handlers; return () => { closed++; }; },
    })("id", { onStory: (story) => received.push(story.stage), onError: assert.fail });
    await delay(0);
    callbacks.message(JSON.stringify(dto("WRITING")));
    callbacks.message(JSON.stringify(dto(terminal)));
    callbacks.message(JSON.stringify(dto("DRAWING")));
    assert.deepEqual(received, ["PENDING", "WRITING", terminal]);
    assert.equal(closed, 1);
    stop();
  });
}

test("already completed GET result never opens a stream", async () => {
  let opened = false;
  const ready = await new Promise((resolve, reject) => createSseStorySubscription({ getStory: async () => state("DONE"), mapStory,
    openStream: () => { opened = true; return () => {}; },
  })("id", { onStory: resolve, onError: reject }));
  assert.equal(ready.status, "ready");
  assert.equal(opened, false);
});

test("SSE disconnect checks GET and reconnects; session expiry ends the subscription", async () => {
  let callbacks;
  let calls = 0;
  let opens = 0;
  const failures = [];
  const received = [];
  const stop = createSseStorySubscription({ reconnectMs: 1, mapStory,
    getStory: async () => { if (++calls === 3) throw new Error("HTTP 401"); return state("COLLECTING"); },
    openStream: (_, handlers) => { callbacks = handlers; opens++; return () => {}; },
  })("id", { onStory: (story) => received.push(story), onError: (error) => failures.push(error) });
  await delay(0);
  callbacks.error();
  await delay(10);
  assert.equal(opens, 2);
  callbacks.error();
  await delay(10);
  assert.equal(failures[0].message, "HTTP 401");
  assert.equal(opens, 2);
  stop();
});

test("unsubscribe during initial GET aborts and ignores its late response", async () => {
  let resolve;
  let signal;
  const stop = createSseStorySubscription({ mapStory,
    getStory: (_, requestSignal) => { signal = requestSignal; return new Promise((done) => { resolve = done; }); },
    openStream: () => { assert.fail("Must not open"); },
  })("id", { onStory: assert.fail, onError: assert.fail });
  stop();
  assert.equal(signal.aborted, true);
  resolve(state("PENDING"));
  await delay(0);
});

test("invalid event data closes the stream and reports an error", async () => {
  let callbacks;
  let closed = false;
  let failure;
  const stop = createSseStorySubscription({ mapStory, getStory: async () => state("PENDING"),
    openStream: (_, handlers) => { callbacks = handlers; return () => { closed = true; }; },
  })("id", { onStory() {}, onError: (error) => { failure = error; } });
  await delay(0);
  callbacks.message("not JSON");
  assert.equal(closed, true);
  assert.equal(failure.message, "Invalid story event");
  stop();
});

test("overall deadline closes an idle SSE stream", async () => {
  let closed = false;
  const error = await new Promise((resolve) => createSseStorySubscription({ maxWaitMs: 15, mapStory, getStory: async () => state("PENDING"),
    openStream: () => () => { closed = true; },
  })("id", { onStory() {}, onError: resolve }));
  assert.equal(error.name, "StoryWaitTimeoutError");
  assert.equal(closed, true);
});
