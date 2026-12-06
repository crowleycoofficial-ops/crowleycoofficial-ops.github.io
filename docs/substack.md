# Substack / Lux Ferox

Public RSS source: https://francoismathieu.substack.com/feed. No login, subscriber-only article retrieval, or copying of full bodies. Titles and short RSS descriptions retain their original language. Bilingual directory and per-record notices link to the original source. Records enter the documentary index and OCULUS as editorial notes, not scientific evidence. The public JSON is also consumable by MINERS; no separate MINERS importer is implemented.

The existing Pages pipeline runs every six hours and on push/manual dispatch. It restores the prior public JSON and Actions cache, merges by canonical URL, and preserves the last archive on RSS failure. If no previous archive or feed is available, the deployment fails rather than publishing an empty replacement. An optional author-supplied historical export can be normalized to data/substack-archive.json using the same schema; no historical export has been supplied. The cache may be evicted; the published JSON is the primary retained snapshot. Removal of older records requires explicit archive maintenance.

Tests: python3 -m unittest -v test_substack_pages.py. Refresh: python3 substack_pages.py --refresh. Build: python3 build.py.
