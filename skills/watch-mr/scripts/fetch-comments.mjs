#!/usr/bin/env node
// fetch-comments.mjs — fetch new PR/MR comments from GitHub or GitLab.
//
// Usage:
//   node fetch-comments.mjs --url <pr-or-mr-url> --state <state.json> [--since <iso>]
//
// stdout: JSON { pr, access, new: [comment...] }
// stderr: SUCCESS / WARN / FAIL lines
// Exit codes: 0 success, 1 failure.
//
// First run (state file missing): selects unresolved review threads plus comments
// created after --since (default: HEAD commit date). Later runs: every comment id
// not seen before. All fetched ids are stored in the state file after each run.
// Uses the gh/glab CLI when installed and authenticated, else the REST API with
// GH_TOKEN/GITHUB_TOKEN or GITLAB_TOKEN (unauthenticated if no token is set).

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { pathToFileURL } from 'node:url';

const PER_PAGE = 100;

export function parseUrl(raw) {
  let u;
  try {
    u = new URL(raw);
  } catch {
    return null;
  }
  if (!/^https?:$/.test(u.protocol)) return null;
  const gl = u.pathname.match(/^\/(.+?)\/-\/merge_requests\/(\d+)/);
  if (gl) return { platform: 'gitlab', host: u.host, project: gl[1], number: Number(gl[2]), url: `${u.origin}${gl[0]}` };
  const gh = u.pathname.match(/^\/([^/]+)\/([^/]+)\/pull\/(\d+)/);
  if (gh) return { platform: 'github', host: u.host, repo: `${gh[1]}/${gh[2]}`, number: Number(gh[3]), url: `${u.origin}${gh[0]}` };
  return null;
}

const isBotName = (login = '') => /\[bot\]$|(^|[-_])bot($|[-_])/i.test(login);

export function normalizeGithub({ issueComments, reviews, reviewComments, threads }) {
  // threads: Map<reviewCommentDatabaseId, { resolved, threadId }> (empty when GraphQL is unavailable)
  const out = [];
  for (const c of issueComments) {
    out.push({ id: `issue_comment:${c.id}`, kind: 'issue_comment', author: c.user?.login, isBot: c.user?.type === 'Bot' || isBotName(c.user?.login), url: c.html_url, path: null, line: null, body: c.body ?? '', createdAt: c.created_at, threadId: null, unresolved: false });
  }
  for (const r of reviews) {
    if (!r.body?.trim()) continue; // empty review bodies carry no request; their inline comments are fetched separately
    out.push({ id: `review:${r.id}`, kind: 'review', author: r.user?.login, isBot: r.user?.type === 'Bot' || isBotName(r.user?.login), url: r.html_url, path: null, line: null, body: r.body, state: r.state, createdAt: r.submitted_at, threadId: null, unresolved: false });
  }
  for (const c of reviewComments) {
    const t = threads.get(c.id);
    out.push({ id: `review_comment:${c.id}`, kind: 'review_comment', author: c.user?.login, isBot: c.user?.type === 'Bot' || isBotName(c.user?.login), url: c.html_url, path: c.path, line: c.line ?? c.original_line ?? null, body: c.body ?? '', createdAt: c.created_at, threadId: t?.threadId ?? `review_comment:${c.in_reply_to_id ?? c.id}`, unresolved: t ? !t.resolved : false });
  }
  return out;
}

export function normalizeGitlab(discussions, mrUrl) {
  const out = [];
  for (const d of discussions) {
    for (const n of d.notes ?? []) {
      if (n.system) continue;
      out.push({ id: `note:${n.id}`, kind: n.position ? 'diff_note' : 'note', author: n.author?.username, isBot: n.author?.bot === true || isBotName(n.author?.username), url: `${mrUrl}#note_${n.id}`, path: n.position?.new_path ?? n.position?.old_path ?? null, line: n.position?.new_line ?? n.position?.old_line ?? null, body: n.body ?? '', createdAt: n.created_at, threadId: `discussion:${d.id}`, unresolved: n.resolvable === true && n.resolved === false });
    }
  }
  return out;
}

export function selectNew(comments, state, since) {
  // Date.parse: GitLab dates may carry a UTC offset, so string comparison is wrong
  if (!state) return comments.filter((c) => c.unresolved || Date.parse(c.createdAt) > Date.parse(since));
  const seen = new Set(state.seen);
  return comments.filter((c) => !seen.has(c.id));
}

