// Self-test: node --test skills/watch-mr/scripts/fetch-comments.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseUrl, normalizeGithub, normalizeGitlab, selectNew } from './fetch-comments.mjs';

test('parseUrl recognizes GitHub PRs and GitLab MRs', () => {
  assert.deepEqual(parseUrl('https://github.com/o/r/pull/12/files'), { platform: 'github', host: 'github.com', repo: 'o/r', number: 12, url: 'https://github.com/o/r/pull/12' });
  assert.deepEqual(parseUrl('https://gitlab.example.com/g/sub/p/-/merge_requests/7#note_1'), { platform: 'gitlab', host: 'gitlab.example.com', project: 'g/sub/p', number: 7, url: 'https://gitlab.example.com/g/sub/p/-/merge_requests/7' });
  assert.equal(parseUrl('https://github.com/o/r/issues/3'), null);
  assert.equal(parseUrl('not a url'), null);
  assert.equal(parseUrl('ftp://github.com/o/r/pull/1'), null);
});

test('normalizeGithub skips empty review bodies and marks bots and thread state', () => {
  const out = normalizeGithub({
    issueComments: [{ id: 1, user: { login: 'coderabbitai[bot]', type: 'Bot' }, html_url: 'u1', body: 'b', created_at: '2026-01-01T00:00:00Z' }],
    reviews: [{ id: 2, user: { login: 'a' }, body: '', submitted_at: '2026-01-01T00:00:00Z' }, { id: 3, user: { login: 'a' }, body: 'fix x', state: 'CHANGES_REQUESTED', submitted_at: '2026-01-01T00:00:00Z' }],
    reviewComments: [{ id: 4, user: { login: 'a', type: 'User' }, html_url: 'u4', path: 'f.ts', line: 9, body: 'b', created_at: '2026-01-01T00:00:00Z' }],
    threads: new Map([[4, { resolved: false, threadId: 'thread:T' }]]),
  });
  assert.deepEqual(out.map((c) => c.id), ['issue_comment:1', 'review:3', 'review_comment:4']);
  assert.equal(out[0].isBot, true);
  assert.equal(out[2].unresolved, true);
  assert.equal(out[2].threadId, 'thread:T');
});

test('normalizeGitlab skips system notes and reads resolution', () => {
  const out = normalizeGitlab([{ id: 'd1', notes: [
    { id: 10, system: true, body: 'added 1 commit' },
    { id: 11, author: { username: 'rev' }, body: 'rename', created_at: '2026-01-01T01:00:00.000+01:00', resolvable: true, resolved: false, position: { new_path: 'a.js', new_line: 3 } },
  ] }], 'https://gl/p/-/merge_requests/1');
  assert.equal(out.length, 1);
  assert.deepEqual([out[0].id, out[0].path, out[0].unresolved, out[0].url], ['note:11', 'a.js', true, 'https://gl/p/-/merge_requests/1#note_11']);
});

test('selectNew: first run uses unresolved + since, later runs use seen ids', () => {
  const cs = [
    { id: 'a', createdAt: '2026-01-01T00:00:00Z', unresolved: true },
    { id: 'b', createdAt: '2026-01-01T00:00:00Z', unresolved: false },
    { id: 'c', createdAt: '2026-01-02T01:30:00+02:00', unresolved: false }, // 23:30Z on Jan 1: after since
  ];
  assert.deepEqual(selectNew(cs, null, '2026-01-01T12:00:00Z').map((c) => c.id), ['a', 'c']);
  assert.deepEqual(selectNew(cs, { seen: ['a', 'b'] }, 'ignored').map((c) => c.id), ['c']);
});
