Included here is a NotebookLM pod i prompted from Claude asking for prep material. The prompt I sent to NotebookLM was: [CCA_Foundations_NotebookLM_Source.md] (https://github.com/user-attachments/files/27069658/CCA_Foundations_NotebookLM_Source.md)

The 40 minute pod it produced is: https://notebooklm.google.com/notebook/c74472a6-d230-4b75-95b7-2423d5ac27bb/artifact/dd0e8578-1fc4-4aef-90cf-228f89584743?utm_source=nlm_web_share&utm_medium=google_oo&utm_campaign=art_share_2&utm_content=&utm_smc=nlm_web_share_google_oo_art_share_2_.

Below is the copy (Claude generated) is sent.

**Instructions for NotebookLM**: Generate a long-form (~2 hour) Audio Overview in the style of a technical deep-dive between two hosts preparing a working engineer for the Claude Certified Architect — Foundations (CCA-F) exam. The listener is an experienced developer who already builds agentic systems in production and wants the conceptual spine of Anthropic's official Academy curriculum plus exam-anchored judgment calls. Go long. Go deep on trade-offs. Call out the traps. Prefer concrete examples over abstract summaries. Avoid filler. Treat the five exam domains as the organizing principle and map each Academy course into the domains it feeds.

---

## PART 0 — The Exam in One Page

The Claude Certified Architect — Foundations (CCA-F) launched March 12, 2026 as Anthropic's first official technical certification. It is a proctored, scenario-based, 60-question exam delivered in 120 minutes, rated at roughly "301 level," and targeted at solution architects with at least six months of hands-on experience building production systems with Claude Code, the Claude Agent SDK, the Claude API, and the Model Context Protocol (MCP). It is currently gated behind Claude Partner Network membership, which organizations can join for free.

The exam does not test recall of API parameter names or whether you can write a clever prompt. It tests architectural judgment. Questions are anchored to six production scenarios — customer support resolution agent, code generation with Claude Code, multi-agent research system, developer productivity with Claude, Claude Code for CI/CD, and structured data extraction — and any given exam randomly selects four of the six. The wrong answers are designed to be plausible; they are the exact architectural mistakes engineers reach for before they have felt the production consequences.

Five competency domains are weighted as follows. Domain 1, Agentic Architecture and Orchestration, is 27 percent and the heaviest. Domain 2, Tool Design and MCP Integration, is 18 percent. Domain 3, Claude Code Configuration and Workflows, is 20 percent. Domain 4, Prompt Engineering and Structured Output, is 20 percent. Domain 5, Context Management and Reliability, is 15 percent. More than half the exam — Domains 1 and 3 combined — is concentrated on agentic loops and Claude Code configuration. That is where the hosts should spend the most airtime.

The official preparation path is Anthropic Academy, launched March 2, 2026 on Skilljar with thirteen free self-paced courses. The five that matter most for this exam are Claude 101, Building with the Claude API, Claude Code in Action, Introduction to Model Context Protocol, and MCP Advanced Topics. Introduction to Agent Skills and the Subagents course are also directly exam-relevant. AI Fluency: Framework and Foundations gives mental scaffolding but is not technical. The Bedrock and Vertex AI courses are platform-specific and not directly tested.

---

## PART 1 — Anthropic Academy, Course by Course

### Course 1: Claude 101

Claude 101 is the opening course. It is designed for anyone — technical or not — encountering Claude seriously for the first time. It covers the core product surface: conversations, projects, artifacts, file uploads, research mode, connectors, and skills from the consumer angle. For a working engineer this course is mostly a vocabulary exercise; you learn the names Anthropic uses for the concepts you already know. But the exam cares about names. Knowing that "projects" refers to persistent conversational context with reusable instructions, that "artifacts" are the standalone-renderable outputs, and that "skills" are reusable markdown instructions Claude auto-applies to matching tasks — all of this is table stakes for the rest of the curriculum.

The deeper lesson in Claude 101 — the one worth holding on to — is the separation Anthropic draws between using Claude and building with Claude. The consumer surface is where most people stop. The architect exam exists precisely to certify the builders who go past it. When the Claude 101 course talks about projects and artifacts, the architect should be translating those ideas into their API and SDK equivalents: a project is essentially a persistent system prompt plus a bounded file context; an artifact is a structured-output contract; a skill is a markdown instruction set that a runtime harness can load on demand. Keep that translation layer in mind for the rest of the courses.

### Course 2: AI Fluency — Framework and Foundations

This is the "4D Framework" course: Delegation, Description, Discernment, and Diligence. It is a non-technical mental model for deciding what to hand to AI, how to specify the handoff, how to evaluate the result, and how to take responsibility for it. Why does this matter on an architect exam? Because the exam's wrong-answer traps are almost always failures of one of these four. A question that looks like "which orchestration pattern should you use?" is often really asking "have you delegated correctly — did you give the subagent the right scope, the right description, the right validation surface, and the right accountability?"

The Delegation dimension maps directly onto task decomposition and hub-and-spoke architecture decisions in Domain 1. Description maps onto tool interface design and MCP tool descriptions in Domain 2 — a recurring exam theme is that tool descriptions are the primary selection mechanism the model uses to pick a tool, and vague descriptions cause routing failures. Discernment maps onto validation loops, JSON schema enforcement, and structured output in Domain 4. Diligence maps onto context management, error propagation, and human review escalation in Domain 5. Treat the 4Ds as a mnemonic for the exam itself.

### Course 3: Introduction to Agent Skills

Skills are reusable markdown instructions that Claude automatically applies to matching tasks. A skill lives in a directory, has a frontmatter block declaring its name, description, and triggering conditions, and contains a markdown body with instructions, examples, and references to other files. Claude inspects skill metadata, decides which skill applies to the current task, and loads it on demand. Skills are the mechanism by which a Claude Code installation becomes specialized without bloating the base system prompt.

Key exam points from this course. First, skill frontmatter supports a `context: fork` option, which causes the skill to execute in an isolated sub-agent rather than in the main session. This is the answer to "how do I prevent verbose tool output from polluting my main context" questions. Second, skills are discovered hierarchically — global skills, project skills, and user skills — and the hierarchy resolution follows the same logic as CLAUDE.md. Third, skills are markdown, not code. The instructions are interpreted by Claude at runtime; they are not executed deterministically. If you need a deterministic guarantee, you want a hook, not a skill. This distinction — probabilistic prompt guidance versus deterministic hook enforcement — is one of the highest-value mental models for the exam.

A skill's description field is its primary selection mechanism. If your skill description is vague, Claude will fail to load it when it should, or load it when it should not. The course walks through writing descriptions that are specific about triggers, inputs, and expected outputs. This directly parallels the MCP tool description guidance in Domain 2 — same concept, different surface.

### Course 4: Building with the Claude API

This is the flagship course. Eighty-four lectures, more than eight hours of video, ten quizzes. It is the single largest source of exam-relevant material in the Academy. The course covers authentication and configuration, system prompts, temperature, streaming, prompt engineering and evaluation workflows, tool use and function calling, retrieval-augmented generation, prompt caching, extended thinking, the Message Batches API, structured output via tool_use, multi-turn conversations, and agentic patterns including parallelization, chaining, and routing. It also covers Claude Code and Computer Use as deployment targets.

Let us walk through the pieces that matter most for the exam.

**Authentication and configuration.** API keys, request format, headers, the anthropic-version header, and the anthropic-beta header for opt-in features. The exam will not quiz you on header syntax but will expect you to know that beta features are opt-in and that production systems should pin to explicit API versions rather than riding the default.

**System prompts, temperature, and streaming.** Temperature is the stochasticity knob; for production extraction tasks you generally want it low or zero. Streaming is for perceived latency and for processing tokens as they arrive, not for throughput. System prompts are the most privileged instructions in the context; everything else is a user or assistant turn. Multi-turn conversations are stateless on the server — you resend the full message history each turn, which has direct cost and latency implications and is the root cause of most context-bloat questions on the exam.

**Stop reasons.** Know the values. `end_turn` means the model finished normally. `max_tokens` means the model hit the output cap. `stop_sequence` means a configured stop sequence was matched. `tool_use` means the model is requesting a tool call and is waiting for the result before continuing. `pause_turn` is used in extended thinking flows. On the exam, wrong-answer traps will conflate `max_tokens` with `end_turn`, or will assume `tool_use` is a terminal state when it is actually a handoff. Memorize the values.

**Tool use and function calling.** Tools are declared in the request with a name, a description, and a JSON Schema input definition. The model decides whether to invoke a tool based on the user message and the tool descriptions. The `tool_choice` parameter controls how the model decides: `auto` lets the model choose freely, `any` forces it to choose some tool, `tool` forces a specific named tool, and `none` disables tools. On the exam, tool_choice comes up in questions about forcing structured output, where you set tool_choice to a schema-defining tool to guarantee the model returns a JSON object matching your schema.

A critical production pattern buried in this section: when you have too many tools, the model degrades. The community exam prep references an 18-tool threshold where model performance noticeably drops, with optimal tool counts around four to five per agent. This is why multi-agent architectures exist — not because agents are inherently better, but because distributing a large tool surface across specialized subagents keeps each agent's effective tool count in the healthy range. This is a Domain 1 and Domain 2 crossover question pattern.

**RAG and prompt caching.** Retrieval-augmented generation is the pattern of fetching relevant context from an external store before calling the model. Prompt caching is the Anthropic-specific optimization that lets you mark large static prefixes of your prompt — system instructions, document context, few-shot examples — as cacheable, so that repeated calls reuse the cached tokens at roughly one-tenth the price. For the exam, the key question is "when does prompt caching help?" Answer: when you have a long shared prefix across many calls. It does not help when every call has a different prefix.

**Extended thinking.** Claude Opus and Sonnet models support extended thinking, where the model generates internal reasoning tokens before its final answer. The reasoning tokens are visible to the model on subsequent turns in the same conversation but are not returned as user-facing output unless you ask. Extended thinking is toggled via a `thinking` parameter with a budget. For the exam, extended thinking comes up in questions about latency-versus-quality trade-offs and about when to use plan-mode style workflows.

**Message Batches API.** Batch processing lets you submit many messages at once and receive responses asynchronously, typically within 24 hours, at roughly half the cost of synchronous API calls. The exam will ask when to use batch versus synchronous. Answer: batch when latency does not matter and you have a large volume of independent calls. Do not batch when you have interactive users waiting or when calls depend on previous results.

**Structured output via tool_use.** Before dedicated structured-output endpoints, the production pattern for guaranteed-schema output was to declare a single tool whose input schema matched your desired output shape, then force tool_choice to that tool. The model is then compelled to emit a tool_use block with arguments matching your schema. This pattern is heavily tested. Know that you design the JSON Schema with `required` fields, `nullable` fields for optional values, and `enum` constraints for categorical values. Know that the model will sometimes still emit invalid output and that you therefore need a validation-retry loop — validate with Pydantic or JSON Schema, and if validation fails, feed the error and the bad output back into a retry prompt.

**Agentic patterns.** The course distinguishes three baseline patterns. Parallelization runs multiple independent calls simultaneously and aggregates the results; use when subtasks do not depend on each other. Chaining runs calls sequentially where each step's output is the next step's input; use for refinement pipelines. Routing examines the input and dispatches to one of several specialized handlers; use when different input types need different processing. These are the building blocks. A multi-agent research system typically combines all three: a router picks which subagents to launch, parallelization runs the subagents concurrently, and chaining synthesizes their outputs into a final report.

### Course 5: Claude Code in Action

Claude Code is Anthropic's command-line agentic coding harness. It reads your codebase, writes code, runs tests, manages Git workflows, and executes tool calls — all from a terminal. This course is the heart of Domain 3, and Domain 3 is the most configuration-heavy of all the exam domains. The rule of thumb: either you know where the files go and what the flags do, or you do not.

**The CLAUDE.md hierarchy.** CLAUDE.md is the persistent context file that Claude Code reads to understand project conventions, architectural rules, testing standards, and naming conventions. The community study guides describe it as the project's "tech lead" — it is where you encode the rules that should never need to be re-explained. The hierarchy is layered: there is a global user-level CLAUDE.md in the home directory, a project-level CLAUDE.md at the repository root, and optionally nested CLAUDE.md files in subdirectories for path-specific rules. Resolution is from most specific to most general. A subdirectory CLAUDE.md overrides the project root for files in its subtree, which in turn overrides the user-level file. On the exam, questions about CLAUDE.md will test whether you know the resolution order and whether you know that path-specific rules with glob patterns can target specific file types within a project. A common trap: assuming CLAUDE.md is a single file at the project root. It is a hierarchy.

**Plan mode versus direct execution.** Claude Code supports a plan mode where Claude generates an execution plan before touching any files, presents it for human review, and only executes on approval. Direct execution runs the work immediately. Plan mode is the right choice for high-risk refactors, for unfamiliar codebases, and for situations where the wrong action is expensive to undo. Direct execution is appropriate for low-risk, well-scoped, easily-reversed work. On the exam, plan mode questions are really about risk management judgment.

**Custom slash commands and skills.** Claude Code lets you define custom slash commands as markdown files in a commands directory. A slash command is a named, parameterized prompt that you can invoke from the chat with a slash prefix — for example, /review-pr or /write-tests. Skills, covered separately in the Agent Skills course, are the more general version: they are auto-triggered rather than user-invoked. The exam distinguishes these: slash commands are explicit and deterministic in their triggering; skills are implicit and the model decides when to load them.

**Hooks.** Hooks are user-defined programs that Claude Code runs at specific lifecycle events. The event surface includes PreToolUse (before a tool is invoked), PostToolUse (after a tool returns), PreRequest, PostRequest, and others. Hooks are shell scripts or executables that receive event context on stdin and can block, modify, or log the event. Hooks are the deterministic enforcement mechanism for Claude Code. If you need to guarantee that a formatter runs after every file edit, you use a PostToolUse hook — you do not rely on a prompt asking Claude to run the formatter. The mental model the exam tests relentlessly: hooks are for deterministic guarantees, prompts are for probabilistic guidance. When the question is "how do I guarantee X always happens," the answer is always a hook.

**MCP server integration in Claude Code.** Claude Code loads MCP servers from configuration files. The project-level config is `.mcp.json` at the repository root and is intended to be committed to version control so the whole team shares the same MCP surface. The user-level config is `~/.claude.json` and is personal and experimental. Environment variable expansion is supported in both, so secrets can be referenced without hardcoding. On the exam, questions about MCP scoping will test whether you know which file is project-level versus user-level and will trap you with answers that put secrets in the project-level file. Shared configs go in `.mcp.json`. Personal and experimental configs go in `~/.claude.json`. Secrets go in environment variables referenced by either.

**The -p flag and CI/CD integration.** Claude Code's CI/CD mode is activated by the `-p` flag (or `--print`), which runs Claude Code non-interactively — it executes the given prompt and prints the result to stdout without opening an interactive session. Combined with `--output-format json` and a JSON schema, this produces structured output suitable for parsing by a CI pipeline. This is how you integrate Claude Code into GitHub Actions or similar pipelines for automated code review, PR comment generation, or test writing. The exam will test the exact flag. Memorize it: `-p` for non-interactive, `--output-format json` for structured output.

**Session state.** Claude Code supports resume (continue an existing session where it left off), fork (branch a session into a new one), and fresh start (new session, no prior context). The trap here is the "stale context problem" — resuming a long session can drag in outdated context that distorts new work. The better pattern for a new task after a long session is often fresh start with a summary injection, where you feed a condensed summary of the prior session as initial context rather than resuming the full history.

**Thinking and planning modes.** Claude Code exposes the extended thinking budget at the harness level, letting you dial how much internal reasoning the model does before acting. The course walks through when to use it. High-complexity refactors benefit. Simple edits do not. Extended thinking costs tokens and time, so it is a deliberate choice.

### Course 6: Introduction to Model Context Protocol (MCP)

MCP is Anthropic's open standard for connecting AI models to external tools and data sources. The common analogy: MCP is like USB-C for AI — a standardized connector so that any MCP-compliant client can talk to any MCP-compliant server. The course teaches you to build both servers and clients in Python.

**The three primitives.** MCP defines three core primitives: tools, resources, and prompts. Tools are callable functions the model can invoke — they take JSON-schema-validated inputs and return results. Resources are read-only data the model can fetch by URI — documents, database query results, API responses. Prompts are parameterized prompt templates the server exposes for clients to invoke. Most production MCP servers focus on tools, but resources and prompts are exam-relevant and frequently overlooked.

**Tool descriptions are the primary selection mechanism.** This is the single most important MCP lesson for the exam. When the model decides which tool to call, it reads tool descriptions and picks the closest match. If your description is vague, the model will misroute. A classic trap scenario from the community study guides: an agent receives "check order #12345 status" and calls get_customer instead of lookup_order because both tool descriptions read "Retrieves [entity] information." The fix is not more training or a better model. The fix is better tool descriptions — specific about what the tool does, what inputs it expects, what it returns, and when to use it over similar tools. Tool descriptions should also mention when NOT to use the tool, which helps the model avoid mis-selection.

**Structured error responses and the isError flag.** MCP tool results can set an `isError` flag on the response. The community guides identify four error categories the exam tests: transient errors (retry is appropriate), validation errors (the input was malformed, do not retry, fix the input), business errors (the operation is semantically invalid — for example, trying to cancel an already-shipped order), and permission errors (the caller lacks authorization). Each category implies a different agent response. Transient errors should be retried with backoff. Validation errors should be reported back with a corrected call. Business errors should be surfaced to the user or triggering system with context. Permission errors should escalate. Designing your MCP tools to emit errors in these categories lets downstream agents behave correctly without hard-coding retry logic for every tool.

**Build-versus-use decision.** Not every integration needs a custom MCP server. The exam will test whether you know when to build and when to use existing tools. Build when the integration is proprietary, when you need to shape the tool surface around your agent's decision-making, or when you need structured error responses that off-the-shelf tools do not provide. Use existing MCP servers for common integrations — GitHub, Google Drive, Slack, Notion — where the community or vendor implementation is already battle-tested.

**MCP scoping recap.** Project-level config in `.mcp.json` shared via version control. User-level config in `~/.claude.json` for personal and experimental servers. Environment variable expansion for secrets. This same content shows up in both the Claude Code course and the MCP course for emphasis.

### Course 7: MCP — Advanced Topics

The advanced MCP course covers production patterns: sampling, notifications, file system access, and transport mechanisms. Sampling is the MCP mechanism by which an MCP server can request that the client perform a model call on its behalf — useful when the server needs LLM reasoning but does not want to embed its own model access. Notifications are server-pushed events the client can subscribe to. File system access covers how MCP servers expose file resources safely. Transport mechanisms include stdio (the default for local servers), Server-Sent Events (SSE) for remote servers, and HTTP-based transports for long-lived remote connections.

For the exam, the highest-value advanced MCP topics are: knowing that sampling exists and what it enables, knowing the difference between stdio and remote transports and when to use each, and knowing that remote MCP servers require authentication that local stdio servers do not. The exam will test you on a scenario where a team wants to share an MCP server across multiple developers — the answer is a remote transport, not a replicated stdio setup.

### Course 8: Subagents in Claude Code

This course is newer and directly exam-relevant for Domain 1. Subagents are specialized Claude instances that the main Claude Code session can delegate to. The delegation is explicit: the main agent calls a subagent with a scoped task, the subagent executes in its own context window, and the subagent returns a result to the main agent. Subagents are used to manage context — they keep the main conversation clean by pushing verbose work into isolated contexts — and to specialize — different subagents can have different system prompts, different tool access, and different model choices.

**The hub-and-spoke pattern.** This is the exam's preferred multi-agent architecture. A central coordinator agent (the hub) maintains the overall plan and synthesizes results. Subagents (the spokes) execute scoped subtasks in isolated contexts. The coordinator never ingests the raw work of the subagents — only their structured summaries. This keeps the coordinator's context window stable over long-running tasks and prevents the "attention dilution" problem where a single agent drowns in its own intermediate output.

**Context isolation and passing.** When a coordinator delegates to a subagent, it passes a scoped task description plus any required context. The subagent does not see the coordinator's full history. When the subagent returns, the coordinator receives a structured result — not the subagent's full context. This is the mechanism by which multi-agent systems prevent context leakage. The exam will test this relentlessly. A wrong answer will propose "share the full conversation history with all subagents for consistency." The right answer is always scoped context passing.

**Error propagation across subagents.** When a subagent fails, the coordinator needs to know why in structured form — not as a blob of logs. The community study guides call this "structured error propagation." The pattern is that subagent errors are wrapped in a standard envelope identifying the subagent, the task it was given, the error category (transient, validation, business, permission — same four categories as MCP), and any remediation hints. The coordinator then decides whether to retry, reroute, surface to human, or fail the overall task.

**Information provenance.** When a coordinator synthesizes results from multiple subagents, it needs to know which finding came from which subagent. Provenance is the metadata that tracks this. Without provenance, you cannot audit a multi-agent system's decisions, and you cannot debug when a subagent's bad finding poisons the synthesis. The exam will test whether you know provenance is a requirement, not a nice-to-have.

### Course 9: AI Fluency — Framework and Foundations (revisited in architect context)

We mentioned this earlier as the 4D framework. It is worth one more pass because the Discernment and Diligence dimensions map directly onto Domain 5, Context Management and Reliability. Discernment is the practice of evaluating model output for quality, accuracy, and suitability before acting on it. For an architect, discernment shows up as validation loops, confidence calibration, and independent-review patterns. Diligence is the practice of taking responsibility for AI-assisted outputs — keeping humans in the loop at the right points, maintaining audit trails, and knowing when to escalate.

The "lost in the middle" effect is a Domain 5 concept worth internalizing. Models reliably process information at the beginning and end of long inputs but tend to omit findings from middle sections. The mitigation is context positioning — put the most important information at the start or end of your prompt — and context pruning, which means actively removing stale or irrelevant content rather than letting it accumulate.

---

## PART 2 — The Five Domains in Depth

### Domain 1: Agentic Architecture and Orchestration (27%)

This is the heaviest domain and the one most tied to production judgment. The exam measures whether you can design agentic loops that do not explode in production, whether you can decompose tasks correctly, whether you know when to use a single agent versus a multi-agent system, and whether you know how to manage session state across long-running work.

**The agentic loop.** At its simplest, an agentic loop is a while-loop that calls the model, checks the stop_reason, executes any requested tool calls, feeds the results back, and continues until the model signals completion. The exam tests the edge cases: what do you do when the model keeps looping without making progress (loop budget), what do you do when a tool call fails (structured error handling), what do you do when the context window fills up (summarization or fork), and what do you do when the model hits max_tokens mid-thought (continuation prompt).

**Task decomposition: fixed versus dynamic.** A fixed pipeline decomposes a task into the same sequence of steps every time — extract, validate, transform, load. A dynamic adaptive decomposition lets the agent decide at each step what to do next based on intermediate results. Fixed pipelines are predictable, debuggable, and efficient for well-understood tasks. Dynamic decomposition is necessary for open-ended tasks where the path depends on what is found. The exam will test the judgment call. The wrong answer is usually "always use dynamic" or "always use fixed." The right answer is matched to the task's determinism.

**The attention dilution problem.** When a single agent accumulates too much intermediate output in its context window, its attention to the original task degrades. You can see this in long coding sessions where the model starts forgetting earlier constraints. The fix is multi-pass architecture: break the work into phases, each with a fresh or pruned context, rather than running the whole task in one monster session.

**Session state: resume, fork, fresh start.** Resume continues an existing session. Fork branches a session into a new one, which is useful when you want to explore an alternative without losing the original. Fresh start with summary injection is the answer for "I want continuity of goals but not the clutter of history." On the exam, questions about long-running work over multiple days will usually have "fresh start with summary injection" as the correct answer and "resume the original session" as the trap.

**Hooks for deterministic guarantees.** Repeating the Claude Code lesson because it is Domain 1's most tested concept: if you need to guarantee something always happens — a security check, a formatter, a policy enforcement — you use a hook, not a prompt. Prompts are probabilistic. Hooks are deterministic. The exam's wrong answers will propose "add instructions to the system prompt" when the right answer is "add a PreToolUse or PostToolUse hook."

### Domain 2: Tool Design and MCP Integration (18%)

Eighteen percent, and more important than its weight suggests. Tool description quality is the single highest-leverage investment in an agentic system.

**Tool descriptions as the primary selection mechanism.** Repeat after me. Tool descriptions. Primary selection mechanism. When an agent misroutes a call, the first thing to fix is the description, not the prompt or the model.

**Components of a good description.** What the tool does in one clear sentence. What inputs it expects, including which are required. What it returns. When to use it. When NOT to use it, especially if there is a similar tool it is commonly confused with. Production examples in the description help the model generalize.

**The tool-splitting pattern.** When one tool is doing too many things — "manage_user" that can create, update, delete, and query — the exam prefers splitting into separate tools with sharply-scoped descriptions. Consolidated tools save on tool count but hurt selection accuracy because the model cannot distinguish which variant to use.

**The 18-tool degradation threshold and the 4-to-5 optimal.** Too many tools dilutes selection accuracy. When your agent needs access to many capabilities, distribute them across specialized subagents rather than piling them into one. The coordinator in a hub-and-spoke design has a small tool count (delegate_to_subagent plus a few utilities) and each subagent also has a small count (scoped to its specialty).

**tool_choice settings.** `auto` — model chooses. `any` — model must choose some tool. `tool` — model must choose this specific named tool. `none` — tools disabled. The forced modes are the answer to "how do I guarantee the model uses this tool" questions.

**Structured error responses.** Transient, validation, business, permission. Four categories. Each implies a different retry strategy. Design tools to emit errors in these categories.

**MCP scoping.** Project-level `.mcp.json` shared via version control. User-level `~/.claude.json` for personal use. Environment variable expansion for secrets.

**Built-in tools: Grep, Glob, Read, Write, Edit.** Grep searches file contents. Glob searches file paths. Read, Write, and Edit operate on files. The exam will ask which to use for which task. Grep for "find files containing this pattern." Glob for "find files matching this name pattern." Read for inspecting, Write for creating or overwriting, Edit for targeted modifications. The trap: using Read-then-Write when Edit would be the correct, safer choice.

### Domain 3: Claude Code Configuration and Workflows (20%)

Pure configuration knowledge. You know where the files go, or you do not.

**CLAUDE.md hierarchy.** User-level, project-level, subdirectory-level. Most specific wins. Path-specific rules via glob patterns. This is where team conventions live.

**Custom slash commands.** Markdown files in a commands directory. Named prompts with parameters. Explicitly invoked.

**Skills.** Markdown files with frontmatter. Auto-triggered based on description matching. `context: fork` for isolated execution.

**Plan mode versus direct execution.** Plan mode for high-risk or unfamiliar work. Direct execution for low-risk, easily-reversed work.

**The -p flag.** Non-interactive mode for CI/CD. Pair with `--output-format json` for structured output.

**Session isolation for generator versus reviewer.** Exam trap: the same session that generated code is a poor reviewer of that code because the model retains its reasoning context and is less likely to question its own decisions. The correct pattern is an independent reviewer session — a fresh Claude instance with no prior context from the generator — for code review passes in CI/CD. Split large multi-file reviews into per-file passes for local issues plus a separate cross-file integration pass. This avoids both attention dilution and contradictory findings across files.

**Batch API for high-volume CI jobs.** When you have many independent review tasks and no interactive user waiting, the Message Batches API is roughly half the cost of synchronous calls and delivers within 24 hours.

### Domain 4: Prompt Engineering and Structured Output (20%)

Domain 4 is tricky because wrong answers sound like good engineering. The exam distinguishes engineering that is superficially plausible from engineering that actually survives production.

**Explicit criteria over implicit expectations.** If you want the model to include specific fields, say so explicitly. If you want a specific format, show an example. Implicit expectations produce unreliable results.

**Few-shot prompting.** Two to three concrete input-output examples are usually enough. More helps marginally; fewer hurts substantially. The examples should span the edge cases you care about, not just the happy path. The exam will test whether you know that one example is not a few-shot and that ten examples is past the point of diminishing returns for most tasks.

**The interview pattern.** Before implementing, Claude asks clarifying questions to surface non-obvious design considerations. For a caching task, the interview might ask about TTL versus event-based invalidation, whether stale data is acceptable, whether caching is per-user or global, and expected data volume. The exam likes this pattern as an answer to "how do I make Claude not guess at requirements."

**tool_use for structured output.** Design a JSON Schema matching your desired output shape. Declare a single tool with that schema as its input. Force tool_choice to that tool. The model is compelled to emit a tool_use block with schema-conforming arguments. Required fields go in the schema's required array. Optional fields are nullable. Categorical fields use enum constraints.

**Validation-retry loops.** Parse the model's output with Pydantic or JSON Schema. If validation fails, do not just retry the same call — feed the original prompt, the bad output, and the specific validation error back into a retry prompt: "Field 'total' = 150, but sum(line_items) = 145. Re-check values." The model has a much better chance of fixing a specific error than of avoiding it on a blind retry.

**Multi-pass review for large outputs.** When the model produces a large document or code change, a single pass of self-review is weak. The better pattern is a fresh instance reviewing the output. The generator and the reviewer should not share context.

### Domain 5: Context Management and Reliability (15%)

Smallest weighting, but failures here cascade into every other domain.

**Progressive summarization risks.** Summarizing a conversation to fit in context loses detail. Summarizing a summary loses more. Over multiple rounds, you get a game of telephone. The mitigation is to summarize from original sources, not from prior summaries, and to keep a pointer to the original context when possible.

**Context positioning and the "lost in the middle" effect.** Models reliably attend to the beginning and end of long inputs and drop findings from the middle. Put critical information at the start or end.

**Escalation patterns.** When should an agent escalate to a human? The community study guides identify three valid triggers: explicit confidence-below-threshold from the model, repeated retry failures, and policy-defined escalation conditions. Two unreliable triggers the exam will test: "the task is taking too long" (duration is not a reliability signal) and "the user seems frustrated" (inferred from tone, not reliable).

**Error propagation.** Structured errors. Four categories. Same as MCP. Apply across agents.

**Context degradation.** Long sessions degrade. The mitigation is fresh start with summary injection, or multi-pass architecture that naturally resets context between phases.

**Human review.** The exam prefers designs that surface ambiguous or high-stakes decisions to humans with enough context to decide, rather than designs that try to make the agent infallible. Trying to eliminate human review is a Domain 5 trap.

**Information provenance.** Every finding in a synthesized result should be traceable to its source. Without provenance, audit and debugging are impossible.

---

## PART 3 — The Six Scenarios

The exam draws four of six scenarios randomly. Study all six.

**Scenario 1: Customer Support Resolution Agent.** An agentic system handling customer inquiries, resolving common issues, and escalating complex cases. The exam tests tool design (lookup order, update order, refund, escalate), structured error handling (what happens when the order lookup returns an unknown SKU), escalation patterns (when to hand off to a human), and context management (how the agent summarizes a long support thread for escalation).

**Scenario 2: Code Generation with Claude Code.** Claude Code driving a development task. Tests CLAUDE.md configuration, plan mode versus direct execution, custom slash commands and skills, TDD iteration patterns (generate test, generate code, run test, iterate on failure), and the Read-Grep-Glob exploration pattern for unfamiliar codebases.

**Scenario 3: Multi-Agent Research System.** A coordinator-subagent architecture for parallel research tasks. Tests hub-and-spoke design, context isolation, error propagation, result synthesis, and information provenance. This is Domain 1's showpiece scenario.

**Scenario 4: Developer Productivity with Claude.** Building developer tools using the Agent SDK with built-in tools and MCP servers. Tests tool selection across Read, Write, Bash, Grep, Glob, MCP server integration, codebase exploration strategies, and tool distribution across agents.

**Scenario 5: Claude Code for CI/CD.** Integrating Claude Code into continuous integration pipelines. Tests the -p flag, `--output-format json`, the Message Batches API for high-volume jobs, session isolation for generator versus reviewer, and multi-pass review patterns.

**Scenario 6: Structured Data Extraction.** Extracting structured information from unstructured documents. Tests JSON Schema design, tool_use for forced structured output, validation with Pydantic or JSON Schema, validation-retry loops with specific error feedback, and confidence calibration.

---

## PART 4 — Anti-Patterns and Trap Answers

The community study guides catalog common wrong answers. These are the ones most worth memorizing.

**"Add it to the system prompt."** When the question is about guaranteed enforcement, this is wrong. Guarantees need hooks or deterministic code, not prompt instructions.

**"Share the full conversation history with all subagents."** Wrong. Subagents should receive scoped task descriptions and only the context they need. Full history sharing causes context dilution and cost bloat.

**"Resume the original session."** For long-running work that accumulated noise, this is wrong. Fresh start with summary injection is usually correct.

**"Use a single tool that does everything."** Wrong. Tool-splitting improves selection accuracy. Consolidated tools hurt routing.

**"Review code in the same session that generated it."** Wrong. Use an independent reviewer session.

**"Retry on any error."** Wrong. Transient errors retry. Validation errors need corrected input. Business errors surface to the user. Permission errors escalate. Blind retry on validation or business errors burns tokens without fixing anything.

**"Summarize the conversation into context when it gets long."** Wrong by default. Progressive summarization loses fidelity. Prefer fresh start with summary injection from original sources.

**"Eliminate human review."** Wrong. Design for human review at high-stakes decisions. The goal is not an infallible agent; it is a system where humans intervene at the right points with enough context to decide well.

**"More tools is better."** Wrong. Four to five tools per agent is the healthy range. Beyond roughly eighteen, selection accuracy degrades noticeably. Distribute tools across specialized subagents.

**"Use extended thinking for everything."** Wrong. Extended thinking costs tokens and latency. Use it for high-complexity reasoning tasks. Do not use it for simple extractions.

**"Use tool_choice: auto for forced structured output."** Wrong. Forcing structured output requires tool_choice set to the specific schema-defining tool, not auto.

**"Put secrets in .mcp.json so the team shares them."** Wrong. Never commit secrets. Use environment variable expansion in the config file and keep the actual values in the environment.

**"A single CLAUDE.md at the project root is sufficient."** Technically works, but the exam tests whether you know the hierarchy exists. The right answer recognizes that path-specific rules can live in subdirectory CLAUDE.md files and that user-level CLAUDE.md provides global defaults.

**"Session duration is a reliable escalation trigger."** Wrong. Duration does not signal reliability failure. Confidence, retry exhaustion, and policy conditions are the valid triggers.

**"Use synchronous API calls for all CI jobs."** Wrong. High-volume independent calls belong on the Message Batches API at half the cost.

---

## PART 5 — The Fast-Reference Cheat Sheet

Say each of these aloud at least once in the audio overview.

**Stop reasons**: end_turn, max_tokens, stop_sequence, tool_use, pause_turn. Know what each means.

**tool_choice values**: auto, any, tool (specific), none.

**MCP error categories**: transient, validation, business, permission.

**Escalation triggers (valid)**: low confidence, retry exhaustion, policy condition. (Invalid: duration, inferred frustration.)

**CLAUDE.md hierarchy**: user-level ~/.claude/CLAUDE.md → project CLAUDE.md → subdirectory CLAUDE.md. Most specific wins. Path-specific rules via glob patterns.

**MCP config files**: .mcp.json (project, committed) vs ~/.claude.json (user, personal). Env var expansion for secrets.

**Claude Code CI/CD**: -p (or --print) for non-interactive, --output-format json for structured output.

**Skill frontmatter**: context: fork for isolated sub-agent execution.

**Built-in tools**: Grep for contents, Glob for paths, Read/Write/Edit for files, Bash for execution.

**Agentic patterns**: parallelization, chaining, routing. Know when to use each.

**Hub-and-spoke**: coordinator maintains plan, subagents execute scoped tasks in isolated contexts, coordinator synthesizes structured results with provenance.

**Hooks**: PreToolUse, PostToolUse, PreRequest, PostRequest. Deterministic enforcement. Not prompts.

**Batch API**: ~50% cost, 24-hour SLA, for high-volume independent calls.

**Prompt caching**: marks long static prefixes as cacheable, ~10% the cost on cache hit. Only helps with shared prefixes.

**Extended thinking**: budget-controlled internal reasoning. Use for high-complexity tasks. Costs tokens and latency.

**Structured output pattern**: declare tool with target schema, force tool_choice to that tool, parse tool_use block, validate with Pydantic/JSON Schema, retry with specific error feedback on validation failure.

**Session management**: resume, fork, fresh start with summary injection. Prefer fresh start for new tasks after long sessions.

**Lost-in-the-middle**: critical info at start or end of prompt.

**Tool count**: 4-5 per agent optimal, degrades past ~18. Distribute across subagents.

**Tool description components**: what, inputs, outputs, when to use, when NOT to use, example.

---

## PART 6 — Closing Framing for the Audio

If you are listening to this on a drive, the three concepts you most want to carry with you are these.

First, **hooks for guarantees, prompts for guidance**. This single distinction is the spine of Domain 1 and Domain 3. Every time the exam asks how to guarantee some behavior, check whether the answer is a hook or deterministic code, not a prompt instruction. Prompts are probabilistic. Hooks are deterministic. The exam is relentless on this.

Second, **tool descriptions are the primary routing mechanism**. When agents misroute, fix the description first. When you have too many tools, split them across specialized subagents rather than piling them into one agent. Four to five tools per agent is the healthy range.

Third, **fresh start beats resume for long work**. Progressive summarization loses fidelity. Context degrades. The right pattern for new work after a long session is fresh start with summary injection from the original sources, not resume of the accumulated history. This single pattern answers more Domain 5 questions than any other.

Everything else — the stop_reason values, the tool_choice settings, the CLAUDE.md hierarchy, the -p flag, the four error categories, the batch API pricing — is vocabulary and configuration. You will either know it or you will not, and a few hours of flashcards will close any gap. The three concepts above are the judgment calls that separate passing from failing. Internalize them, and the configuration details will slot into the scaffolding naturally.

Good luck on the drive, and good luck on the exam.
