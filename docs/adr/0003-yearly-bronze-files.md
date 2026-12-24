# 0003: One bronze file per year, refreshing the last two

**Context.** Published statistics can be revised, and recent years are the most likely to change.

**Decision.** Store each response unchanged, one CSV per source and year. Each run requests the missing years and always the latest two.

**Consequences.**
- The first run writes 48 files and later runs write 6.
- Running twice gives the same result, because a year replaces its own file.
- Files are written to a temporary name and then renamed, so a crash cannot leave half a file.
- A revision of an older year is missed until `data/bronze` is deleted and downloaded again.
