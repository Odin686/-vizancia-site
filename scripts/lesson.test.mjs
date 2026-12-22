import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';

const data = async name => JSON.parse(await readFile('data/' + name + '.json', 'utf8'));
const studio = await data('evidence-to-action-studio');
const publication = await data('classroom-publication');
const html = await readFile('teachers/activity/index.html', 'utf8');
const slides = JSON.parse(html.match(/const slides=(.*?);let index/)[1]);

test('All twelve original source records appear intact in the packet and projection', async () => {
  const original = (await data('evidence-to-action')).case.sessions.flatMap(s => s.cards);
  const records = studio.pages.flatMap(page => page.blocks).filter(b => b.type === 'source');
  assert.equal(records.length, 12);
  assert.equal(original.length, 12);
  for (const {title, source, body} of original) {
    assert.ok(records.some(b => b.label === title && b.source === source && b.text === body), title);
    const slide = slides.find(s => s.title === title);
    assert.equal(slide?.body, source + '\n\n' + body, title);
    if (source.includes('Authored simulation')) assert.match(slide.kind, /Prepared AI/);
  }
});

test('Page codes, session links and the answer sequence agree with the guide', async () => {
  assert.equal(slides.length, publication.projectionSlides);
  const teachers = await readFile('teachers/index.html', 'utf8');
  for (const session of [1, 2, 3, 4]) {
    const start = slides.findIndex(s => s.session === session);
    assert.equal(slides[start].kind, 'Begin');
    assert.ok(teachers.includes('href="activity/#' + (start + 1) + '"'));
  }
  assert.deepEqual(studio.pages.map(p => p.code),
    ['T', 'S'].flatMap(prefix => Array.from({length: 15}, (_, i) => prefix + String(i).padStart(2, '0'))));
  assert.deepEqual(slides.filter(s => s.notes).map(s => s.session), [2, 3, 4]);
  assert.equal(slides.at(-2).notes, '');
  assert.equal(slides.at(-2).title, studio.pages.at(-2).title);
});

test('Each PDF matches the publication manifest and the legacy link still works', async () => {
  assert.deepEqual(publication.files.map(f => f.pages), [30, 15, 15]);
  for (const entry of publication.files) {
    const pdf = await readFile('teachers/activity/' + entry.file);
    assert.equal(pdf.length, entry.sizeBytes);
    assert.equal(createHash('sha256').update(pdf).digest('hex'), entry.sha256);
    if (entry.pages === 30) {
      assert.deepEqual(pdf, await readFile('teachers/activity/can-we-trust-this-pilot.pdf'));
    }
  }
});

test('The homepage uses the 5.0 Campus and Learn captures plus the three existing guides', async () => {
  const home = await readFile('index.html', 'utf8');
  const hero = home.split('class="home-hero">')[1].split('</section>')[0];
  const learn = home.split('id="learn-path"')[1].split('</section>')[0];
  assert.ok(hero.includes('Understand AI.') && hero.includes('Think for yourself.'));
  assert.ok(learn.includes('assets/characters/learn-guides-v2.png'));
  for (const [section, name] of [[hero, 'ipad-campus'], [hero, 'iphone-learn'], [learn, 'ipad-learn'], [learn, 'iphone-learn']]) {
    assert.ok(section.includes('assets/screenshots/5.0/' + name + '.webp'));
  }
});

test('The folded garden activity is a two-sided download with printing instructions', async () => {
  const page = await readFile('teachers/index.html', 'utf8');
  const {file, pages, sizeBytes, sha256} = publication.pamphlet;
  const pdf = await readFile('teachers/activity/' + file);
  assert.equal(pages, 2);
  assert.equal(pdf.length, sizeBytes);
  assert.equal(createHash('sha256').update(pdf).digest('hex'), sha256);
  assert.ok(page.includes('href="activity/' + file + '" download'));
  assert.match(page, /short edge/);
  for (const entry of publication.files) {
    assert.ok(page.includes('href="activity/' + entry.file + '" download'));
  }
});

test('The four printed previews open the expected packet pages', async () => {
  const preview = await readFile('assets/fieldwork/pages.js', 'utf8');
  const entries = [...preview.matchAll(/\[(\d+), '[^']+', '([a-z]+\.png)(?:\?v=\d+)?'\]/g)];
  assert.deepEqual(entries.map(([, n]) => studio.pages[Number(n) - 1].code), ['T00', 'T05', 'S03', 'S11']);
  for (const [, , file] of entries) {
    const image = await readFile('assets/fieldwork/' + file);
    assert.equal(image.readUInt32BE(16), 866);
    assert.equal(image.readUInt32BE(20), 1120);
  }
});

test('Teacher landing page shares the homepage styles and navigation', async () => {
  const home = await readFile('index.html', 'utf8');
  const teachers = await readFile('teachers/index.html', 'utf8');
  for (const css of ['assets/pro-pages.css', 'assets/home.css']) {
    assert.ok(teachers.includes('href="/' + css + '?'), css);
  }
  const links = (html, base) => {
    const nav = html.match(/<nav [^>]*id="proNav"[^>]*>([\s\S]*?)<\/nav>/)[1];
    return [...nav.matchAll(/href="([^"]+)"[^>]*>([^<]+)<\/a>/g)]
      .map(([, href, text]) => [new URL(href, base).href, text]);
  };
  assert.deepEqual(links(teachers, 'https://vizancia.com/teachers/'), links(home, 'https://vizancia.com/'));
  assert.match(teachers, /href="\/teachers\/" aria-current="page"/);
});

test('Classroom materials keep Vizancia branding and print identifiers without relying on colour', async () => {
  const teachers = await readFile('teachers/index.html', 'utf8');
  const mark = (await readFile('assets/vizancia-mark.svg')).toString('base64');
  assert.ok(teachers.includes('src="/assets/vizancia-mark.svg"'));
  assert.ok(html.includes('data:image/svg+xml;base64,' + mark));
  assert.match(teachers, /data-for="teacher"[^>]+>Teacher guide <small>T00–T14/);
  assert.match(teachers, /data-for="student"[^>]+>Student handouts <small>S00–S14/);
  assert.match(teachers, /data-for="student"[^>]+>Garden pamphlet <small>Student/);
});
