# Working on Sekiro Tracker

Start with the [project handbook](docs/handbook/README.md) and [current handoff](docs/handbook/current.md). Follow the links relevant to the task. Check `git status -sb` and the implementation before relying on an older handoff.

- Keep game saves read-only. Keep real saves, Steam identifiers, and generated state out of commits and shared examples.
- Design for a player checking one objective during play. Use the [dashboard layout](docs/handbook/decisions.md): a sidebar the player can hide, one page per category with its guides, and the current run as the home page.
- Treat proposed milestones as options for the owner. A roadmap entry alone does not authorize implementation.
- Report what you verified and what still needs live Windows or Steam testing.
- Start every branch from `origin/dev` and open its PR to `dev`. Only releases and urgent fixes go to `main`. See [branches](docs/handbook/releasing.md#branches).
- Keep every PR short, in everyday words, and show the change. Use before and after screenshots when something looks different, and a table when it doesn't. Screenshots use made-up save data and show no Steam ID. Start with what changes for players, leave out code names, test internals, and long explanations, and still say what wasn't tested.
- When behavior, decisions, or priorities change, update the relevant handbook page in the same change. Refresh the handoff when the next step changes.

## Standing project roles

Use the [project workflow](docs/handbook/README.md#project-workflow) for every change and decision. Reuse the designated T3 chats. Each chat performs its own role. If a chat or model is unavailable, tell the owner before substituting.

## Attribution

For every future change, use the configured human Git identity. Never add co-author trailers or credit AI tools or agents as authors, committers, co-authors or contributors in Git history, pull requests, release notes or contributor lists. Check the final metadata and message for automatic attribution, including on squash and merge commits.
