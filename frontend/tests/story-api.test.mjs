import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { setTimeout as delay } from "node:timers/promises";
import ts from "typescript";

// Exercise production TypeScript without adding a runner dependency.
async function moduleUrl(path, imports = {}) {
  let source = await readFile(new URL(`../${path}`, import.meta.url), "utf8");
  for (const [name, replacement] of Object.entries(imports)) source = source.replaceAll(`"${name}"`, `"${replacement}"`);
  const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 } });
  return `data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`;
}
const { createPollingStorySubscription, StoryWaitTimeoutError } = await import(await moduleUrl("src/entities/story/api/poll-story.ts"));
const { validateRepositoryUrl } = await import(await moduleUrl("src/feature/enter-repository-url/model/validateRepositoryUrl.ts"));
const requestUrl = await moduleUrl("src/shared/api/request.ts");
const { ApiError } = await import(requestUrl);
const adapterUrl = await moduleUrl("src/entities/story/model/adapter.ts");
const { mapStory, mapStoryCreated } = await import(adapterUrl);
const { paginateText } = await import(await moduleUrl("src/shared/ui/flip-book/paginate-text.ts"));
const { createStory, getStory, listStories } = await import(await moduleUrl("src/entities/story/api/story.ts", { "@/shared/api": requestUrl, "../model/adapter": adapterUrl }));
const dto = (status) => ({ storyId: "story-1", repo: { owner: "owner", name: "repo", headSha: "abc" }, status, title: null, chapters: [], characters: [], moral: null });
const story = (status) => ({ id: "story-1", repo: "owner/repo", status, title: null, chapters: [] });

for (const terminal of ["ready", "failed"]) {
  test(`pending → ${terminal}: sequential polling stops at terminal state`, async () => {
    let calls = 0;
    let inFlight = 0;
    const received = [];
    let unsubscribe;
    await new Promise((resolve, reject) => {
      const subscribe = createPollingStorySubscription({
        intervalMs: 1,
        getStory: async () => {
          assert.equal(inFlight++, 0, "Requests must not overlap");
          await delay(3);
          inFlight--;
          return story(++calls === 3 ? terminal : "pending");
        },
      });
      unsubscribe = subscribe("story-1", {
        onStory(value) { received.push(value.status); if (value.status === terminal) resolve(); },
        onError: reject,
      });
    });
    await delay(15);
    unsubscribe();
    assert.deepEqual(received, ["pending", "pending", terminal]);
    assert.equal(calls, 3);
  });
}

test("unsubscribe aborts in-flight fetch and ignores a late result", async () => {
  let signal;
  let resolveRequest;
  const received = [];
  const subscribe = createPollingStorySubscription({ getStory: (_, inputSignal) => {
    signal = inputSignal;
    return new Promise((resolve) => { resolveRequest = resolve; });
  } });
  const stop = subscribe("old-id", { onStory: (value) => received.push(value), onError: (error) => received.push(error) });
  stop();
  assert.equal(signal.aborted, true);
  resolveRequest(story("ready"));
  await delay(5);
  assert.deepEqual(received, []);
});

test("unsubscribe after pending prevents scheduled requests", async () => {
  let calls = 0;
  let stop;
  await new Promise((resolve) => {
    stop = createPollingStorySubscription({ intervalMs: 5, getStory: async () => { calls++; return story("pending"); } })("id", {
      onStory() { stop(); resolve(); }, onError: assert.fail,
    });
  });
  await delay(15);
  assert.equal(calls, 1);
});

test("request error stops polling; a new subscription can retry", async () => {
  let calls = 0;
  const subscribe = createPollingStorySubscription({ intervalMs: 1, getStory: async () => {
    if (++calls === 1) throw new Error("offline");
    return story("ready");
  } });
  const error = await new Promise((resolve) => subscribe("id", { onStory: assert.fail, onError: resolve }));
  assert.equal(error.message, "offline");
  await delay(10);
  assert.equal(calls, 1);
  const result = await new Promise((resolve, reject) => subscribe("id", { onStory: resolve, onError: reject }));
  assert.equal(result.status, "ready");
});

test("overall deadline aborts an outstanding request and emits timeout once", async () => {
  let signal;
  let errors = 0;
  const result = await new Promise((resolve) => createPollingStorySubscription({
    maxWaitMs: 15,
    requestTimeoutMs: 500,
    getStory: (_, requestSignal) => { signal = requestSignal; return new Promise(() => {}); },
  })("id", { onStory: assert.fail, onError(error) { errors++; resolve(error); } }));
  assert.ok(result instanceof StoryWaitTimeoutError);
  assert.equal(signal.aborted, true);
  await delay(10);
  assert.equal(errors, 1);
});

test("individual request timeout aborts fetch and is reported", async () => {
  const result = await new Promise((resolve) => createPollingStorySubscription({
    maxWaitMs: 500,
    requestTimeoutMs: 10,
    getStory: (_, signal) => new Promise((_, reject) => signal.addEventListener("abort", () => reject(signal.reason), { once: true })),
  })("id", { onStory: assert.fail, onError: resolve }));
  assert.equal(result.name, "TimeoutError");
});

test("repository URL validation normalizes clone URLs and rejects wrong targets/credentials", () => {
  assert.equal(validateRepositoryUrl(" https://github.com/owner/repository.git/ "), "https://github.com/owner/repository");
  for (const value of ["", "ghp_secret", "https://github.com.evil.com/a/b", "https://github.com/a/b/tree/main", "https://token@github.com/a/b", "http://github.com/a/b", "https://github.com/a/b?token=secret"]) assert.equal(validateRepositoryUrl(value), null, value);
});

