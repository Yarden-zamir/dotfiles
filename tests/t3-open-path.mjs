#!/usr/bin/env node
// What bin/t3-open-path asks T3 Code for. A socket of the test stands in for the app.
import { execFile, execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, realpathSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import assert from "node:assert/strict";

const script = join(dirname(fileURLToPath(import.meta.url)), "../bin/t3-open-path");
const home = realpathSync(mkdtempSync("/tmp/t3open-"));
const env = { ...process.env, HOME: home, TMPDIR: home, GIT_CONFIG_GLOBAL: "/dev/null", GIT_CONFIG_NOSYSTEM: "1" };
const git = (...args) => execFileSync("git", args, { env, stdio: "pipe" });
const hash = createHash("sha256").update(join(home, ".t3", "userdata")).digest("hex").slice(0, 24);
mkdirSync(join(home, `t3code-${process.getuid()}`));
let asked;
const app = createServer((socket) =>
  socket.on("data", (data) => {
    asked = JSON.parse(data);
    socket.write(`${JSON.stringify({ requestId: asked.requestId, ok: true })}\n`);
  }),
);
await new Promise((ready) => app.listen(join(home, `t3code-${process.getuid()}`, `${hash}.sock`), ready));

const open = async (path) => {
  await promisify(execFile)(process.execPath, [script, path], { env });
  return [asked.workspaceRoot, asked.checkout?.worktreePath, asked.checkout?.branch];
};

try {
  const repo = join(home, "repo");
  const bare = join(repo, ".bare");
  git("init", "-q", "--bare", bare);
  const tree = execFileSync("git", ["--git-dir", bare, "mktree"], { env, input: "" }).toString().trim();
  const who = ["-c", "user.name=t", "-c", "user.email=t@example.com"];
  const commit = execFileSync("git", ["--git-dir", bare, ...who, "commit-tree", tree, "-m", "x"], { env }).toString().trim();
  for (const branch of ["develop", "fix", "parked"]) git("--git-dir", bare, "branch", branch, commit);
  const [develop, fix] = ["develop", "fix"].map((name) => join(repo, name));
  git("--git-dir", bare, "worktree", "add", "-q", fix, "fix");

  git("--git-dir", bare, "symbolic-ref", "HEAD", "refs/heads/parked");
  assert.deepEqual(await open(fix), [fix, undefined, undefined], "no primary checkout");

  mkdirSync(join(fix, "src"));
  assert.deepEqual(await open(join(fix, "src")), [fix, undefined, undefined], "a folder in a worktree");

  git("--git-dir", bare, "worktree", "add", "-q", develop, "develop");
  git("--git-dir", bare, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/develop");
  assert.deepEqual(await open(fix), [develop, fix, "fix"], "HEAD has no checkout");
  assert.deepEqual(await open(develop), [develop, undefined, undefined], "the primary checkout");

  git("--git-dir", bare, "symbolic-ref", "HEAD", "refs/heads/fix");
  assert.deepEqual(await open(develop), [develop, undefined, undefined], "origin wins");
  git("-C", develop, "checkout", "-q", "--detach");
  assert.deepEqual(await open(develop), [develop, undefined, undefined], "a detached primary checkout");
  git("-C", develop, "checkout", "-q", "develop");
  git("--git-dir", bare, "symbolic-ref", "--delete", "refs/remotes/origin/HEAD");
  assert.deepEqual(await open(develop), [fix, develop, "develop"], "HEAD without a default of origin");
  console.log("t3-open-path: ok");
} finally {
  app.close();
  rmSync(home, { recursive: true });
}
