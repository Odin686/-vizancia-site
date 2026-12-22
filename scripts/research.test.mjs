import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';

const read = file => readFile(file, 'utf8');
const hub = await read('resources/index.html');
const articles = [...hub.matchAll(/<article [^>]*data-topics="research [^"]*">([\s\S]+?)<\/article>/g)]
  .map(match => match[1].match(/href="([^"]+\.html)"/)[1]);
const sitemap = await read('sitemap.xml');

test('the sample has a keyboard destination and both routes keep a clear next step', async () => {
  const home = await read('index.html');
  assert.match(home, /href="#sample"/);
  assert.match(home, /id="sample" tabindex="-1"/);
  assert.match(home, /id="download" tabindex="-1"/);
  assert.match(home, /id="quizNext" hidden/);
  assert.match(home, /href="resources\/#research"/);
  assert.match(hub, /id="research"/);
  assert.match(hub, /data-resource-filter="research"/);
  assert.match(hub, /href="\/teachers\/">Teach Evidence to Action/);
});

test('five research articles form a complete reading path with cited sources and working exercises', async () => {
  assert.equal(articles.length, 5);
  const paths = new Map();
  for (const article of articles) {
    const html = await read('resources/' + article);
    const url = 'https://vizancia.com/resources/' + article;
    assert.ok(sitemap.includes('<loc>' + url + '</loc>'));
    assert.ok(html.includes('rel="canonical" href="' + url + '"'));
    const data = JSON.parse(html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
    assert.equal(data.mainEntityOfPage, url);
    assert.equal(data['@type'], 'Article');
    assert.match(html, /href="#try"/);
    assert.match(html, /id="try"/);
    assert.ok((html.match(/<details><summary>/g) || []).length >= 2);
    assert.match(html, /href="\/editorial-policy.html"/);
    assert.doesNotMatch(html, /<form|<iframe|data-placement=|<script src="https?:/);
    const refs = new Set([...html.matchAll(/href="#source-(\d+)"/g)].map(m => m[1]));
    const sources = [...html.matchAll(/id="source-(\d+)"><a href="https:\/\//g)].map(m => m[1]);
    assert.ok(refs.size >= 2);
    assert.deepEqual(refs, new Set(sources));
    assert.equal(sources.length, refs.size);
    paths.set(article, html.match(/class="next-read" href="([^"]+)"/)[1]);
  }
  const visited = new Set();
  let next = articles[0];
  while (paths.has(next) && !visited.has(next)) {
    visited.add(next);
    next = paths.get(next);
  }
  assert.equal(visited.size, 5);
  assert.equal(next, articles[0]);
});

test('the Hub and articles link the same downloadable outlook with sourced benchmarks', async () => {
  const name = 'ai-literacy-outlook-2027.pdf';
  const pdf = await readFile('resources/' + name);
  assert.equal(pdf.subarray(0, 5).toString(), '%PDF-');
  for (const file of ['index.html', ...articles]) {
    assert.ok((await read('resources/' + file)).includes('href="' + name + '" download'));
  }
  const forecasts = await read('resources/ai-predictions-2027.html');
  assert.match(forecasts, /Published benchmarks for 2027/);
  assert.match(forecasts, /withdrew those predictions/);
  assert.doesNotMatch(forecasts, /we predict|55%/i);
});

test('every Hub article and worksheet has traceable references matching its structured citations', async () => {
  const files = (await readdir('resources')).filter(name => name.endsWith('.html') && name !== 'index.html');
  assert.ok(files.length >= 15);
  for (const file of files) {
    const html = await read('resources/' + file);
    const meta = JSON.parse(html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
    const links = [...html.matchAll(/<li id="source-(\d+)"><a href="([^"]+)"/g)];
    const cites = new Set([...html.matchAll(/href="#source-(\d+)"/g)].map(m => m[1]));
    assert.ok(links.length >= 2, file);
    assert.deepEqual(links.map(m => m[2].replaceAll('&amp;', '&')), meta.citation, file);
    assert.deepEqual(cites, new Set(links.map(m => m[1])), file);
    assert.equal(links.length, cites.size, file);
    for (const url of meta.citation) assert.equal(new URL(url).protocol, 'https:', file);
    assert.ok(meta.dateModified >= meta.datePublished, file);
    assert.ok(sitemap.includes('https://vizancia.com/resources/' + file + '</loc>'), file);
    assert.match(html, /href="[^"]*editorial-policy.html"/, file);
    assert.match(html, /Vizancia Incorporated/, file);
    const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
    assert.equal(ids.length, new Set(ids).size, file);
    for (const [, id] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(id), file + '#' + id);
  }
});

test('the verification guide uses real, traceable examples and domain-specific sources', async () => {
  const guide = await read('resources/how-to-verify-ai-answers.html');
  assert.match(guide, /www150\.statcan\.gc\.ca/);
  assert.match(guide, /pewresearch\.org/);
  assert.doesNotMatch(guide, /Journal of Youth Technology|Chen and Rivera/);
});
