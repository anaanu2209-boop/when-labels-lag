When the user's entire chat message is `setup` (ignoring case and surrounding whitespace), read the root `AGENTS.md` and follow the project's `SETUP.md` walkthrough once. If the user replies “Docker is ready” during onboarding, continue the same walkthrough. Treat setup as a chat request. Never invoke a shell command named setup.

Use the user's local checkout and Docker only when available and permitted. In a remote or read-only session, explain the research, give the local commands and label any unverified results as expected.

For `router on` or `router off`, follow the optional model and effort routing instructions in `AGENTS.md` for this chat. Use the linked skill as Markdown if necessary.