test("POST request body, GET ID encoding, no-store and cancellation signal", async (context) => {
  const requests = [];
  context.mock.method(globalThis, "fetch", async (url, init) => { requests.push({ url, init }); return new Response(JSON.stringify(init.method === "POST" ? { storyId: "story-1", status: "PENDING" } : dto("COLLECTING")), { status: init.method === "POST" ? 202 : 200 }); });
  const controller = new AbortController();
  await createStory("https://github.com/a/b", controller.signal);
  await getStory("id/with spaces", controller.signal);
  assert.ok(requests[0].url.endsWith("/api/stories"));
  assert.equal(requests[0].init.method, "POST");
  assert.deepEqual(JSON.parse(requests[0].init.body), { repoUrl: "https://github.com/a/b", style: "TRADITIONAL" });
  assert.equal(requests[0].init.signal, controller.signal);
  assert.ok(requests[1].url.endsWith("/api/stories/id%2Fwith%20spaces"));
  assert.equal(requests[1].init.cache, "no-store");
});

test("501 is an API error, never a fake success", async (context) => {
  context.mock.method(globalThis, "fetch", async () => new Response("not implemented", { status: 501 }));
  await assert.rejects(createStory("https://github.com/a/b"), (error) => error instanceof ApiError && error.status === 501);
});

test("library loads authenticated summaries without chapter data", async (context) => {
  const createdAt = "2026-12-12T00:00:00Z";
  const responses = [
    Response.json([
      { storyId: "done", status: "DONE", title: "달빛 이야기", repo: { owner: "owner", name: "repo" }, createdAt },
      { storyId: "failed", status: "FAILED", title: null, repo: { owner: "owner", name: "repo" }, createdAt },
    ]),
    Response.json([]),
    new Response(null, { status: 401 }),
  ];
  context.mock.method(globalThis, "fetch", async (url, init) => {
    assert.ok(url.endsWith("/api/stories"));
    assert.equal(init.credentials, "include");
    assert.equal(init.cache, "no-store");
    return responses.shift();
  });

  assert.deepEqual(await listStories(), [
    { id: "done", stage: "DONE", status: "ready", title: "달빛 이야기", repo: "owner/repo", createdAt },
    { id: "failed", stage: "FAILED", status: "failed", title: null, repo: "owner/repo", createdAt },
  ]);
  assert.deepEqual(await listStories(), []);
  await assert.rejects(listStories(), (error) => error instanceof ApiError && error.status === 401);
});

test("invalid response ID/status is rejected before navigating or polling forever", async (context) => {
  context.mock.method(globalThis, "fetch", async () => new Response(JSON.stringify({ ...story("unknown"), id: "" })));
  await assert.rejects(createStory("https://github.com/a/b"), /Invalid story/);
});


test("creation maps storyId and every BE status without expecting a full story", () => {
  for (const stage of ["PENDING", "COLLECTING", "SPLITTING", "WRITING", "DRAWING", "DONE", "FAILED"]) {
    assert.deepEqual(mapStoryCreated({ storyId: "id", status: stage }), { id: "id", stage, status: stage === "DONE" ? "ready" : stage === "FAILED" ? "failed" : "pending" });
  }
});

test("GET/SSE adapter orders chapters and images for the book viewer", () => {
  const mapped = mapStory({ ...dto("DONE"), chapters: [
    { order: 2, title: "두 번째", content: "둘", images: ["https://assets/3.png"] },
    { order: 1, title: "첫 번째", content: "하나", images: ["https://assets/1.png", "https://assets/2.png"] },
  ] });
  assert.equal(mapped.status, "ready");
  assert.equal(mapped.repo, "owner/repo");
  assert.deepEqual(mapped.pages.map((page) => page.src), ["https://assets/1.png", "https://assets/2.png", "https://assets/3.png"]);
  assert.equal(mapped.chapters[0].body, "하나");
});

test("GET/SSE adapter preserves text chapters without image fields", () => {
  const mapped = mapStory({ ...dto("DONE"), chapters: [
    { order: 2, title: "두 번째", content: "마지막 장" },
    { order: 1, title: "첫 번째", content: "옛날 옛적에.\n\n새로운 이야기." },
  ] });
  assert.deepEqual(mapped.chapters.map(({ title, body }) => [title, body]), [
    ["첫 번째", "옛날 옛적에.\n\n새로운 이야기."],
    ["두 번째", "마지막 장"],
  ]);
  assert.deepEqual(mapped.pages, []);
});

test("book pagination keeps long Korean text in order without repeating or dropping it", () => {
  const body = "옛날 옛적에 달이 떴어요.\n\n".repeat(30) + "👩‍👧".repeat(80);
  const graphemes = new Intl.Segmenter("ko");
  const length = (text) => Array.from(graphemes.segment(text)).length;
  const pages = paginateText(body, (text, first) => length(text) <= (first ? 24 : 40));

  assert.ok(pages.length > 2);
  assert.equal(pages.join(""), body);
  assert.ok(pages.every((text, index) => length(text) <= (index === 0 ? 24 : 40)));
  assert.ok(pages.every((text) => !text.startsWith("\u200d") && !text.endsWith("\u200d")));
});
