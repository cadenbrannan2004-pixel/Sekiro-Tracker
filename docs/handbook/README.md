# Sekiro Tracker · Project handbook

Sekiro Tracker helps players reach 100% achievements while they play. The goal is a companion that reads the save, identifies what remains, and puts the right tip, route, or video beside the objective.

**Start with the [current handoff](current.md)** for the last verified state and next decision.

| I need to… | Open |
| --- | --- |
| Pick or scope the next milestone | [Roadmap](roadmap.md) |
| Understand the product direction and open choices | [Design decisions](decisions.md) |
| Trace a save through the desktop app | [Architecture](architecture.md) |
| Investigate a known failure | [Issue register](issues.md) |
| See what an achievement needs or can lock out | [Achievement requirements](achievement-requirements.md) |
| Change a tip, or see where one comes from | [Tips and sources](tips.md) |
| Change a farming route, or see where one comes from | [Farming routes and sources](farming.md) |
| Map an item or verify a flag | [Save research](research.md) |
| Change or check a video or picture link | [Video and picture links](guide-links.md) |
| Credit a creator, or see every video and license | [Videos and sources](credits.md) |
| Build, version, or release the app | [Releasing and maintaining](releasing.md) |
| Welcome or point someone to a first change | [Contributor guide](../../CONTRIBUTING.md) |

## Keeping the handbook current

Keep the handoff short enough for a new chat to read first. Replace stale information when work lands. Record lasting decisions with their reasons in the decision log, and keep proposed work on the roadmap. When fixing an issue, add the verification result and link the change before marking it resolved.

For a chat without repository instructions, share this starting prompt.

> Read docs/handbook/README.md and current.md in that directory. Check the current branch and relevant source. Summarize the active scope, known risks, and next decision before starting the requested work.

## Project workflow

The owner chose continuing T3 chats to keep decisions together and give implementation an independent review.

- [Sekiro Tracker · Orchestration](t3-thread://v2/5b492888-302b-4851-8532-267dbec0d06f/b1b40085-c20a-4e87-ad37-fe3af8199acf) coordinates all changes and decisions with the owner, assigns work, evaluates findings and reports results.
- [Sekiro Tracker · Implementation](t3-thread://v2/5b492888-302b-4851-8532-267dbec0d06f/mcp:0e628309-f1f4-4bec-9408-cf156d1b7835) uses Opus 5.6 at medium effort for coding, tests and fixes.
- [Sekiro Tracker · UI design](t3-thread://v2/5b492888-302b-4851-8532-267dbec0d06f/mcp:launch:50ec1ea47ddffbf7cba74d2b2c59e4228eaedd6f824ee26e2b9183a273192bb3) designs and builds changes to the interface, and has the look checked against current design standards before review.
- [Sekiro Tracker · Code and PR review](t3-thread://v2/5b492888-302b-4851-8532-267dbec0d06f/mcp:9d10e4a9-f47c-42ff-b003-124ae091bee7) uses Astra 6.3 to review each code change and every PR, report findings to the orchestrator and recheck fixes.

The orchestrator sends the approved scope to implementation, or to UI design when the look or layout changes, sends the resulting diff or PR to review and routes fixes back through the same chat before closing the work.

Every branch starts from `origin/dev` and its PR goes to `dev`. The owner tests the combined `dev` build on Windows, then one release PR goes from `dev` to `main`. The steps, and the exception for urgent fixes, are in [the release guide](releasing.md#branches).

The owner reserves project credit for human contributors. Use the configured human Git identity, omit all co-author trailers and never add AI contributor credits. Check generated commit and PR text, including squash and merge messages, before publishing.
