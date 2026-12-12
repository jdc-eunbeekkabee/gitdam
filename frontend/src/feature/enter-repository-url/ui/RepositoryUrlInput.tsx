import styles from "./RepositoryUrlInput.module.css";

export function RepositoryUrlInput() {
  return (
    <div className={styles.field}>
      <label className={styles.label} htmlFor="repository-url">GitHub 저장소 URL</label>
      <div className={styles.inputBar}>
        <svg className={styles.icon} width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M10 13a5 5 0 0 0 7 .1l3-3a5 5 0 0 0-7.1-7.1l-1.7 1.7" />
          <path d="M14 11a5 5 0 0 0-7-.1l-3 3a5 5 0 0 0 7.1 7.1l1.7-1.7" />
        </svg>
        <input
          className={styles.input}
          id="repository-url"
          name="repositoryUrl"
          type="url"
          placeholder="GitHub 저장소 URL을 입력하세요"
          aria-describedby="repository-url-hint"
          autoCapitalize="none"
          autoCorrect="off"
          spellCheck={false}
        />
      </div>
      <p className={styles.hint} id="repository-url-hint">
        저장소의 커밋 기록을 한 편의 전래동화로 만들어 드려요.
      </p>
    </div>
  );
}
