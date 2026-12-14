# Semantic search

Search NCIt concepts using query nodes and filters. These examples use
`POST /api/v1/concept/{terminology}/search` with a JSON request body and require
a deployment supporting that endpoint.

- [Hierarchy](search/hierarchy.md): planned; Ryan.
- [Roles](search/roles.md): outgoing roles, optional targets, name/code comparisons,
  matching behavior, and node-specific validation.
- [Shared search behavior](shared-behavior.md): paging, defaults, returned fields,
  response metadata, and common limits.
- [Properties](search/properties.md): future documentation.
- [Subsets](search/subsets.md): future documentation.
- [Composed queries](search/composed-queries.md): future documentation.

All curl examples have captured HTTP responses from a local EVSRESTAPI
2.6.0.RELEASE build dated 2026-12-04 with NCIt 25.12e. Samples include successful
responses and validation errors, with the observed HTTP status and headers and
formatted response JSON. See each page for capture details.
