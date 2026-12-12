import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import ts from "typescript";

async function moduleUrl(path, imports = {}) {
  let source = await readFile(new URL(`../${path}`, import.meta.url), "utf8");
  for (const [name, replacement] of Object.entries(imports)) source = source.replaceAll(`"${name}"`, `"${replacement}"`);
  const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 } });
  return `data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`;
}
const clientUrl = await moduleUrl("src/shared/api/request.ts");
const { signIn, signUp, getCurrentUser, signOut } = await import(await moduleUrl("src/entities/user/api/auth.ts", { "@/shared/api": clientUrl }));
const { getAuthErrorMessage } = await import(await moduleUrl("src/feature/auth/model/error-message.ts", { "@/shared/api": clientUrl }));
const { validateAuthFields } = await import(await moduleUrl("src/feature/auth/model/validation.ts"));
const user = { userId: "user-1", email: "reader@example.com", nickname: "김" };
const input = { email: "reader@example.com", nickname: "김", password: "password1", confirmation: "password1" };

test("signup sends BE fields only, preserves password, includes credentials", async (context) => {
  let sent;
  context.mock.method(globalThis, "fetch", async (url, init) => { sent = { url, init }; return new Response(JSON.stringify(user), { status: 201 }); });
  assert.deepEqual(await signUp({ ...input, email: ` ${input.email} `, nickname: " 김 ", password: " password1 " }), user);
  assert.ok(sent.url.endsWith("/api/signup"));
  assert.equal(sent.init.method, "POST");
  assert.equal(sent.init.credentials, "include");
  assert.deepEqual(JSON.parse(sent.init.body), { email: input.email, nickname: "김", password: " password1 " });
});

test("signin uses the /signin endpoint and includes browser session cookies", async (context) => {
  let sent;
  const controller = new AbortController();
  context.mock.method(globalThis, "fetch", async (url, init) => { sent = { url, init }; return new Response(JSON.stringify(user)); });
  assert.deepEqual(await signIn(input, controller.signal), user);
  assert.ok(sent.url.endsWith("/api/signin"));
  assert.equal(sent.init.credentials, "include");
  assert.equal(sent.init.signal, controller.signal);
  assert.deepEqual(JSON.parse(sent.init.body), { email: input.email, password: input.password });
});

for (const [status, text] of [[401, "이메일 또는 비밀번호"], [409, "이미 사용 중인 이메일"], [422, "입력 조건"], [429, "요청이 많아요"]]) {
  test(`HTTP ${status} preserves failure and provides a useful message`, async (context) => {
    context.mock.method(globalThis, "fetch", async () => new Response("{}", { status }));
    await assert.rejects(signIn(input), (error) => {
      assert.equal(error.status, status);
      assert.ok(getAuthErrorMessage(error).includes(text));
      return true;
    });
  });
}

test("malformed successful response cannot simulate a login", async (context) => {
  context.mock.method(globalThis, "fetch", async () => new Response("{}"));
  await assert.rejects(signIn(input), /Invalid user response/);
});

test("signup matches nickname codepoint lengths and bcrypt UTF-8 limit", () => {
  assert.deepEqual(validateAuthFields("signup", input, true), {});
  assert.deepEqual(validateAuthFields("signup", { ...input, nickname: "😀".repeat(30) }, true), {});
  assert.ok(validateAuthFields("signup", { ...input, nickname: "가".repeat(31) }, true).nickname);
  assert.ok(validateAuthFields("signup", { ...input, nickname: "  " }, true).nickname);
  assert.deepEqual(validateAuthFields("signup", { ...input, password: "가".repeat(24), confirmation: "가".repeat(24) }, true), {});
  assert.ok(validateAuthFields("signup", { ...input, password: "가".repeat(25), confirmation: "가".repeat(25) }, true).password);
});

test("confirmation and minimum length are enforced only when signing up", () => {
  assert.ok(validateAuthFields("signup", { ...input, confirmation: "different" }, true).confirmation);
  assert.ok(validateAuthFields("signup", { ...input, password: "short" }, true).password);
  assert.deepEqual(validateAuthFields("login", { ...input, password: "short", confirmation: "" }, true), {});
  assert.ok(validateAuthFields("login", { ...input, password: "" }, true).password);
  assert.ok(validateAuthFields("login", input, false).email);
});


test("me restores the logged-in user and requests fresh data", async (context) => {
  context.mock.method(globalThis, "fetch", async (url, init) => {
    assert.ok(url.endsWith("/api/me"));
    assert.equal(init.credentials, "include");
    assert.equal(init.cache, "no-store");
    return new Response(JSON.stringify(user));
  });
  assert.deepEqual(await getCurrentUser(), user);
});

test("me treats only 401 as signed out, not a server failure", async (context) => {
  const mock = context.mock.method(globalThis, "fetch", async () => new Response("{}", { status: 401 }));
  assert.equal(await getCurrentUser(), null);
  mock.mock.mockImplementation(async () => new Response("{}", { status: 500 }));
  await assert.rejects(getCurrentUser(), (error) => error.status === 500);
});

test("signout accepts 204 with no JSON body and sends the session cookie", async (context) => {
  context.mock.method(globalThis, "fetch", async (url, init) => {
    assert.ok(url.endsWith("/api/signout"));
    assert.equal(init.credentials, "include");
    return new Response(null, { status: 204 });
  });
  assert.equal(await signOut(), undefined);
});
