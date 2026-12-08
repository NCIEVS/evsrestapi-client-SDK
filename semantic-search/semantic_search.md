# Semantic search

Search NCIt concepts using query nodes and filters. These examples use
`POST /api/v1/concept/{terminology}/search` with a JSON request body and require
a deployment supporting that endpoint.

- [Roles](roles.md): outgoing roles, optional targets, name/code comparisons,
  matching behavior, and node-specific validation.
- [Shared search behavior](search-behavior.md): paging, defaults, returned fields,
  response metadata, and common limits.

The Roles page distinguishes direct NCIt index checks from API execution.
All sample files are explicitly capture-pending scaffolds; they contain requests
and expected behavior, not API responses. See each page for verification limits.
