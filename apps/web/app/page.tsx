import Link from "next/link";

const groups = [
  { label: "Workspace", items: [{name:"AI Workspace",href:"/workspace",icon:"✳"},{name:"Projects",href:"/projects",icon:"▦"}] },
  { label: "Build", items: [{name:"Agent Hub",href:"/agents",icon:"◇"},{name:"Agent Teams",href:"/teams",icon:"◎"},{name:"Workflow Studio",href:"/workflows",icon:"⌘"}] },
  { label: "Connect", items: [{name:"Model Hub",href:"/models",icon:"◈"},{name:"Tools & Integrations",href:"/tools",icon:"⌁"},{name:"Knowledge Hub",href:"/knowledge",icon:"▤"}] },
  { label: "Operate", items: [{name:"Evaluations",href:"/evaluations",icon:"◷"},{name:"Observability",href:"/observability",icon:"⌁"},{name:"Governance",href:"/governance",icon:"⬡"}] },
];
const roadmap = [
  { phase:"01", title:"Platform foundation", status:"In progress", desc:"Identity, organisations, workspaces, access control and the core application shell.", progress:65, tags:["Authentication","Multi-tenancy","Navigation"] },
  { phase:"02", title:"AI workspace", status:"Planned", desc:"A focused place to chat with models, manage conversations, work with files and save useful outputs.", progress:0, tags:["Chat","Conversations","Files"] },
  { phase:"03", title:"Models & connections", status:"Planned", desc:"Connect hosted and local models, configure providers and route requests across them.", progress:0, tags:["Model hub","Provider keys","Routing"] },
  { phase:"04", title:"Agents & tools", status:"Planned", desc:"Create reusable agents, connect tools and publish controlled agent endpoints.", progress:0, tags:["Agent builder","MCP","Permissions"] },
  { phase:"05", title:"Workflows & knowledge", status:"Planned", desc:"Compose multi-step automations and ground agents in searchable knowledge.", progress:0, tags:["Workflow studio","RAG","Memory"] },
  { phase:"06", title:"Operate at scale", status:"Planned", desc:"Evaluation, observability, governance, marketplace and deployment profiles.", progress:0, tags:["Evaluation","Audit","Marketplace"] },
];
export default function Home() {
 return <div className="app-shell">
  <aside className="sidebar">
   <Link className="brand" href="/"><span className="brand-mark">c</span><span>coorgle<span className="brand-ai"> ai</span><small>OPEN AGENT PLATFORM</small></span></Link>
   <div className="workspace-switch"><span className="workspace-avatar">W</span><span><b>Workspace</b><small>Personal environment</small></span><span className="chevron">⌄</span></div>
   <Link href="/" className="nav-link active"><span>⌂</span> Overview</Link>
   {groups.map(group=><div className="nav-group" key={group.label}><div className="nav-label">{group.label}</div>{group.items.map(item=><Link className="nav-link" href={item.href} key={item.href}><span>{item.icon}</span>{item.name}<em>SOON</em></Link>)}</div>)}
   <div className="sidebar-bottom"><Link href="/roadmap" className="nav-link roadmap-link"><span>↗</span> Product roadmap</Link><div className="profile"><div className="profile-avatar">C</div><span><b>Coorgle AI</b><small>Community edition</small></span><span className="dots">•••</span></div></div>
  </aside>
  <main className="main-area">
   <header className="topbar"><div className="breadcrumbs">Workspace <span>/</span> Overview</div><div className="top-actions"><span className="status-dot"></span><span>Platform preview</span><a href="https://github.com/CoorgleWebServices/coorgle-ai" target="_blank" rel="noreferrer">GitHub ↗</a><div className="top-avatar">C</div></div></header>
   <div className="content">
    <div className="welcome-row"><div><div className="eyebrow"><span className="pulse"></span> EARLY ACCESS PREVIEW</div><h1>One platform. <span>Connected intelligence.</span></h1><p className="lead">Bring models, agents, tools, workflows and knowledge together. Build what you need, then make it work as one.</p></div><Link className="outline-button" href="/roadmap">Explore roadmap <span>↗</span></Link></div>
    <section className="hero-panel"><div className="hero-copy"><div className="hero-kicker">THE OPEN PLATFORM FOR CONNECTED AI AGENTS</div><h2>Your AI ecosystem,<br/>working together.</h2><p>Coorgle AI is being built as an open, modular foundation for teams and developers to connect the intelligence they already use.</p><Link href="/roadmap" className="hero-link">See what we're building <span>→</span></Link></div><div className="orbit-visual"><div className="orbit orbit-one"></div><div className="orbit orbit-two"></div><div className="orbit orbit-three"></div><div className="core-node">co<span>ai</span></div><div className="orbit-node node-a">◈<small>MODELS</small></div><div className="orbit-node node-b">◇<small>AGENTS</small></div><div className="orbit-node node-c">⌘<small>TOOLS</small></div><div className="orbit-node node-d">▤<small>KNOWLEDGE</small></div></div></section>
    <div className="section-heading"><div><div className="eyebrow">YOUR CONTROL CENTRE</div><h2>Explore the platform</h2><p>The product is taking shape. Preview the areas planned for the platform.</p></div><span className="muted-count">10 MODULES</span></div>
    <div className="module-grid">{groups.flatMap(g=>g.items).map((item,i)=><Link href={item.href} className="module-card" key={item.href}><div className="module-icon">{item.icon}</div><div className="module-title">{item.name}</div><p>{["A unified space for model conversations and AI-assisted work.","Organise work, context and outputs by project.","Create, configure and publish specialised AI agents.","Coordinate agents with shared goals and responsibilities.","Design visual automations that connect tools and agents.","Connect hosted and local models in one place.","Give agents secure access to the tools they need.","Build searchable knowledge collections for grounded answers.","Measure quality and catch regressions before release.","Understand activity, performance, cost and system health."][i]}</p><div className="module-footer"><span>Coming soon</span><span>↗</span></div></Link>)}</div>
    <section className="bottom-banner"><div><div className="eyebrow">BUILT IN THE OPEN</div><h3>Follow the build. Help shape the platform.</h3><p>Coorgle AI is open source. Explore the code, track progress and contribute ideas.</p></div><div className="banner-actions"><Link href="/roadmap" className="outline-button">View roadmap ↗</Link><a className="solid-button" href="https://github.com/CoorgleWebServices/coorgle-ai" target="_blank" rel="noreferrer">Explore GitHub ↗</a></div></section>
    <footer><span>© 2026 Coorgle AI</span><span>Open source · Apache 2.0</span><Link href="/roadmap">Roadmap</Link></footer>
   </div>
  </main>
 </div>
}
