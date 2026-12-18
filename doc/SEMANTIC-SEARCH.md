# Semantic search

Search NCIt concepts using query nodes and filters. These examples use
`POST /api/v1/concept/{terminology}/search` with a JSON request body and require
a deployment supporting that endpoint.

- [Hierarchy](search/HIERARCHY.md): `HasAncestor`, `HasDescendant`, depth limits,
  name/code comparisons, and node-specific validation.
- [Roles](search/ROLES.md): outgoing roles, optional targets, name/code comparisons,
  matching behavior, and node-specific validation.
- [Shared search behavior](SHARED-BEHAVIOR.md): paging, defaults, returned fields,
  response metadata, and common limits.
- [Properties](search/PROPERTIES.md): future documentation.
- [Subsets](search/SUBSETS.md): future documentation.
- [Composed queries](search/COMPOSED-QUERIES.md): future documentation.

Run the examples against a deployment supporting the query endpoint. Feature pages
provide expected behavior without maintaining response snapshots.

Run the role, hierarchy, and shared-behavior examples with:

```bash
API_URL=http://localhost:8082 make test-search-docs
```

These checks also run as part of `make test`, after `pretest`. The checker accepts
`API_URL` with or without `/api/v1` and defaults to production, like the other
runners. Choose a deployment with semantic search enabled and NCIt loaded.
When running the curl blocks directly, include `/api/v1` as each page describes.
Checks validate HTTP status, JSON responses, nonempty matching pages, intentional
empty results, and relevant validation messages without pinning release totals.
Responses are kept in memory and no sample files are written.

The checker reads all 51 runnable curl blocks in `search/ROLES.md`,
`search/HIERARCHY.md`, and `SHARED-BEHAVIOR.md`. Each block has a `search-check`
HTML comment describing its
expected status and result constraints. Add new pages to the checker's
`EXAMPLE_PAGES` list and annotate their curl blocks when integrating them.
