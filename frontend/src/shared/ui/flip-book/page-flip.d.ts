// Public API used by FlipBook, verified against page-flip 2.0.7 source.
// The package ships no declarations; its source uses non-strict TS settings.
declare module "page-flip" {
  interface Settings {
    width: number;
    height: number;
    size?: "fixed" | "stretch";
    minWidth?: number;
    maxWidth?: number;
    minHeight?: number;
    maxHeight?: number;
    startPage?: number;
    showCover?: boolean;
    usePortrait?: boolean;
    autoSize?: boolean;
    drawShadow?: boolean;
    maxShadowOpacity?: number;
    flippingTime?: number;
    useMouseEvents?: boolean;
    showPageCorners?: boolean;
    mobileScrollSupport?: boolean;
    swipeDistance?: number;
    disableFlipByClick?: boolean;
  }
  interface Events {
    flip: number;
    changeOrientation: "portrait" | "landscape";
    changeState: "user_fold" | "fold_corner" | "flipping" | "read";
    init: { page: number; mode: "portrait" | "landscape" };
  }
  export class PageFlip {
    constructor(element: HTMLElement, settings: Settings);
    on<T extends keyof Events>(name: T, callback: (event: { data: Events[T]; object: PageFlip }) => void): PageFlip;
    loadFromHTML(items: HTMLElement[]): void;
    getOrientation(): "portrait" | "landscape";
    getCurrentPageIndex(): number;
    getRender(): { update(): void };
    flipNext(corner?: "top" | "bottom"): void;
    flipPrev(corner?: "top" | "bottom"): void;
    turnToNextPage(): void;
    turnToPrevPage(): void;
    turnToPage(index: number): void;
    destroy(): void;
  }
}
