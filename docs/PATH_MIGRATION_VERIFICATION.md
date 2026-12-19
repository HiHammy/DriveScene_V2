# Root cleanup — path verification

[Documentation index](README.md) · [Project homepage](../README.md)

Maintenance-only change from the previous main commit e66cec52c9aa8e26a5b33a5c2c02f448160873a6. Ten cross-phase navigation pages moved from the root into docs/. Model, report, phase data, configuration and source paths remain where they were.

## Link and code checks

- 6,248 relative-link occurrences resolved against the previous tree; 292 needed rebasing. The migration checked that each mapped destination existed and that the rewritten path resolved to that same destination.
- An independent post-move traversal tested 333 Markdown files and found zero newly unresolved relative-link occurrences.
- 359 previously unresolved references were retained as historical dependencies: 338 in the editable Phase 10 source (original local figure atlas), 20 in original/recovered phase logs and snapshots, and one in the older Phase 10 work plan. The published phase-navigation links do not rely on these missing source-only assets.
- The gallery maintainer's repository-root resolution and moved index paths were updated; its Python syntax was parsed and its index targets verified. Generating the actual gallery still requires the original local data, and it was not rerun during this cleanup.
- Ran the repository's portable AB08 numerical replay from the reorganized checkout: 18.1325% to 10.5509%, -7.5816 percentage points, acceptance rejected. The arithmetic check passed; no independent model inference was run.
- Checked that the protected non-documentation files in src, configs, data and results were unchanged.

Original report PDFs and phase assets remain in place. The verification concerns internal file paths, not external websites, exact dataset availability, or the completeness of the original workstation archives.
