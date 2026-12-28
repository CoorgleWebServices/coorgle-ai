import Link from "next/link";
import styles from "./workspace.module.css";

const suggestions = [
  { label: "Think through an idea", prompt: "Help me turn a rough idea into a clear plan with practical next steps." },
  { label: "Write something", prompt: "Help me draft a concise, thoughtful first version of a document." },
  { label: "Understand a topic", prompt: "Explain a complex topic clearly, then test my understanding." },
  { label: "Work with data", prompt: "Help me identify patterns and useful questions in a dataset." },
];

export default function WorkspacePage() {
  return <div className={styles["workspace-page"]}>
    <aside className={styles["workspace-rail"]}>
      <div className={styles["workspace-rail-head"]}><Link href="/">coorgle <span>ai</span></Link><span>✳</span></div>
      <button className={styles["workspace-new"]} type="button" disabled>＋　New conversation</button>
      <div className={styles["workspace-section-label"]}>WORKSPACE</div>
      <nav className={styles["workspace-history"]}>
        <Link className={styles.current} href="/workspace">New conversation</Link>
        <Link href="/projects">Projects</Link>
        <Link href="/models">Model connections</Link>
      </nav>
      <div className={styles["workspace-rail-foot"]}>Your conversations will appear here once chat history is connected.<br/><br/><Link href="/roadmap">View product roadmap ↗</Link></div>
    </aside>
    <main className={styles["workspace-main"]}>
      <header className={styles["workspace-top"]}>
        <div className={styles["workspace-crumb"]}><Link href="/">Workspace</Link><span>/</span>AI Workspace</div>
        <button className={styles["workspace-model"]} type="button" disabled>Model selection · Coming next</button>
      </header>
      <section className={styles["workspace-body"]}>
        <div className={styles["workspace-welcome"]}>
          <div className={styles["workspace-symbol"]}>✳</div>
          <div className="eyebrow">YOUR AI WORKSPACE</div>
          <h1>What would you like to <span>work on?</span></h1>
          <p>A focused space for conversations, ideas and useful work. Bring your own model connections and keep your work organised.</p>
        </div>
        <div className={styles["workspace-prompts"]}>
          {suggestions.map(item=><div className={styles["workspace-prompt"]} key={item.label}><small>{item.label}</small>{item.prompt}</div>)}
        </div>
        <div className={styles["workspace-composer"]}>
          <textarea aria-label="Message composer preview" placeholder="Message Coorgle AI… (chat will be enabled in the next milestone)" disabled />
          <div className={styles["workspace-composer-foot"]}><span>Model, files and conversation controls are being built.</span><button className={styles["workspace-send"]} type="button" disabled>Send ↗</button></div>
        </div>
        <p className={styles["workspace-notice"]}>Preview interface · No message is sent or stored yet. Streaming chat, history and model selection are part of the next implementation step.</p>
      </section>
      <footer className={styles["workspace-bottom"]}><span>Coorgle AI · Open agent platform</span><span>Built in the open · Apache 2.0</span></footer>
    </main>
  </div>;
}