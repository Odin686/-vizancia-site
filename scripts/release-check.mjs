import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
const facts = JSON.parse(await readFile('data/app-releases.json', 'utf8'));
const release = await readFile('releases.html', 'utf8');
const home = await readFile('index.html', 'utf8');
for (const [name, count] of Object.entries(facts.counts)) {
  assert.match(release, new RegExp(`data-release-count="${name}">${count.toLocaleString('en-US')}</span>`), `${name}: release page differs from recorded facts`);
}
assert.equal(facts.marketing.minimumLessons, 100);
assert.ok(facts.counts.lessons >= facts.marketing.minimumLessons, '100+ lessons claim exceeds reviewed library');
assert.ok(home.includes('100+ lessons'), 'Homepage should use the reviewed lower-bound lesson claim');
assert.ok(home.includes('Games and challenges'));
assert.ok(home.includes('Guided learning paths'));
assert.doesNotMatch(home, /\b\d+ (?:short lessons|practice games|learning paths)\b|Sixteen games/i, 'Homepage must not promise fixed catalog totals');
assert.equal(createHash('sha256').update(await readFile('assets/app-icon.png')).digest('hex'), facts.appIconSha256, 'Shared app icon changed');
assert.equal(facts.ios.storeStatus, 'published');
assert.equal(facts.android.storeStatus, 'listed');
assert.equal(facts.android.version, null, 'Verify the Play Store version before adding it to the page');
assert.equal(facts.curriculumVersion, facts.ios.version);
assert.ok(release.includes(`The iOS ${facts.curriculumVersion} learning library`));
for (const platform of ['ios', 'android']) {
  const record = facts[platform];
  assert.match(record.sourceCommit, /^[a-f0-9]{40}$/);
  assert.equal(record.storeCheckedAt, facts.reviewed);
  const card = release.split(`id="${platform}">`)[1]?.split('</article>')[0];
  assert.ok(card?.includes(record.storeEvidence), `${platform}: check store destination`);
  const date = record.publishedAt || record.listingUpdatedAt;
  const visibleDate = new Date(date).toLocaleDateString('en-US', { timeZone: 'UTC', dateStyle: 'long' });
  assert.ok(card.includes(`<time datetime="${date}">${visibleDate}</time>`), `${platform}: check store date`);
  if (platform === 'ios') assert.ok(card.includes(`${record.version} available`));
  else assert.doesNotMatch(card, /\b\d+\.\d+\b/, 'No verified Android store version');
}
for (const file of ['index.html', 'campus.html']) {
  assert.doesNotMatch(await readFile(file, 'utf8'), /"softwareVersion"/, 'Shared iOS and Android metadata must avoid a single version');
}
// Optional check of pinned source snapshots. HEAD may contain later, unreleased work.
const args = process.argv.slice(2);
if (args.length) {
  assert.equal(args.length, 2, 'Usage: node scripts/release-check.mjs IOS_REPO ANDROID_REPO');
  for (const [index, platform] of ['ios','android'].entries()) {
    const dir = path.resolve(args[index]);
    const snapshot = facts[platform].sourceCommit;
    execFileSync('git', ['-C', dir, 'cat-file', '-e', snapshot + '^{commit}']);
    execFileSync('git', ['-C', dir, 'merge-base', '--is-ancestor', snapshot, 'HEAD']);
    const ios = platform === 'ios';
    const project = ios ? 'Vizancia.xcodeproj/project.pbxproj' : 'android/app/build.gradle';
    const settings = execFileSync('git', ['-C', dir, 'show', snapshot + ':' + project], {encoding:'utf8'});
    assert.ok(settings.includes(ios ? `MARKETING_VERSION = ${facts.ios.version};` : `versionName "${facts.android.sourceVersion}"`));
    assert.ok(settings.includes(ios ? `CURRENT_PROJECT_VERSION = ${facts.ios.build};` : `versionCode ${facts.android.sourceBuild}`));
  }
}
console.log('Release snapshots, flexible homepage claims and shared app icon verified.');