function hasCli(bin, host) {
  try {
    execFileSync(bin, ['auth', 'status', '--hostname', host], { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
}

function makeClient(ref) {
  const gh = ref.platform === 'github';
  const bin = gh ? 'gh' : 'glab';
  if (hasCli(bin, ref.host)) {
    const run = (args) => JSON.parse(execFileSync(bin, ['api', '--hostname', ref.host, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024 }));
    return {
      access: `cli (${bin})`,
      get: async (path) => run([path]),
      graphql: async (query, vars) => run(['graphql', '-f', `query=${query}`, ...Object.entries(vars).flatMap(([k, v]) => ['-F', `${k}=${v}`])]),
    };
  }
  const token = gh ? process.env.GH_TOKEN || process.env.GITHUB_TOKEN : process.env.GITLAB_TOKEN;
  const base = gh ? (ref.host === 'github.com' ? 'https://api.github.com' : `https://${ref.host}/api/v3`) : `https://${ref.host}/api/v4`;
  const headers = { Accept: 'application/json' };
  if (token) headers[gh ? 'Authorization' : 'PRIVATE-TOKEN'] = gh ? `Bearer ${token}` : token;
  const call = async (url, init = {}) => {
    const res = await fetch(url, { ...init, headers: { ...headers, ...init.headers } });
    if (!res.ok) throw new Error(`${init.method ?? 'GET'} ${url} -> HTTP ${res.status}`);
    return res.json();
  };
  return {
    access: `api (${token ? 'token' : 'unauthenticated'})`,
    get: (path) => call(`${base}/${path}`),
    graphql: async (query, variables) => {
      if (!token) throw new Error('GraphQL needs a token');
      const url = ref.host === 'github.com' ? 'https://api.github.com/graphql' : `https://${ref.host}/api/graphql`;
      const body = await call(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }) });
      if (body.errors) throw new Error(JSON.stringify(body.errors));
      return body;
    },
  };
}

async function getAll(client, path) {
  const out = [];
  for (let page = 1; ; page++) {
    const sep = path.includes('?') ? '&' : '?';
    const items = await client.get(`${path}${sep}per_page=${PER_PAGE}&page=${page}`);
    out.push(...items);
    if (items.length < PER_PAGE) return out;
  }
}

const THREADS_QUERY = `query($owner:String!,$name:String!,$number:Int!){repository(owner:$owner,name:$name){pullRequest(number:$number){reviewThreads(first:100){nodes{id isResolved comments(first:100){nodes{databaseId}}}}}}}`;

async function fetchGithub(client, ref, warn) {
  const p = `repos/${ref.repo}`;
  const pr = await client.get(`${p}/pulls/${ref.number}`);
  const head = await client.get(`${p}/commits/${pr.head.sha}`);
  const [issueComments, reviews, reviewComments] = await Promise.all([
    getAll(client, `${p}/issues/${ref.number}/comments`),
    getAll(client, `${p}/pulls/${ref.number}/reviews`),
    getAll(client, `${p}/pulls/${ref.number}/comments`),
  ]);
  const threads = new Map();
  try {
    const [owner, name] = ref.repo.split('/');
    const res = await client.graphql(THREADS_QUERY, { owner, name, number: ref.number });
    // shortcut: first 100 threads x 100 comments only; paginate if PRs ever exceed that
    for (const t of res.data.repository.pullRequest.reviewThreads.nodes) {
      for (const c of t.comments.nodes) threads.set(c.databaseId, { resolved: t.isResolved, threadId: `thread:${t.id}` });
    }
  } catch (e) {
    warn(`review thread resolution unavailable (${e.message}); inline comments are selected by date only`);
  }
  return {
    pr: { platform: 'github', url: ref.url, title: pr.title, state: pr.merged ? 'merged' : pr.state, headBranch: pr.head.ref, headSha: pr.head.sha, headCommitDate: head.commit.committer.date },
    comments: normalizeGithub({ issueComments, reviews, reviewComments, threads }),
  };
}

async function fetchGitlab(client, ref) {
  const p = `projects/${encodeURIComponent(ref.project)}`;
  const mr = await client.get(`${p}/merge_requests/${ref.number}`);
  const head = await client.get(`${p}/repository/commits/${mr.sha}`);
  const discussions = await getAll(client, `${p}/merge_requests/${ref.number}/discussions`);
  const state = mr.state === 'opened' ? 'open' : mr.state;
  return {
    pr: { platform: 'gitlab', url: ref.url, title: mr.title, state, headBranch: mr.source_branch, headSha: mr.sha, headCommitDate: head.committed_date },
    comments: normalizeGitlab(discussions, ref.url),
  };
}

async function main() {
  const { values } = parseArgs({ options: { url: { type: 'string' }, state: { type: 'string' }, since: { type: 'string' } } });
  if (!values.url || !values.state) throw new Error('usage: fetch-comments.mjs --url <pr-or-mr-url> --state <state.json> [--since <iso>]');
  const ref = parseUrl(values.url);
  if (!ref) throw new Error(`not a GitHub PR or GitLab MR URL: ${values.url}`);
  const warn = (msg) => console.error(`WARN: ${msg}`);
  const client = makeClient(ref);
  const { pr, comments } = ref.platform === 'github' ? await fetchGithub(client, ref, warn) : await fetchGitlab(client, ref);
  const state = existsSync(values.state) ? JSON.parse(readFileSync(values.state, 'utf8')) : null;
  const since = values.since ?? pr.headCommitDate;
  if (Number.isNaN(Date.parse(since))) throw new Error(`invalid --since date: ${since}`);
  const fresh = selectNew(comments, state, since);
  const seen = [...new Set([...(state?.seen ?? []), ...comments.map((c) => c.id)])];
  writeFileSync(values.state, JSON.stringify({ url: ref.url, since: state?.since ?? since, seen }, null, 2));
  console.log(JSON.stringify({ pr, access: client.access, new: fresh }, null, 2));
  console.error(`SUCCESS: ${fresh.length} new comment(s) on ${ref.url} via ${client.access}; PR state: ${pr.state}`);
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  main().catch((e) => {
    console.error(`FAIL: ${e.message}`);
    process.exit(1);
  });
}
