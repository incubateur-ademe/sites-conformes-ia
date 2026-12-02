// WebMCP (https://webmachinelearning.github.io/webmcp/): read-only tools for
// the agent of the visitor's browser. Does nothing where the API is missing.
(() => {
  const modelContext = document.modelContext;
  if (typeof modelContext?.registerTool !== 'function') return;
  const { searchUrl, llmsUrl } = document.currentScript.dataset;

  const fetchText = async (url) => {
    const target = new URL(url, location.href);
    // The tools read this site only: an agent must not use them to fetch elsewhere.
    if (target.origin !== location.origin) throw new Error(`Not a page of ${location.host}.`);
    const response = await fetch(target, { headers: { Accept: 'text/markdown' } });
    if (!response.ok) throw new Error(`HTTP ${response.status} for ${target}`);
    return response.text();
  };
  const text = { type: 'string' };

  const tools = [
    {
      name: 'search_site',
      description: `Search the pages of ${location.host}.`,
      inputSchema: { type: 'object', properties: { query: text }, required: ['query'] },
      execute: ({ query }) => fetchText(`${searchUrl}?q=${encodeURIComponent(query ?? '')}`),
    },
    {
      name: 'read_page',
      description: `Read a page of ${location.host}. Without a URL, reads the current page.`,
      inputSchema: { type: 'object', properties: { url: text } },
      execute: ({ url } = {}) => fetchText(url || location.href),
    },
    // Only where the site serves its llms.txt (SF_IA_LLMS_TXT).
    llmsUrl && {
      name: 'list_pages',
      description: `List every page of ${location.host}, with its title and description (llms.txt).`,
      inputSchema: { type: 'object', properties: {} },
      execute: () => fetchText(llmsUrl),
    },
  ].filter(Boolean);
  for (const tool of tools) {
    // A refused tool (name taken by another script...) must not break the page.
    Promise.resolve()
      .then(() => modelContext.registerTool({ ...tool, annotations: { readOnlyHint: true } }))
      .catch(console.warn);
  }
})();
