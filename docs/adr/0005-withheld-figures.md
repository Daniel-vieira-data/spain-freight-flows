# 0005: Withheld figures and three-year averages

**Context.** The source is a survey. When too few lorries were surveyed, Eurostat withholds the figure and flags it `u` (low reliability). Published figures also move from year to year.

**Decision.** Keep withheld rows as null with `is_withheld = true`, and never turn them into zero or estimate them. Compare the average of the latest three years with the same three years a decade earlier.

**Consequences.**
- A test fails if a figure is missing without the flag.
- When a goods group is withheld, the warehouse total of that province is a minimum. The page names the provinces affected.
- Three-year averages react more slowly to a real change.
