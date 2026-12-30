# Photo Manager: Safety Considerations

Status: **draft, awaiting approval**. Builds on the design, use cases and API outline.

| Risk | Safeguard | How it is checked |
|---|---|---|
| A source file is changed or deleted | Sources are opened for reading only. No code writes, moves or renames under a source root. Mount drives read-only where possible | Test that a scan and preview leave contents and modification times unchanged |
| The app writes or cleans up inside a source | The database and preview folder must be outside every source. Reject a source that overlaps them | Test registration with overlapping paths |
| Preview cleanup removes the wrong files | Delete only files the app created, inside the preview folder. Do not follow symbolic links | Test with a link pointing outside the folder |
| A request reaches files outside a source | The API takes ids, never paths. `RelativePath` rejects `..` and absolute paths. Symbolic links are skipped | Tests for each rejected case |
| A damaged or hostile image crashes a scan | Catch failures per file, limit decoded image size, keep decoders updated | Test with corrupt and oversized files |
| Files are marked missing by mistake | Only after a finished scan with the source verified | Test disconnect and unreadable folders |
| A visual match is treated as proof | Label it as a suggestion and show the evidence | Review of the screens |
| Another website or machine reaches the app | Bind to 127.0.0.1, check `Host`, no CORS | Tests for rejected requests |
| Review history is lost | The user can back up the database while the app is stopped | Documented in the README |
| Private data reaches GitHub | Photos, databases and `.env` files are never committed | Check `git status` before committing |
