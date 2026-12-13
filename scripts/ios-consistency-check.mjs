// Catch privacy and release-status drift across visible copy, metadata and facts.
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';

const facts = JSON.parse(await readFile('data/app-releases.json', 'utf8'));
const disclosures = JSON.parse(await readFile('data/ios-app-disclosures.json', 'utf8'));
assert.equal(facts.ios.version, disclosures.candidateVersion);
assert.equal(facts.ios.build, disclosures.candidateBuild);
assert.equal(facts.ios.analyticsDefault, 'off');
assert.equal(facts.android.analyticsDefault, 'off');
assert.equal(facts.privacyPolicyUrl, 'https://vizancia.com/privacy.html');
assert.ok(disclosures.sections[0].bullets.some(b => b.includes('Adult / Lifelong Learner')));
assert.ok(disclosures.sections[3].bullets.some(b => b.includes('school grade level withdraws consent')));
assert.match(disclosures.sourcePolicySha256, /^[a-f0-9]{64}$/);
assert.equal(disclosures.sections.map(s => s.sourceSection).join(','), '5,6,7,8,9,10,11,12,13');

const skip = new Set(['.git', '.openai', 'dist', 'docs', 'node_modules']);
async function pages(dir = '.') {
  const result = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    if (skip.has(entry.name)) continue;
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) result.push(...await pages(file));
    else if (file.endsWith('.html')) result.push(file);
  }
  return result;
}
for (const file of await pages()) {
  const text = await readFile(file, 'utf8');
  assert.doesNotMatch(text, /(?:does not (?:include|contain)|without)[^.<]{0,100}(?:analytics SDK|behavioural analytics)/i, `${file}: obsolete no-SDK claim`);
  if (file !== 'changelog.html') {
    assert.doesNotMatch(text, /\b4\.[23]\b|\b5\.1 (?:is )?(?:available|live|released)|high grade band|upcoming iOS and Android/i, `${file}: review old or prerelease product claims`);
  }
  assert.doesNotMatch(text, /info@vizancia\.com/i, `${file}: use the confirmed support contact`);
}
const policy = await readFile('privacy.html', 'utf8');
assert.ok(policy.includes('<link rel="canonical" href="https://vizancia.com/privacy.html"'));
assert.ok(policy.includes('Android storage and sharing'));
assert.doesNotMatch(policy, /href="https:\/\/(?:odin686\.github\.io|github\.com\/Odin686)\/[^" ]*privacy/i, 'Policy destination must use the branded website');
assert.ok(policy.includes('iOS 5.0 may also report automatic screen views'));
assert.doesNotMatch(policy, /automatic screen reporting (?:is|are) disabled/i);
assert.ok(policy.includes('I’m 18+ and accept'));
assert.ok(policy.includes('Essential only'));
assert.ok(policy.includes('id="website-measurement"'));
assert.ok(policy.includes('id="ios-analytics"'));

// Search engines must see the same privacy answer a visitor can read.
const support = await readFile('support.html', 'utf8');
const faq = [...support.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)]
  .map(m => JSON.parse(m[1])).find(d => d['@type'] === 'FAQPage');
const normalize = text => text.replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
for (const entry of faq.mainEntity) {
  const detail = [...support.matchAll(/<details\b[^>]*>([\s\S]*?)<\/details>/g)]
    .find(m => normalize(m[1].match(/<summary>([\s\S]*?)<\/summary>/)?.[1] || '') === entry.name);
  assert.ok(detail, `Missing visible FAQ: ${entry.name}`);
  const answer = detail[1].replace(/<summary>[\s\S]*?<\/summary>/, '');
  assert.equal(normalize(answer), normalize(entry.acceptedAnswer.text), `FAQ metadata differs: ${entry.name}`);
}
console.log('iOS disclosures, consent boundaries, contact and visible/structured FAQ consistency verified.');
