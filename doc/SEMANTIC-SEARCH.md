# Semantic search with EVSRESTAPI

Semantic search finds concepts by what a terminology says about them: where they sit in
the hierarchy, their roles, associations, properties and subsets. Each kind of search is
a query type, sent as JSON to `POST /concept/{terminology}/search`.

## Query types

<!-- TODO: pages marked "coming soon" are planned; confirm file names with the team and
link each one as it is written. -->

| Query types | Finds concepts that... | Details |
|---|---|---|
| `HasAncestor`, `HasDescendant` | are a concept, or below or above it in the hierarchy | [Hierarchy search](search/HIERARCHY.md) |
| `HasRole`, `HasInverseRole` | have a role, e.g. a primary anatomic site, or are the target of one | coming soon |
| `HasAssociation`, `HasInverseAssociation` | have an association to another concept, or are the target of one | coming soon |
| `HasProperty`, `HasSynonym` | have a property or synonym, optionally with a given value, source or term type | coming soon |
| `InSubset` | are in a subset | coming soon |
| `Exact`, `StartsWith`, `Contains`, `Fuzzy` | match a word or phrase in their name, code or synonyms | coming soon |
| `And`, `Or`, `Not` | match all, any, or none of other queries | coming soon |
