// node --test tests/webmcp.test.js
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const source = readFileSync(
  new URL('../src/sites_conformes_ia/static/sites_conformes_ia/webmcp.js', import.meta.url),
  'utf8',
);

// Runs the browser script against a fake page and returns its tools by name.
const load = async (fetched, llmsUrl = '/llms.txt') => {
  const tools = {};
  const document = {
    modelContext: { registerTool: async (tool) => void (tools[tool.name] = tool) },
    currentScript: { dataset: { searchUrl: '/recherche/', llmsUrl } },
  };
  const location = new URL('https://site.test/conseils/');
  const fetch = async (url, options) => {
    fetched.push([String(url), options.headers.Accept]);
    return { ok: true, text: async () => '# Markdown' };
  };
  new Function('document', 'location', 'fetch', source)(document, location, fetch);
  await new Promise(setImmediate);
  return tools;
};

test('does nothing without WebMCP', () => {
  new Function('document', source)({});
});

test('tools fetch Markdown from this site only', async () => {
  const fetched = [];
  const tools = await load(fetched);

  assert.deepEqual(Object.keys(tools), ['search_site', 'read_page', 'list_pages']);
  assert.equal(await tools.search_site.execute({ query: 'forte chaleur' }), '# Markdown');
  await tools.read_page.execute({});
  await tools.list_pages.execute({});
  assert.deepEqual(fetched, [
    ['https://site.test/recherche/?q=forte%20chaleur', 'text/markdown'],
    ['https://site.test/conseils/', 'text/markdown'],
    ['https://site.test/llms.txt', 'text/markdown'],
  ]);
  await assert.rejects(tools.read_page.execute({ url: 'https://elsewhere.test/' }), /Not a page/);
});

test('no list_pages tool without llms.txt', async () => {
  assert.deepEqual(Object.keys(await load([], null)), ['search_site', 'read_page']);
});
