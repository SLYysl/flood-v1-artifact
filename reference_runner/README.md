# Reference analysis runner

The public reference runner is `scripts/reproduce.py`. It reads only the
sanitized artifact files, reconstructs the seed-position-arm matrix, recomputes
all reported aggregates, and enumerates both exact sign-flip tests.

It is intentionally not a substitute for the private experimental Harness. It
does not make model calls, create containers, replay raw provider traffic, or
exercise the ongoing shifted-future falsification study. This keeps the public
claim aligned with what the released evidence can actually reproduce.
