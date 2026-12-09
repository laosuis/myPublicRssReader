(() => {
  const config = window.READING_PAGE_CONFIG || {};
  const articleUrl = (url) => config.urlTransform === 'wechat'
    ? url.replace('/blog/more-new-v5.asp', '/blog/readforwx.asp')
    : url;

  const list = document.querySelector('#list');
  const count = document.querySelector('#count');
  const updated = document.querySelector('#updated');

  // The article list is embedded in the HTML, so it remains usable offline.
  // The JSON fetch only refreshes it when served over HTTP(S).
  if (location.protocol !== 'http:' && location.protocol !== 'https:') return;

  function render(entries) {
    const existing = list.querySelectorAll('a.link');
    const currentLinks = Array.from(existing, (link) => link.href);
    const nextLinks = entries.map((entry) => new URL(articleUrl(entry.url), document.baseURI).href);
    if (currentLinks.length === nextLinks.length && currentLinks.every((url, index) => url === nextLinks[index])) return;

    list.replaceChildren();
    count.textContent = `${entries.length} 篇`;
    for (const [index, entry] of entries.entries()) {
      const item = document.createElement('li');
      item.className = 'item';

      const link = document.createElement('a');
      link.className = 'link';
      link.href = articleUrl(entry.url);
      link.target = '_blank';
      link.rel = 'noopener noreferrer';

      const number = document.createElement('span');
      number.className = 'num';
      number.textContent = String(index + 1).padStart(2, '0');

      const title = document.createElement('span');
      title.className = 'title';
      title.textContent = entry.title;

      const date = document.createElement('span');
      date.className = 'date';
      date.textContent = (entry.title.match(/(20\d{6})/) || [])[1] || '';

      link.append(number, title, date);
      item.append(link);
      list.append(item);
    }
  }

  fetch('./links.json')
    .then((response) => {
      if (!response.ok) throw new Error('无法读取文章数据');
      return response.json();
    })
    .then((data) => {
      const entries = data.items || [];
      updated.textContent = `${entries.length} 篇文章 · 更新于 ${new Date(data.updatedAt).toLocaleString('zh-CN')}`;
      render(entries);
    })
    .catch(() => {
      // Keep the embedded list visible if the refresh request is unavailable.
    });
})();
