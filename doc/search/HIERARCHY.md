# Hierarchy search with EVSRESTAPI

EVSRESTAPI search can find concepts by where they sit in a terminology's hierarchy:
a concept and everything below it, or a concept and everything above it.

Hierarchy searches are sent as a JSON query to the
`POST /concept/{terminology}/search` endpoint. This is the same endpoint used for
[SPARQL concept queries](../SPARQL.md#sparql-with-concept-queries); the
`Content-type` header tells the API which kind of query it is
(`application/json` for these queries, `text/plain` for SPARQL).

A hierarchy query names a `target` concept. Give the target as a concept code
(e.g. `C3224`). A name also works, but it matches one lowercase word of a concept's
name (e.g. `melanoma`), so it can match many concepts.

The target itself is always included in the results. To leave out a target code,
combine the query with `And` and `Not` (see
[Leaving out the target](#leaving-out-the-target)).

The examples below use NCI Thesaurus and Melanoma (C3224). Each one links to a sample
of the response it returns.

| Behavior | `type` | `target` | `maxLevel` | Leave out target | Result |
|---|---|---|---|---|---|
| [A concept and everything below it](#has-ancestor) | `HasAncestor` | code | – | no | 308 concepts |
| [A concept and everything above it](#has-descendant) | `HasDescendant` | code | – | no | 8 concepts |
| [Target by name](#target-by-name) | `HasAncestor` | one lowercase word | – | no | 1066 concepts |
| [Only the concepts below](#only-the-concepts-below) | `HasAncestor` | code | – | `And` + `Not` | 307 concepts |
| [Only the concepts above](#only-the-concepts-above) | `HasDescendant` | code | – | `And` + `Not` | 7 concepts |
| [Direct children](#direct-children) | `HasAncestor` | code | 1 | `And` + `Not` | 19 concepts, same as `/children` |
| [Direct parents](#direct-parents) | `HasDescendant` | code | 1 | `And` + `Not` | 2 concepts, same as `/parents` |
| [maxLevel less than 1](#problem-maxlevel-less-than-1) | `HasAncestor` | code | 0 | – | 400 error |
| [Missing target](#problem-missing-target) | `HasAncestor` | – | – | – | 400 error |
| [Target matches no concept](#target-matches-no-concept) | `HasAncestor` | unknown code | – | – | no results |

## Hierarchy search examples

Use an API_URL setting like the one below.

`export API_URL=https://api-evsrest.nci.nih.gov/api/v1`

### Has ancestor

Finds Melanoma and every concept below it in the hierarchy, at any depth. Use this to
search within a subtree, e.g. all kinds of melanoma. This is the same set of concepts as
the `descendantOf=C3224` search parameter.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasAncestor", "target": "C3224"}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-has-ancestor.txt`](samples/hierarchy-has-ancestor.txt)

### Has descendant

Finds Melanoma and every concept above it, up to the top of the hierarchy. Use this to
find the broader categories a concept belongs to, e.g. "Malignant Neoplasm" and
"Melanocytic Neoplasm".

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasDescendant", "target": "C3224"}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-has-descendant.txt`](samples/hierarchy-has-descendant.txt)

### Target by name

Finds every concept with the word "melanoma" in its name, and every concept below them.
A name target is one word and must be lowercase: `Melanoma` matches nothing. Because it
matches many concepts, a code is usually the better target.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasAncestor", "target": "melanoma"}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-target-by-name.txt`](samples/hierarchy-target-by-name.txt)

[Back to Top](#hierarchy-search-with-evsrestapi)

## Leaving out the target

To find only the concepts below (or above) a target code, combine the hierarchy query
with `And` and `Not`: everything the hierarchy query finds, except a concept whose code
is exactly the target (`Exact`).

This only works when the target is a code. A name target such as `melanoma` matches
every concept with that word in its name, while `Exact` only matches a whole name or
synonym, so most of those concepts would stay in the results.

### Only the concepts below

Finds every concept below Melanoma, without Melanoma itself.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "And", "children": [
        {"type": "HasAncestor", "target": "C3224"},
        {"type": "Not", "child": {"type": "Exact", "term": "C3224"}}]}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-has-ancestor-without-target.txt`](samples/hierarchy-has-ancestor-without-target.txt)

### Only the concepts above

Finds every concept above Melanoma, without Melanoma itself.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "And", "children": [
        {"type": "HasDescendant", "target": "C3224"},
        {"type": "Not", "child": {"type": "Exact", "term": "C3224"}}]}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-has-descendant-without-target.txt`](samples/hierarchy-has-descendant-without-target.txt)

[Back to Top](#hierarchy-search-with-evsrestapi)

## Limiting the depth with maxLevel

Any hierarchy query can add `maxLevel` to stop a number of levels away from the target.
A `maxLevel` of 1 finds the target and its direct children (`HasAncestor`) or direct
parents (`HasDescendant`). Leaving out the target as above, it finds the same concepts
as the `/concept/ncit/C3224/children` and `/concept/ncit/C3224/parents` endpoints.

### Direct children

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "And", "children": [
        {"type": "HasAncestor", "target": "C3224", "maxLevel": 1},
        {"type": "Not", "child": {"type": "Exact", "term": "C3224"}}]}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-direct-children.txt`](samples/hierarchy-direct-children.txt)

### Direct parents

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "And", "children": [
        {"type": "HasDescendant", "target": "C3224", "maxLevel": 1},
        {"type": "Not", "child": {"type": "Exact", "term": "C3224"}}]}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-direct-parents.txt`](samples/hierarchy-direct-parents.txt)

### PROBLEM: maxLevel less than 1

Here is an example to demonstrate the error that occurs when `maxLevel` is less than 1.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasAncestor", "target": "C3224", "maxLevel": 0}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-problem-max-level.txt`](samples/hierarchy-problem-max-level.txt)

[Back to Top](#hierarchy-search-with-evsrestapi)

## Common problems

### PROBLEM: missing target

Here is an example to demonstrate the error that occurs when the query has no `target`.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasAncestor"}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-problem-missing-target.txt`](samples/hierarchy-problem-missing-target.txt)

### Target matches no concept

A target that no concept has is not an error: the search returns no results
(`"total": 0`). Check the code, or for a name, use one lowercase word of the
concept's name.

```
curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  -d '{"type": "HasAncestor", "target": "C9999999"}' | jq .
```

See sample payload data from this call in [`samples/hierarchy-target-no-match.txt`](samples/hierarchy-target-no-match.txt)

[Back to Top](#hierarchy-search-with-evsrestapi)
