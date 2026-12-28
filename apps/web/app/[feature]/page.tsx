import Link from "next/link";
const features:Record<string,{title:string;description:string;icon:string}> = {
 workspace:{title:"AI Workspace",description:"A unified place to chat with models, work with files and keep useful outputs close.",icon:"✳"},
 projects:{title:"Projects",description:"Organise conversations, files, instructions and work around a shared context.",icon:"▦"},
 agents:{title:"Agent Hub",description:"Create specialised agents, give them tools and knowledge, and publish them with clear permissions.",icon:"◇"},
 teams:{title:"Agent Teams",description:"Coordinate multiple agents around a shared goal with delegation and structured collaboration.",icon:"◎"},
 workflows:{title:"Workflow Studio",description:"Design repeatable, multi-step workflows that connect models, agents and external systems.",icon:"⌘"},
 models:{title:"Model Hub",description:"Connect hosted and local models, compare capabilities and manage routing from one place.",icon:"◈"},
 tools:{title:"Tools & Integrations",description:"Connect APIs, MCP servers and the services your agents need to get work done.",icon:"⌁"},
 knowledge:{title:"Knowledge Hub",description:"Bring documents and data together for grounded, permission-aware AI responses.",icon:"▤"},
 evaluations:{title:"Evaluations",description:"Test agents and workflows against datasets, expected outcomes and quality criteria.",icon:"◷"},
 observability:{title:"Observability",description:"Understand model calls, tool activity, latency, cost and platform health.",icon:"⌁"},
 governance:{title:"Governance",description:"Manage roles, policies, approvals, audit history and organisational controls.",icon:"⬡"},
};
export default async function FeaturePage({params}:{params:Promise<{feature:string}>}) {
 const {feature}=await params; const item=features[feature];
 if(!item)return <main className="coming-page"><Link href="/">← Coorgle AI</Link><h1>Page not found</h1></main>;
 return <main className="coming-page"><header><Link className="roadmap-brand" href="/"><span className="brand-mark">c</span> coorgle <i>ai</i></Link><Link href="/roadmap">Product roadmap ↗</Link></header><section><div className="coming-icon">{item.icon}</div><div className="eyebrow">PLATFORM MODULE · COMING SOON</div><h1>{item.title}</h1><p>{item.description}</p><div className="coming-state"><span className="pulse"></span> This module is on the product roadmap</div><Link className="solid-button" href="/roadmap">Explore the roadmap ↗</Link><div className="coming-foot"><Link href="/">← Back to overview</Link><span>Built in the open · Apache 2.0</span></div></section></main>
}
