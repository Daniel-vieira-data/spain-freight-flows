# Incidents

Real failures, their cause and what was changed. Newest first.

To add one: what was seen, the confirmed cause, the fix, what guards against it, and what is still unknown.

## 1. The weekly run could not publish the page (2026-12-28)

| | |
|---|---|
| **Where** | [Weekly pipeline](https://github.com/Daniel-vieira-data/spain-freight-flows/actions/runs/52342626651), step `actions/deploy-pages` |
| **Impact** | The page kept the previous version until the next day. No wrong data was published |

**What was seen.** `No artifacts named "github-pages" were found`, 0.4 seconds after that same file had been uploaded correctly.

**Cause.** On GitHub's side: the deploy step did not find a file it had just stored. The data, the tests and the page had all finished correctly. Running the same workflow again on 2026-12-29, with no change to the data code, worked.

**Fix.** If the deploy fails, the workflow waits 30 seconds and tries once more ([ead6b3c](https://github.com/Daniel-vieira-data/spain-freight-flows/commit/ead6b3c)). If the second attempt also fails, the run is marked as failed.

**Still unknown.** Why GitHub lost the file. The retry has not been needed yet, so it has not been seen working on a real failure.
