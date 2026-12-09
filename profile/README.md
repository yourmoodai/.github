# yourmood.ai

**Your words. Your machine. Your choice.**

We build open source tools that give people more control over how they use AI.
Our focus is personal agency: choosing what you submit, understanding what a
tool changes, and keeping processing on your own computer wherever possible.

We believe you should be able to criticize software and express frustration
without treating a tool as a person. More capable AI should expand what people
can do—and the choices they can make about their own work.

## Savior

[Savior](https://savior.yourmood.ai) is our local emotional-privacy filter for AI
prompts. You can send a bug report or instruction without owing an AI service how
you sound on a bad day. Its first-release design masks detected profane words
with `@#$%!` and neutralizes incidental emotional commentary while preserving
facts, urgency, criticism, and task instructions.

Inference runs offline after setup. Savior sends no prompts to a remote
detector, processing failures block supported submissions, and full-text history
is off by default.

**Savior is in development, with no published release yet.** Today you can build
the Rust CLI, try span replacement in Claude Code, and run an explicit local
proxy from source; individual-word masking, contextual rewrites, and public
installers are still in progress. Savior does not hide your account or identity,
or guarantee provider acceptance.

[Visit savior.yourmood.ai](https://savior.yourmood.ai) ·
[Source on GitHub](https://github.com/yourmoodai/savior) ·
[Build and contribute](https://github.com/yourmoodai/savior/blob/main/CONTRIBUTING.md) ·
[Ask a question or report an issue](https://github.com/yourmoodai/savior/issues)
