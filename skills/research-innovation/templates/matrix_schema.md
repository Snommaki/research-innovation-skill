# Knowledge Matrix Schema (`matrix_schema.md`)

Columns maintained automatically or via curated synthesis in `02_knowledge_matrix/matrix_index.csv`:

| Column | Populated By | Description |
| :--- | :--- | :--- |
| `paper_id` | Script | Deterministic short hash or canonical ID (`DOI:` / filename hash) |
| `title_key` | Script | Normalized alphanumeric/CJK title key for cross-source deduplication |
| `original_title` | Script | Verified paper title |
| `year` | Script | 4-digit publication year |
| `category` | Script | Subtopic folder, BibTeX type, or user-assigned topic tag |
| `doi_or_id` | Script | Normalized DOI or repository identifier (e.g., `arXiv:2401.xxxxx`) |
| `entry_path` | Script | Relative or absolute path to verified local PDF/Markdown file (empty if metadata-only) |
| `archive_status` | Script | `archived_pdf`, `metadata_only`, or `local_md` |
| `reading_depth` | Script / Agent | Monotonic depth (`L0` metadata/abstract -> `L1` targeted sections -> `L2` full verified body -> `L3` code/data reproduced) |
| `is_core` | Human / Agent | `1` for foundational or closest-prior-art anchor papers; `0` otherwise (never overwritten by sync) |
| `research_problem` | Human / Agent | Curated summary of core research question (preserved across syncs) |
| `method` | Human / Agent | Key mechanistic, statistical, or algorithmic approach (preserved across syncs) |
| `core_conclusion` | Human / Agent | Verified main quantitative/qualitative findings with reading scope caveat |
| `limitations` | Human / Agent | Stated weaknesses, regime limits, leakage risks, or missing baselines |
| `innovation_hooks` | Human / Agent | Candidate research gaps or transfer opportunities seeded by this paper |
| `last_synced_at` | Script | ISO timestamp of most recent incremental sync |
