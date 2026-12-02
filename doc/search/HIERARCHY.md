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

The target itself is included in the results. To leave it out, add
`"includeSelf": false`.

The examples below use NCI Thesaurus and Melanoma (C3224).

- [Has ancestor](#has-ancestor): a concept and everything below it
- [Has descendant](#has-descendant): a concept and everything above it
- [Leaving out the target with includeSelf](#leaving-out-the-target-with-includeself)
- [Limiting the depth with maxLevel](#limiting-the-depth-with-maxlevel)

## Hierarchy search examples

Use an API_URL setting like the one below.

`export API_URL=https://api-evsrest.nci.nih.gov/api/v1`

### Has ancestor

Finds Melanoma and every concept below it in the hierarchy, at any depth. Use this to
search within a subtree, e.g. all kinds of melanoma. This is the same set of concepts as
the `descendantOf=C3224` search parameter.

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C3224"}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### Has descendant

Finds Melanoma and every concept above it, up to the top of the hierarchy. Use this to
find the broader categories a concept belongs to, e.g. "Malignant Neoplasm" and
"Melanocytic Neoplasm".

```
cat << EOF > query.json
{"type": "HasDescendant", "target": "C3224"}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

[Back to Top](#hierarchy-search-with-evsrestapi)

## Leaving out the target with includeSelf

Add `"includeSelf": false` to find only the concepts below (or above) the target.
Leaving `includeSelf` out is the same as `"includeSelf": true`.

### Only the concepts below

Finds every concept below Melanoma, without Melanoma itself.

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C3224", "includeSelf": false}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### Only the concepts above

Finds every concept above Melanoma, without Melanoma itself.

```
cat << EOF > query.json
{"type": "HasDescendant", "target": "C3224", "includeSelf": false}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### PROBLEM: includeSelf not true or false

Here is an example to demonstrate the error that occurs when `includeSelf` is not
`true` or `false`.

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C3224", "includeSelf": "yes"}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

[Back to Top](#hierarchy-search-with-evsrestapi)

## Limiting the depth with maxLevel

Any hierarchy query can add `maxLevel` to stop a number of levels away from the target.
A `maxLevel` of 1 finds the target and its direct children (`HasAncestor`) or direct
parents (`HasDescendant`). With `"includeSelf": false`, it finds the same concepts as the
`/concept/ncit/C3224/children` and `/concept/ncit/C3224/parents` endpoints.

### Direct children

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C3224", "maxLevel": 1, "includeSelf": false}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### Direct parents

```
cat << EOF > query.json
{"type": "HasDescendant", "target": "C3224", "maxLevel": 1, "includeSelf": false}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### PROBLEM: maxLevel less than 1

Here is an example to demonstrate the error that occurs when `maxLevel` is less than 1.

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C3224", "maxLevel": 0}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

[Back to Top](#hierarchy-search-with-evsrestapi)

## Common problems

### PROBLEM: missing target

Here is an example to demonstrate the error that occurs when the query has no `target`.

```
cat << EOF > query.json
{"type": "HasAncestor"}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

### PROBLEM: target matches no concept

Here is an example to demonstrate the error that occurs when no concept has the target
code or name.

```
cat << EOF > query.json
{"type": "HasAncestor", "target": "C9999999"}
EOF

curl -X POST "$API_URL/concept/ncit/search?include=minimal" \
  -H 'Content-type: application/json' \
  --data-binary '@query.json' | jq '.'
```

[Back to Top](#hierarchy-search-with-evsrestapi)
