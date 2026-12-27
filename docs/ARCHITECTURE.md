# Data flow
```mermaid
flowchart LR
 CLI --> Installer --> Project
 CLI --> State --> Evidence
 CLI --> Runner --> Policy --> Workspace --> Checks --> Evidence
 Runner <--> ClaudeCode[Headless Claude Code]
 Runner <--> Messages[Messages API]
```
Installer tracks generated content separately from edits. State binds acceptance to project snapshots. Runner treats model content as untrusted and stages changes before application. The Claude Code engine edits a filtered copy and the host diffs it against the authorized file list. The API engine exposes only two strict tools. Operators own configuration, scope approval and integration. Use one writer per checkout.
