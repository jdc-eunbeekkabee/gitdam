import type { FlipBookPage } from "./FlipBook";
import { paginateText } from "./paginate-text";
import styles from "./FlipBook.module.css";

export interface BookSize {
  width: number;
  height: number;
}

export function textBookSize(availableWidth: number): BookSize {
  const width = Math.max(1, Math.min(420, Math.floor(availableWidth / (availableWidth < 600 ? 1 : 2))));
  return { width, height: Math.max(360, Math.round(width * 4 / 3)) };
}

export function createTextPage(title: string, text: string) {
  const article = document.createElement("article");
  article.className = styles.textPage;
  const heading = document.createElement("h2");
  heading.textContent = title;
  heading.hidden = !title;
  const body = document.createElement("p");
  body.textContent = text;
  article.append(heading, body);
  return { article, heading, body };
}

export function layoutTextPages(pages: readonly FlipBookPage[], size: BookSize): FlipBookPage[] {
  const probe = document.createElement("div");
  probe.className = `${styles.leaf} ${styles.measure}`;
  probe.style.width = `${size.width}px`;
  probe.style.height = `${size.height}px`;
  probe.setAttribute("aria-hidden", "true");
  const { article, heading, body } = createTextPage("", "");
  probe.appendChild(article);
  document.body.appendChild(probe);

  try {
    return pages.flatMap((page): FlipBookPage[] => {
      if (!("body" in page)) return [page];
      heading.textContent = page.title;
      return paginateText(page.body, (slice, first) => {
        heading.hidden = !first || !page.title;
        body.textContent = slice;
        return article.scrollHeight <= article.clientHeight;
      }).map((body, index) => ({
        title: index === 0 ? page.title : "",
        body,
        density: index === 0 ? page.density : undefined,
      }));
    });
  } finally {
    probe.remove();
  }
}
