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

The owner chose continuing T3 chats to keep decisions together and give implementation an independent review. Since 2027-01-01 the project is run from the owner's Windows PC. These chats replace the ones on the owner's other device, and there is no separate UI design chat any more.

- [Sekiro Tracker · Orchestration](t3-thread://v2/72c53f9e-80de-499b-bf16-e959f8d56855/d41a9000-bb83-4d15-b593-f88738dddf15) coordinates all changes and decisions with the owner, assigns work, evaluates findings and reports results.
- [Sekiro Tracker · Implementation](t3-thread://v2/72c53f9e-80de-499b-bf16-e959f8d56855/mcp:launch:6eb2234cdb489997758e1458759eecae72f41483b8951db384fd387bd5a205c6) uses Opus 5.6 at medium effort for coding, interface design, tests, docs and fixes.
- [Sekiro Tracker · Code and PR review](t3-thread://v2/72c53f9e-80de-499b-bf16-e959f8d56855/mcp:launch:2662f60b06e799f022f7a07977747ae7632fb2536a36b2b1c95f6a13008c85fa) uses Astra 6.3 to review each code change and every PR, report findings to the orchestrator and recheck fixes.

The orchestrator sends the approved scope to implementation, sends the resulting diff or PR to review and routes fixes back through the same chat before closing the work.

Every branch starts from `origin/dev` and its PR goes to `dev`. The owner tests the combined `dev` build on Windows, then one release PR goes from `dev` to `main`. The steps, and the exception for urgent fixes, are in [the release guide](releasing.md#branches).

The owner reserves project credit for human contributors. Use the configured human Git identity, omit all co-author trailers and never add AI contributor credits. Check generated commit and PR text, including squash and merge messages, before publishing.
