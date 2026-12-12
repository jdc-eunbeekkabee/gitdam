import styles from "../page.module.css";

export function FolktaleLandscape() {
  return (
    <svg className={styles.landscape} viewBox="0 0 320 112" fill="none" shapeRendering="crispEdges" role="img" aria-label="보름달 아래 산과 소나무, 초가집이 있는 픽셀 아트 마을">
      {/* A low-resolution, stepped silhouette keeps the illustration pixel-shaped at every size. */}
      <g className={styles.moon}>
      <path fill="var(--art-moon)" d="M244 8h20v4h8v8h4v20h-4v8h-8v4h-20v-4h-8v-8h-4V20h4v-8h8z" />
      <path fill="var(--art-moon-light)" d="M244 12h16v4h8v8h4v12h-8v-4h-8V20h-12z" />
      </g>
      <g className={styles.clouds} fill="var(--art-cloud)" opacity="0.65">
        <path d="M24 20h12v-4h16v4h12v4h8v4H16v-4h8z" />
        <path d="M188 40h12v-4h20v4h12v4h8v4h-60v-4h8z" />
      </g>
      <path fill="var(--art-mountain-far)" d="M0 76h12V64h12V52h12V40h12V28h12V16h12v12h12v12h12v12h12v12h12v12h12v24H0zM160 88V72h12V60h12V48h12V36h12V24h12v12h12v12h12v12h12v12h12v16h12v16H160z" />
      <path fill="var(--art-mountain-near)" d="M0 88h16V76h16V64h16V52h16V40h16v12h16v12h16v12h16v12h16v20H0zM176 96V84h16V72h16V60h16V48h16v12h16v12h16v12h16v12h32v16H176z" />
      <path fill="var(--art-field)" d="M0 100h24v-8h24v-8h32v-8h24v8h24v8h32v8h40v-8h24v-8h32v8h24v8h40v12H0z" />
      <path fill="var(--art-path)" d="M140 84h12v8h12v8h16v4h20v8h-44v-8h-12v-8h-4z" />
      {/* Thatched roof, clay walls and a wooden door. */}
      <path fill="var(--art-house-frame)" d="M100 70h60v32h-60z" />
      <path fill="var(--art-wall)" d="M104 74h52v24h-52z" />
      <path fill="var(--art-thatch)" d="M108 50h40v4h8v4h8v8h8v8H88v-8h8v-8h12z" />
      <path fill="var(--art-thatch-light)" d="M108 50h40v4h8v4h8v4H96v-4h12z" />
      <path fill="var(--art-thatch-shadow)" d="M88 70h84v4H88zM112 62h4v8h-4zM128 58h4v12h-4zM148 62h4v8h-4z" />
      <path fill="var(--art-door)" d="M124 80h12v18h-12zM108 80h8v8h-8zM144 80h8v8h-8z" />
      <path className={styles.windowLight} fill="var(--art-window)" d="M110 82h4v4h-4zM146 82h4v4h-4z" />
      {/* A crooked pine, a fence, and small field flowers. */}
      <path fill="var(--art-trunk)" d="M52 58h8v42h-8zM60 66h12v4H60zM44 76h8v4h-8z" />
      <path fill="var(--art-pine)" d="M40 34h28v4h12v8h8v8H64v8H32v-8H20v-8h12v-8h8zM32 66h16v4h8v8H24v-8h8zM72 54h12v4h12v8H64v-8h8z" />
      <path fill="var(--art-pine-light)" d="M40 34h28v4h12v4H32v-4h8zM24 46h32v4H24zM72 54h12v4H72z" />
      <path fill="var(--art-fence)" d="M184 88h4v16h-4zM200 88h4v16h-4zM216 88h4v16h-4zM180 92h44v4h-44z" />
      <path fill="var(--art-flower)" d="M16 104h4v4h-4zM76 100h4v4h-4zM240 104h4v4h-4zM284 100h4v4h-4z" />
      <path className={styles.birds} fill="var(--art-bird)" d="M120 20h12v4h-12zM132 24h4v4h-4zM136 20h12v4h-12zM168 12h8v4h-8zM176 16h4v4h-4zM180 12h8v4h-8z" />
    </svg>
  );
}
