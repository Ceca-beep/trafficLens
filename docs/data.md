# Where data lives

**Videos never go into git.** They live in the team's shared private storage. This repo is public, so anything committed here is published.

| What | Where | In git? |
| --- | --- | --- |
| Raw and processed videos | Shared private storage; local working copy in `data/` | No |
| Frames and datasets | Shared private storage; local working copy in `data/` | No |
| Model weights (`.pt`, `.onnx`, `.engine`) | Local or shared storage | No |
| Pipeline output | `runs/` | No |
| Site configs | `configs/` | Yes |

`.gitignore` blocks `data/`, `runs/`, video files and model weights. Don't bypass it with `git add -f`.

## GDPR rule

Traffic and drone footage shows license plates and people, so GDPR applies.

- **No unblurred frames in the repo.** This includes screenshots in docs, issues, pull requests and test fixtures.
- Keep raw videos in private storage, never in git or a public bucket.
- Blur plates and faces before publishing any frame.

`.gitignore` does not block images, so check every image by eye before committing it.

If footage is committed by mistake, deleting it in a new commit is not enough, because it stays in the history. Tell the other teammate at once.

## Getting the videos

1. Ask a teammate for access to the shared storage.
2. Copy the videos into `data/` at the repo root.
