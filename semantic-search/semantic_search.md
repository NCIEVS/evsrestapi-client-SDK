# Semantic search

Search NCIt concepts using query nodes and filters. These examples use
`POST /api/v1/concept/{terminology}/search` with a JSON request body and require
a deployment supporting that endpoint.

- [Roles](roles.md): outgoing roles, optional targets, name/code comparisons,
  matching behavior, and node-specific validation.
- [Hierarchy](hierarchy.md): concepts below (`HasAncestor`) or above
  (`HasDescendant`) a target, `maxLevel`, name/code comparisons, and
  node-specific validation.
- [Shared search behavior](search-behavior.md): paging, defaults, returned fields,
  response metadata, and common limits.

All curl examples have captured HTTP responses from local EVSRESTAPI
2.6.0.RELEASE builds with NCIt 25.12e. Samples include successful
responses and validation errors, with the observed HTTP status and headers and
formatted response JSON. See each page for capture details.
