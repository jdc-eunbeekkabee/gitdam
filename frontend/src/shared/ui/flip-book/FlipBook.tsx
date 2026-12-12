"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import type { PageFlip } from "page-flip";
import styles from "./FlipBook.module.css";

export type FlipBookPage = (
  | { src: string; alt: string }
  | { title: string; body: string }
) & { density?: "hard" | "soft" };

function subscribeMotion(callback: () => void) {
  const query = window.matchMedia("(prefers-reduced-motion: reduce)");
  query.addEventListener("change", callback);
  return () => query.removeEventListener("change", callback);
}

export function FlipBook({ pages }: { pages: readonly FlipBookPage[] }) {
  const mountRef = useRef<HTMLDivElement>(null);
  const engine = useRef<PageFlip | null>(null);
  const currentRef = useRef(0);
  const [page, setPage] = useState(0);
  const [orientation, setOrientation] = useState("landscape");
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [busy, setBusy] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const reducedMotion = useSyncExternalStore(subscribeMotion, () => window.matchMedia("(prefers-reduced-motion: reduce)").matches, () => false);
  const hasText = pages.some((page) => "body" in page);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount || pages.length === 0) return;
    let disposed = false;
    let expired = false;
    let instance: PageFlip | undefined;
    const pendingImages: HTMLImageElement[] = [];
    let resizeObserver: ResizeObserver | undefined;
    const loadTimeout = window.setTimeout(() => {
      if (!disposed && !instance) { expired = true; setStatus("error"); }
    }, 20_000);

    async function initialize(mount: HTMLDivElement) {
      try {
        const [{ PageFlip }, content] = await Promise.all([
          import("page-flip"),
          Promise.all(pages.map((page) => {
            if ("body" in page) {
              const article = document.createElement("article");
              article.className = styles.textPage;
              article.tabIndex = 0;
              const heading = document.createElement("h2");
              heading.textContent = page.title;
              const body = document.createElement("p");
              body.textContent = page.body;
              article.append(heading, body);
              return article;
            }

            return new Promise<HTMLImageElement>((resolve, reject) => {
              const image = new window.Image();
              pendingImages.push(image);
              image.onload = () => resolve(image);
              image.onerror = () => reject(new Error("Page image unavailable"));
              image.alt = page.alt;
              image.draggable = false;
              image.src = page.src;
            });
          })),
        ]);
        if (disposed || expired) return;
        // Only this imperative child belongs to PageFlip. React owns the outer mount.
        const book = document.createElement("div");
        book.className = styles.book;
        mount.appendChild(book);
        const leaves = content.map((element, index) => {
          const leaf = document.createElement("div");
          leaf.className = styles.leaf;
          leaf.dataset.density = pages[index].density ?? "soft";
          leaf.appendChild(element);
          book.appendChild(leaf);
          return leaf;
        });
        instance = new PageFlip(book, {
          width: 420, height: 560, size: "stretch",
          minWidth: 240, maxWidth: 460, minHeight: 320, maxHeight: 614,
          startPage: Math.min(currentRef.current, pages.length - 1),
          showCover: pages[0].density === "hard", usePortrait: true,
          autoSize: true, drawShadow: !reducedMotion, maxShadowOpacity: 0.38,
          flippingTime: 1100, useMouseEvents: !reducedMotion && !hasText,
          showPageCorners: !reducedMotion && !hasText, mobileScrollSupport: true,
          swipeDistance: 25, disableFlipByClick: false,
        });
        engine.current = instance;
        instance.on("flip", (event) => {
          const index = Number(event.data);
          currentRef.current = index;
          setPage(index);
        });
        instance.on("changeOrientation", (event) => setOrientation(String(event.data)));
        instance.on("changeState", (event) => setBusy(event.data === "flipping" || event.data === "user_fold"));
        instance.on("init", () => {
          if (disposed || !instance) return;
          setOrientation(instance.getOrientation());
          setPage(instance.getCurrentPageIndex());
          setStatus("ready");
          setBusy(false);
        });
        instance.loadFromHTML(leaves);
        resizeObserver = new ResizeObserver(() => instance?.getRender().update());
        resizeObserver.observe(mount);
      } catch {
        if (!disposed) setStatus("error");
      } finally {
        window.clearTimeout(loadTimeout);
      }
    }
    void initialize(mount);
    return () => {
      disposed = true;
      clearTimeout(loadTimeout);
      resizeObserver?.disconnect();
      pendingImages.forEach((image) => { image.onload = null; image.onerror = null; });
      instance?.destroy();
      engine.current = null;
      mount.replaceChildren();
    };
  }, [pages, reducedMotion, hasText, attempt]);

  const hasCover = pages[0]?.density === "hard";
  const endPage = orientation === "landscape" && !(hasCover && page === 0) && page < pages.length - 1 ? Math.min(page + 1, pages.length - 1) : page;
  const atStart = page === 0;
  const atEnd = endPage >= pages.length - 1;
  function turn(direction: "next" | "previous") {
    const book = engine.current;
    if (!book || busy || status !== "ready" || (direction === "next" ? atEnd : atStart)) return;
    if (reducedMotion) {
      if (direction === "next") book.turnToNextPage();
      else book.turnToPrevPage();
    } else {
      if (direction === "next") book.flipNext("bottom");
      else book.flipPrev("bottom");
    }
  }

  return (
    <section className={styles.viewer} aria-label="동화책" tabIndex={0} onKeyDown={(event) => {
      if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
        event.preventDefault();
        turn(event.key === "ArrowRight" ? "next" : "previous");
      }
    }}>
      <div className={styles.stage}>
        <div className={styles.mount} data-cover={hasCover && orientation === "landscape" ? (atStart ? "front" : atEnd ? "back" : undefined) : undefined} ref={mountRef} aria-hidden={hasText ? undefined : true} />
        {status === "loading" && <p className={styles.message} role="status">책장을 준비하고 있어요…</p>}
        {status === "error" && <div className={styles.message} role="alert"><p>책장을 불러오지 못했어요.</p><button onClick={() => { setStatus("loading"); setAttempt((value) => value + 1); }}>다시 불러오기</button></div>}
      </div>
      <nav className={styles.controls} aria-label="책장 넘기기">
        <button className={styles.arrow} disabled={atStart || busy || status !== "ready"} onClick={() => turn("previous")} aria-label="이전 페이지">←</button>
        <div className={styles.pageInfo} role="status" aria-live="polite">
          <span>{hasCover && atStart ? "표지" : atEnd ? "마지막 장" : endPage === page ? `${page + (hasCover ? 0 : 1)}` : `${page + (hasCover ? 0 : 1)} — ${endPage + (hasCover ? 0 : 1)}`}</span>
          <span className={styles.count}>{page + 1}{endPage !== page ? `–${endPage + 1}` : ""} / {pages.length}</span>
        </div>
        <button className={styles.arrow} disabled={atEnd || busy || status !== "ready"} onClick={() => turn("next")} aria-label="다음 페이지">→</button>
      </nav>
      <p className={styles.hint}>{hasText || reducedMotion ? "좌우 버튼 또는 방향키로 책장을 넘겨보세요." : "모서리를 잡아 천천히 넘겨보세요. 클릭 · 드래그 · 방향키로도 읽을 수 있어요."}</p>
      <div className={styles.dots} aria-hidden="true">{pages.map((_, index) => <span key={index} data-active={index >= page && index <= endPage} />)}</div>
      {!hasText && <p className={styles.srOnly}>{pages.slice(page, endPage + 1).map((asset) => "alt" in asset ? asset.alt : "").join(" ")}</p>}
      {atEnd && <button className={styles.restart} onClick={() => { engine.current?.turnToPage(0); }}>처음부터 다시 읽기 ↺</button>}
    </section>
  );
}
