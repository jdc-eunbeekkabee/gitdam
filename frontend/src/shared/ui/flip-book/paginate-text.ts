const graphemes = new Intl.Segmenter("ko", { granularity: "grapheme" });

/** Each returned page is a disjoint slice of the original chapter. */
export function paginateText(body: string, fits: (slice: string, first: boolean) => boolean): string[] {
  const offsets = Array.from(graphemes.segment(body), ({ index }) => index);
  offsets.push(body.length);
  const pages: string[] = [];
  const end = offsets.length - 1;
  let start = 0;

  while (start < end) {
    const first = pages.length === 0;
    const slice = (from: number, to: number) => body.slice(offsets[from], offsets[to]);
    let low = start + 1;
    let high = Math.min(end, start + 128);
    while (high < end && fits(slice(start, high), first)) {
      low = high;
      high = Math.min(end, start + (high - start) * 2);
    }
    while (low < high) {
      const middle = Math.ceil((low + high) / 2);
      if (fits(slice(start, middle), first)) low = middle;
      else high = middle - 1;
    }

    // Prefer a nearby word boundary. Long words and Korean without spaces
    // can still break safely between graphemes.
    let next = low;
    if (low < end) {
      for (let edge = low; edge > Math.max(start, low - 20); edge--) {
        if (/\s/u.test(slice(edge - 1, edge))) {
          next = edge;
          break;
        }
      }
    }
    pages.push(slice(start, next));
    start = next;
  }
  return pages;
}
