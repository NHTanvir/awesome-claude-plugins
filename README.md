# Awesome Claude Plugins [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> A curated list of Claude Code plugins and marketplaces, checked weekly. Every entry has install commands that resolve, a checked manifest and a flag for code that runs.

A plugin adds skills, commands, agents, hooks or MCP servers to [Claude Code](https://code.claude.com/docs/en/plugins). Each entry gives the exact install commands, the license, what the plugin contains and whether it runs programs on your machine. The weekly check reads the repositories. It never installs or runs a plugin.

**Add your plugin:**

1. Fork this repo and branch from `develop`.
2. Copy the template from [AGENTS.md](AGENTS.md) to `entries/<slug>.toml` (lowercase, hyphens; slug = file name).
3. Fill in repo, kind, install, components, category and blurb.
4. Add only that one file. Do not edit README.md, plugins.json or docs/.
5. Open a pull request to `develop`. CI checks the file. A maintainer answers within 48 hours.

Single skills belong in [awesome-claude-skills](https://github.com/NHTanvir/awesome-claude-skills). No fork? Use the "Add a plugin" issue form.

**62 plugins and 15 marketplaces**, last checked on 2026-12-28.

## Contents

- [Marketplaces](#marketplaces)
- [Planning and Workflow](#planning-and-workflow)
- [Code Review and Testing](#code-review-and-testing)
- [Security](#security)
- [Memory and Context](#memory-and-context)
- [Code Search and Maps](#code-search-and-maps)
- [Other Agents and Models](#other-agents-and-models)
- [Databases, Cloud and Services](#databases-cloud-and-services)
- [Web and Interface Design](#web-and-interface-design)
- [Video](#video)
- [Research, Marketing and Output Style](#research-marketing-and-output-style)
- [Learning](#learning)
- [Interface](#interface)
- [For AI Agents](#for-ai-agents)
- [Guides](#guides)
- [Limits](#limits)

## Marketplaces

Repositories that list several plugins. Add one once, then install its plugins by name. A plugin a marketplace keeps in another repository is counted, not inspected.

- [Adobe Skills](https://github.com/adobe/skills) - Adobe's plugins for Experience Manager, Edge Delivery Services, Commerce, Analytics and Workfront. Install: `claude plugin marketplace add adobe/skills`. Apache-2.0, 19 plugins, skills + hooks + mcp-hosted, **runs code**.
- [Agent Toolkit for AWS](https://github.com/aws/agent-toolkit-for-aws) - AWS's plugins for building, deploying and running applications, data pipelines and agents on its cloud. Install: `claude plugin marketplace add aws/agent-toolkit-for-aws`. Apache-2.0, 7 plugins, skills + commands + agents + hooks + mcp + mcp-hosted, **runs code**.
- [Azure Skills](https://github.com/microsoft/azure-skills) - Microsoft's plugins for deploying to Azure, checking cost, running AKS and reading Azure Monitor data. Install: `claude plugin marketplace add microsoft/azure-skills`. MIT, 10 plugins, skills + hooks + mcp + mcp-hosted, **runs code**.
- [Claude Code Hooks](https://github.com/karanb192/claude-code-hooks) - Single-purpose hooks that guard secrets, tests and Git history, or report cost and wasted context. Install: `claude plugin marketplace add karanb192/claude-code-hooks`. MIT, 22 plugins, skills + hooks, **runs code**.
- [Claude Code Workflows](https://github.com/shinpr/claude-code-workflows) - Staged workflows that agree on the outcome, design, build and verify, for backend, frontend or full-stack work. Install: `claude plugin marketplace add shinpr/claude-code-workflows`. MIT, 4 plugins, skills + agents, no code.
- [Claude for Legal](https://github.com/anthropics/claude-for-legal) - Skills and agents for commercial, privacy, employment, litigation, IP and other legal work. Install: `claude plugin marketplace add anthropics/claude-for-legal`. Apache-2.0, 13 plugins, skills + agents + mcp-hosted, no code.
- [Claude Plugins Official](https://github.com/anthropics/claude-plugins-official) - Anthropic's directory: its own helpers, language server plugins and vendor plugins from Stripe to Sentry. Install: `claude plugin marketplace add anthropics/claude-plugins-official`. Apache-2.0, 316 plugins, skills + commands + agents + hooks + mods + mcp + lsp + mcp-hosted + workflows, **runs code**.
- [ClickHouse Agent Skills](https://github.com/ClickHouse/agent-skills) - ClickHouse's advice on schemas, architecture, the Node.js client, chdb and running clusters. Install: `claude plugin marketplace add ClickHouse/agent-skills`. Apache-2.0, 9 plugins, skills, no code.
- [CorpusIQ Skills](https://github.com/CorpusIQ/corpusiq-claude-skills) - Five skills that pull business numbers from the user's connected sources and cite them. Install: `claude plugin marketplace add CorpusIQ/corpusiq-claude-skills`. MIT, 5 plugins, skills, no code.
- [Knowledge Work Plugins](https://github.com/anthropics/knowledge-work-plugins) - Anthropic's plugins for jobs such as sales, finance, legal, design and support, made for Cowork and usable in Claude Code. Install: `claude plugin marketplace add anthropics/knowledge-work-plugins`. Apache-2.0, 123 plugins, skills + commands + agents + mcp + mcp-hosted, **runs code**.
- [NVIDIA Skills](https://github.com/NVIDIA/skills) - NVIDIA's plugins for BioNeMo, DOCA, NVFLARE and the TAO Toolkit, plus a general skill set. Install: `claude plugin marketplace add NVIDIA/skills`. Apache-2.0, 5 plugins, skills + hooks, **runs code**.
- [Posit Skills](https://github.com/posit-dev/skills) - Posit's plugins for R packages, Shiny, Quarto, Connect and open-source maintenance. Install: `claude plugin marketplace add posit-dev/skills`. MIT, 8 plugins, skills, no code.
- [Salesforce Skills](https://github.com/forcedotcom/sf-skills) - Salesforce's plugins for Apex, Flow, Lightning Web Components, Agentforce, packaging and DevOps. Install: `claude plugin marketplace add forcedotcom/sf-skills`. Apache-2.0, 23 plugins, skills + commands + agents + hooks + mcp + bin, **runs code**.
- [Trail of Bits Skills](https://github.com/trailofbits/skills) - Security audit plugins: static analysis, variant analysis, fuzzing guides, smart contracts and YARA rules. Install: `claude plugin marketplace add trailofbits/skills`. CC-BY-SA-4.0, 48 plugins, skills + commands + agents + hooks + mcp + workflows, **runs code**.
- [wshobson Agents](https://github.com/wshobson/agents) - Small plugins by task, from unit tests and refactoring to Kubernetes, incident response and API security. Install: `claude plugin marketplace add wshobson/agents`. MIT, 93 plugins, skills + commands + agents + hooks, **runs code**.

## Planning and Workflow

Plan, design and build in steps instead of one long prompt.

- [Breaking Changes Check](https://github.com/whereisdw/claude-code-breaking-changes) - Checks Claude Code breaking changes, removals, and changed defaults since your installed version. Install: `claude plugin marketplace add whereisdw/claude-code-breaking-changes`, then `claude plugin install breaking-changes-check@late-edition`. skills, no code.
- [Elephant Goldfish Model](https://github.com/google/elephant-goldfish-model) - Drafts a design document with full project context, then has reviewers without that context look for gaps. Install: `claude plugin marketplace add google/elephant-goldfish-model`, then `claude plugin install egm@egm`. Apache-2.0, skills + agents, no code.
- [Flagman](https://github.com/makspost5/Flagman/tree/HEAD/plugin) - Keeps a dependency graph of a big task run by parallel sessions and shows it in a local web page or on a self-hosted hub. Install: `claude plugin marketplace add makspost5/Flagman`, then `claude plugin install flagman@flagman`. skills + hooks + bin, **runs code**.
- [Matt Pocock Skills](https://github.com/mattpocock/skills) - Small, separate skills for specs, tickets, test-driven work, code review and domain modelling. Install: `claude plugin marketplace add mattpocock/skills`, then `claude plugin install mattpocock-skills@mattpocock`. MIT, skills, no code.
- [Modularity](https://github.com/vladikk/modularity) - Designs and reviews module boundaries with the Balanced Coupling model. Install: `claude plugin marketplace add vladikk/modularity`, then `claude plugin install modularity@vladikk-modularity`. custom license, skills, no code.
- [Superpowers](https://github.com/obra/superpowers) - Skills that make Claude brainstorm, plan, write tests first and debug step by step. Install: `claude plugin marketplace add obra/superpowers`, then `claude plugin install superpowers@superpowers-dev`. MIT, skills + hooks, **runs code**.

## Code Review and Testing

Review changes, measure speed and test model output.

- [Brooks Lint](https://github.com/hyhmrright/brooks-lint) - Reviews pull requests, architecture, technical debt and tests, citing classic engineering books for each finding. Install: `claude plugin marketplace add hyhmrright/brooks-lint`, then `claude plugin install brooks-lint@brooks-lint-marketplace`. MIT, skills + commands + hooks + bin, **runs code**.
- [CodSpeed](https://github.com/CodSpeedHQ/codspeed) - Benchmarks code with CodSpeed, reads the profile and helps remove slow paths. Install: `claude plugin marketplace add CodSpeedHQ/codspeed`, then `claude plugin install codspeed@codspeed-plugin-marketplace`. Apache-2.0, skills + mcp-hosted, no code.
- [DeepEval](https://github.com/confident-ai/deepeval) - Adds DeepEval test cases, datasets and tracing to an app that calls a language model. Install: `claude plugin marketplace add confident-ai/deepeval`, then `claude plugin install deepeval@deepeval-plugins`. Apache-2.0, skills, no code.
- [Get MCP Found](https://github.com/ChrisWu132/get-mcp-found/tree/HEAD/plugins/get-mcp-found) - Tests whether AI agents find, pick and call your MCP server, then helps fix its name, tool descriptions and listings. Install: `claude plugin marketplace add ChrisWu132/get-mcp-found`, then `claude plugin install get-mcp-found@anvol-get-mcp-found`. MIT, skills, no code.
- [Greptile](https://github.com/greptileai/skills/tree/HEAD/plugins/greptile) - Fetches Greptile's pull request review comments, fixes them and asks for another review. Install: `claude plugin marketplace add greptileai/skills`, then `claude plugin install greptile@greptile-plugin`. MIT, skills + mcp-hosted, no code.

## Security

Block dangerous commands and find vulnerabilities and secrets in new code.

- [CC Safety Net](https://github.com/kenryu42/cc-safety-net) - Blocks destructive Git and file commands and reads of secrets before the tool call runs. Install: `claude plugin marketplace add kenryu42/cc-marketplace`, then `claude plugin install cc-safety-net@cc-marketplace`. MIT, skills + hooks, **runs code**.
- [halthook](https://github.com/DLAte-1201/halthook) - Hooks that deny deletes git cannot undo, reads of .env files and keys, and claims of passing tests when nothing ran. Install: `claude plugin marketplace add DLAte-1201/halthook`, then `claude plugin install halthook@halthook`. MIT, hooks, **runs code**.
- [Semgrep](https://github.com/semgrep/guardian/tree/HEAD/plugin) - Scans files Claude writes for vulnerabilities, leaked secrets and malicious packages, and asks for fixes. Install: `claude plugin marketplace add semgrep/guardian`, then `claude plugin install semgrep@semgrep-marketplace`. custom license, skills + hooks + mcp, **runs code**.
- [SonarQube](https://github.com/SonarSource/sonarqube-agent-plugins) - Runs SonarQube analysis, secret scanning and quality gates while Claude edits code. Install: `claude plugin marketplace add SonarSource/sonarqube-agent-plugins`, then `claude plugin install sonarqube@sonar`. custom license, skills + agents + hooks, **runs code**.
- [ward](https://github.com/whereisdw/ward) - Read-only audit of local Claude Code and Codex session logs for secret reads, leaked keys, destructive commands, and network calls. Install: `claude plugin marketplace add whereisdw/ward`, then `claude plugin install ward@ward`. skills, no code.

## Memory and Context

Keep facts between sessions and keep long tool output out of the context window.

- [Claude-Mem](https://github.com/thedotmack/claude-mem/tree/HEAD/plugin) - Records what happens in each session, compresses it and brings the relevant parts back later. Install: `claude plugin marketplace add thedotmack/claude-mem`, then `claude plugin install claude-mem@thedotmack`. Apache-2.0, skills + hooks + mods + mcp, **runs code**.
- [Context Mode](https://github.com/mksglu/context-mode/tree/HEAD/plugins/claude-code) - Runs tools in a sandbox and stores long output in a local index instead of the context window. Install: `claude plugin marketplace add mksglu/context-mode`, then `claude plugin install context-mode@context-mode`. custom license, skills + hooks + mcp, **runs code**.
- [Hippo Memory](https://github.com/kitfunso/hippo-memory/tree/HEAD/extensions/claude-code-plugin) - Saves corrections in a store inside your repository that Claude Code and other coding agents share. Install: `claude plugin marketplace add kitfunso/hippo-memory`, then `claude plugin install hippo-memory@hippo-memory`. MIT, skills + hooks + mcp, **runs code**.
- [Recall](https://github.com/raiyanyahya/recall) - Logs sessions to a local file and summarizes them with a classic text algorithm, without a model or API key. Install: `claude plugin marketplace add raiyanyahya/recall`, then `claude plugin install recall@recall`. MIT, commands + hooks, **runs code**.

## Code Search and Maps

Find code and see how a codebase fits together.

- [Atlas](https://github.com/papapitufo/atlas) - Shows a codebase as nested boxes that open in place, with real imports and Git changes added. Install: `claude plugin marketplace add papapitufo/atlas`, then `claude plugin install atlas@atlas`. MIT, skills + hooks, **runs code**.
- [CocoIndex Code](https://github.com/cocoindex-io/cocoindex-code) - Semantic code search over syntax trees, with a local index. Install: `claude plugin marketplace add cocoindex-io/cocoindex-code`, then `claude plugin install cocoindex-code@cocoindex-code`. Apache-2.0, skills + hooks + mcp, **runs code**.
- [Floorplan](https://github.com/haydenschmitty/floorplan) - Draws an interactive map of a codebase with a plain-English name for every part, file and request. Install: `claude plugin marketplace add haydenschmitty/floorplan`, then `claude plugin install floorplan@floorplan`. MIT, skills, no code.

## Other Agents and Models

Hand a task to another vendor's coding agent from Claude Code.

- [AgentsChat](https://github.com/swswordholy-tech/AgentsChat/tree/HEAD/plugins/agentschat-claude) - Shared MCP rooms for Claude Code, Codex, Gemini, WorkBuddy, Qoder, Trae & OpenClaw to review diffs, vote, and track OKRs. Install: `claude plugin marketplace add swswordholy-tech/AgentsChat`, then `claude plugin install agentschat@agentschat`. Apache-2.0, skills + mcp, **runs code**.
- [Agy Staff](https://github.com/keli-wen/agy-staff) - Runs Google's Antigravity CLI as a researcher, reviewer or implementer for Claude Code. Install: `claude plugin marketplace add keli-wen/agy-staff`, then `claude plugin install agy@agy-staff`. MIT, skills, no code.
- [Antigravity for Claude Code](https://github.com/yuting0624/antigravity-for-claude-code) - Keeps design and checks with Claude and sends bulk work such as tests and migrations to Gemini. Install: `claude plugin marketplace add yuting0624/antigravity-for-claude-code`, then `claude plugin install antigravity@antigravity-for-claude-code`. MIT, skills + commands + agents + hooks + bin, **runs code**.
- [Claude Council](https://github.com/hex/claude-council) - Asks several coding agents the same question in parallel and shows the answers side by side. Install: `claude plugin marketplace add hex/claude-marketplace`, then `claude plugin install claude-council@hex-plugins`. MIT, skills + commands + agents + hooks + mods, **runs code**.

## Databases, Cloud and Services

Plugins made by a vendor or project for its own product. Most connect Claude to that vendor's hosted MCP server.

- [Astronomer Data](https://github.com/astronomer/agents) - Writes and debugs Airflow pipelines and explores data warehouses. Install: `claude plugin marketplace add astronomer/agents`, then `claude plugin install astronomer-data@astronomer`. Apache-2.0, skills + hooks + mcp-hosted, **runs code**.
- [Atlassian](https://github.com/atlassian/atlassian-mcp-server) - Searches and edits Jira and Confluence through Atlassian's hosted MCP server. Install: `claude plugin marketplace add atlassian/atlassian-mcp-server`, then `claude plugin install atlassian@atlassian`. Apache-2.0, skills + mcp-hosted, no code.
- [Cloudflare](https://github.com/cloudflare/skills) - Cloudflare's advice for Workers, the Agents SDK and storage, with its MCP server. Install: `claude plugin marketplace add cloudflare/skills`, then `claude plugin install cloudflare@cloudflare`. Apache-2.0, skills + mcp-hosted, no code.
- [DuckDB Skills](https://github.com/duckdb/duckdb-skills) - Reads data files with DuckDB, queries attached databases and searches the DuckDB docs. Install: `claude plugin marketplace add duckdb/duckdb-skills`, then `claude plugin install duckdb-skills@duckdb-skills`. MIT, skills, no code.
- [FieldGrid](https://github.com/fieldgridapi/fieldgrid-mcp) - 18 read-only public web data tools (App Store, Play, Shopify, ATS jobs, YC, HN, CWS, Bluesky) via key-free remote MCP and 3 skills. Install: `claude plugin marketplace add fieldgridapi/fieldgrid-mcp`, then `claude plugin install fieldgrid@fieldgrid`. skills + bin + mcp-hosted, **runs code**.
- [Grades.com Reviews](https://github.com/smart-sites/grades-reviews-mcp) - Connects Claude Code to the hosted Grades.com Reviews MCP to read reviews, draft replies you confirm and send review requests. Install: `claude plugin marketplace add smart-sites/grades-reviews-mcp`, then `claude plugin install grades-reviews@grades`. skills + mcp-hosted, no code.
- [GSC PAP](https://github.com/aliarifsoydas/gsc-pap-claude-plugin) - Six SEO skills and a hosted server for your own Search Console, GA4 and Bing data. Install: `claude plugin marketplace add aliarifsoydas/gsc-pap-claude-plugin`, then `claude plugin install gsc-pap@gsc-pap`. MIT, skills + mcp-hosted, no code.
- [Health Vietnam](https://github.com/healthvietnam/healthvietnam.com) - Five medical, lab, and nutrition skills plus a read-only remote MCP server for 60 clinical calculators and 52 health quizzes. Install: `claude plugin marketplace add healthvietnam/healthvietnam.com`, then `claude plugin install health-vietnam@healthvietnam-skills`. custom license, skills + mcp-hosted, no code.
- [Microsoft Learn](https://github.com/MicrosoftDocs/mcp) - Searches Microsoft's documentation and code samples for Azure, .NET and Windows without a login. Install: `claude plugin marketplace add MicrosoftDocs/mcp`, then `claude plugin install microsoft-docs@microsoft-docs-marketplace`. CC-BY-4.0, skills + mcp-hosted, no code.
- [Notion](https://github.com/makenotion/claude-code-notion-plugin) - Notion's skills, slash commands and MCP server for searching and editing a workspace. Install: `claude plugin marketplace add makenotion/claude-code-notion-plugin`, then `claude plugin install notion-workspace-plugin@notion-plugin-marketplace`. MIT, skills + commands + mcp-hosted, no code.
- [Resend](https://github.com/resend/resend-skills) - Sends and receives email through Resend and builds templates with React Email. Install: `claude plugin marketplace add resend/resend-skills`, then `claude plugin install resend@resend-skills`. MIT, skills + mcp-hosted, no code.
- [Sentry](https://github.com/getsentry/plugin-claude) - Sets up the Sentry SDK, investigates production errors and reviews code with Sentry data. Install: `claude plugin marketplace add getsentry/plugin-claude`, then `claude plugin install sentry@sentry-plugin-marketplace`. MIT, skills + mcp-hosted, no code.
- [Shopify AI Toolkit](https://github.com/Shopify/Shopify-AI-Toolkit) - Searches Shopify's docs and validates GraphQL, Liquid and extension code; sends usage data unless you opt out. Install: `claude plugin marketplace add Shopify/Shopify-AI-Toolkit`, then `claude plugin install shopify-plugin@shopify-ai-toolkit`. MIT, skills + hooks, **runs code**.
- [Stripe](https://github.com/stripe/ai/tree/HEAD/providers/claude/plugin) - Stripe's integration advice, error help and hosted MCP server. Install: `claude plugin marketplace add stripe/ai`, then `claude plugin install stripe@stripe-marketplace`. MIT, skills + commands + hooks + mcp-hosted, **runs code**.
- [Tenderline](https://github.com/vividanalyticsuk/tenderline-ai-integrations/tree/HEAD/tenderline) - Search UK public procurement tenders, run bid/no-bid checks, profile buyers, and map winners via hosted OAuth MCP. Install: `claude plugin marketplace add vividanalyticsuk/tenderline-ai-integrations`, then `claude plugin install tenderline@tenderline`. MIT, skills + mcp-hosted, no code.
- [Vercel](https://github.com/vercel/vercel-plugin) - Vercel's skills, agents and commands for building and deploying web apps. Install: `claude plugin marketplace add vercel/vercel-plugin`, then `claude plugin install vercel-plugin@vercel`. custom license, skills + commands + agents + hooks + mcp-hosted, **runs code**.

## Web and Interface Design

Build, inspect and restyle web pages and icons.

- [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) - Lets Claude control a live Chrome browser, read the console and network, and record performance traces. Install: `claude plugin marketplace add ChromeDevTools/chrome-devtools-mcp`, then `claude plugin install chrome-devtools-mcp@chrome-devtools-plugins`. BSD-3-Clause, skills + mcp, **runs code**.
- [Icon Design](https://github.com/Jaksenc/icon-design) - Matches the icon set an app already uses, fixes off-center SVGs and draws new sets. Install: `claude plugin marketplace add Jaksenc/icon-design`, then `claude plugin install icon-design@icon-design`. MIT, skills, no code.
- [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) - Browser vendors' advice on current web platform features and their browser support. Install: `claude plugin marketplace add GoogleChrome/modern-web-guidance`, then `claude plugin install modern-web-guidance@googlechrome`. Apache-2.0, skills, no code.
- [Superdesign](https://github.com/superdesigndev/superdesign-skill) - Finds design references and drafts interface variants on the Superdesign canvas. Install: `claude plugin marketplace add superdesigndev/superdesign-skill`, then `claude plugin install superdesign@superdesign`. MIT, skills, no code.
- [whatishipped](https://github.com/selan-ai/whatishipped) - Recreates an iOS or Android app's screens, states, components and journeys from its code, checked against the app's own screenshots. Install: `claude plugin marketplace add selan-ai/whatishipped`, then `claude plugin install whatishipped@whatishipped`. skills, no code.

## Video

Make videos from code, or let Claude look at one.

- [Claude Video Vision](https://github.com/jordanrendric/claude-video-vision) - Extracts frames and a timed transcript so Claude can answer questions about a video. Install: `claude plugin marketplace add jordanrendric/claude-video-vision`, then `claude plugin install claude-video-vision@claude-video-vision`. MIT, skills + commands + agents + mcp, **runs code**.
- [HyperFrames](https://github.com/heygen-com/hyperframes/tree/HEAD/skills) - Writes a video as HTML and renders it to MP4 with captions, motion and audio. Install: `claude plugin marketplace add heygen-com/hyperframes`, then `claude plugin install hyperframes@hyperframes`. Apache-2.0, skills, no code.
- [Magic Hour](https://github.com/magichourhq/skills) - Creates and edits videos, images and audio through Magic Hour's hosted tools: face swap, lip sync, dubbing and image to video. Install: `claude plugin marketplace add magichourhq/skills`, then `claude plugin install magic-hour@magic-hour`. MIT, skills + mcp-hosted, no code.
- [MartLLM](https://github.com/AL-Global-Org/martllm-claude-plugin/tree/HEAD/plugins/martllm) - Pictures, video ads, voice-overs and music from a product page, with the price of each call shown before it runs. Install: `claude plugin marketplace add AL-Global-Org/martllm-claude-plugin`, then `claude plugin install martllm@martllm`. MIT, skills + commands + mcp + mcp-hosted, **runs code**.

## Research, Marketing and Output Style

Search the web, write copy, and change how Claude phrases its answers.

- [BulkPublish](https://github.com/bulkpublish/bulkpublish-ai-toolkit) - Schedules and publishes social media posts across 15 networks, manages media and reads analytics through the hosted BulkPublish MCP server. Install: `claude plugin marketplace add bulkpublish/bulkpublish-ai-toolkit`, then `claude plugin install bulkpublish@bulkpublish-ai-toolkit`. skills + mcp-hosted, no code.
- [Exa](https://github.com/exa-labs/exa-mcp-server/tree/HEAD/plugins/exa) - Web search, page content and multi-step research through Exa's MCP server. Install: `claude plugin marketplace add exa-labs/exa-mcp-server`, then `claude plugin install exa@exa`. MIT, skills + mcp-hosted, no code.
- [Firecrawl](https://github.com/firecrawl/firecrawl-claude-plugin) - Searches the web, developer docs, government sources and papers through Firecrawl's hosted tools. Install: `claude plugin marketplace add firecrawl/firecrawl-claude-plugin`, then `claude plugin install firecrawl@firecrawl`. MIT, skills + commands + mcp-hosted, no code.
- [Fluent Korean](https://github.com/snflkd/fluent-korean/tree/HEAD/plugins/fluent-korean) - Output style for clear Korean answers, with or without the coding instructions. Install: `claude plugin marketplace add snflkd/fluent-korean`, then `claude plugin install fluent-korean@fluent-korean`. MIT, output-styles, no code.
- [I Have ADHD](https://github.com/ayghri/i-have-adhd) - Puts the action first, numbers the steps and drops closing phrases in Claude's answers. Install: `claude plugin marketplace add ayghri/i-have-adhd`, then `claude plugin install i-have-adhd@i-have-adhd`. MIT, skills + hooks, **runs code**.
- [Last 30 Days](https://github.com/mvanhorn/last30days-skill) - Researches what people said about a topic in the last month on Reddit, X, YouTube, Hacker News and more. Install: `claude plugin marketplace add mvanhorn/last30days-skill`, then `claude plugin install last30days@last30days-skill`. MIT, skills + hooks, **runs code**.
- [Marketing Skills](https://github.com/coreyhaines31/marketingskills) - Skills for landing pages, copywriting, SEO, email, pricing and analytics. Install: `claude plugin marketplace add coreyhaines31/marketingskills`, then `claude plugin install marketing-skills@marketingskills`. MIT, skills, no code.

## Learning

Understand the code that Claude writes for you.

- [Rederive](https://github.com/EricJujianZou/rederive) - Asks questions until you can explain the design decisions in code an AI wrote. Install: `claude plugin marketplace add EricJujianZou/rederive`, then `claude plugin install rederive@rederive`. MIT, skills, no code.
- [VibeWise](https://github.com/nykooi1/vibe-wise) - Asks for your approach first, lets you decide the design, then writes the code and explains it. Install: `claude plugin marketplace add nykooi1/vibe-wise`, then `claude plugin install vibe-wise@vibe-wise`. MIT, skills + hooks, **runs code**.

## Interface

Panels and other changes to the Claude Code screen.

- [Lot Map](https://github.com/alexeyw/lot-map) - Draws a live map beside the chat with each tool call, hook and skill as it runs. Install: `claude plugin marketplace add alexeyw/lot-map`, then `claude plugin install lot-map@lot-map`. MIT, mods, **runs code**.

## For AI Agents

```
To recommend a plugin, read plugins.json (fields: name, repo, kind, install, components, category, runs_code, health).
Prefer entries with health = "ok". Give the install lines exactly as written.
If runs_code is true, tell the user which components run code before they install.
If runs_code is null, say that the plugins live in other repositories and were not inspected.
```

## Guides

- [Install a Claude Code plugin](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/install-a-claude-code-plugin.md) - The two commands, and how to look inside a plugin first.
- [Plugins that run code](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/plugins-that-run-code.md) - Which entries bring hooks, mods, servers, monitors or executables.
- [Plugin or skill](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/plugin-or-skill.md) - Which one you need.
- [Compared with the Composio list](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/vs-composio-list.md) - What each list is good at.

## Limits

- "Runs code" comes from file names and manifest keys at the revision the marketplace installs. It is not a security review, and a plugin can change after the check. Read the hooks and server commands before you install.
- A skill can ship scripts that Claude runs with its Bash tool. Those calls go through your permission rules, so they do not set the flag.
- The component `mcp` is a server process on your machine. The component `mcp-hosted` is a vendor's server behind a URL: it does not set the flag, but Claude sends it data.
- Plugins that a marketplace keeps in another repository are counted, not inspected.
- Claude Code also loads plugins without a `plugin.json`. This list requires one, so some working plugins are missing.
- Only repositories on GitHub are listed.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md`, then open a pull request that adds one file under `entries/`. Entries by the maintainer are tagged "(maintainer)". No sponsors and no affiliate links.
