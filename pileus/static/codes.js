// Browsers keep the address of what was downloaded: this one does not hold the codes.
for (const link of document.querySelectorAll('a[download][href^="data:"]')) {
  const [type, text] = link.href.slice("data:".length).split(",");
  link.href = URL.createObjectURL(new Blob([decodeURIComponent(text)], { type }));
}
