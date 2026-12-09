# Find a voltage-consistent pin multiplexing plan

Assign firmware signal pins under shared voltage, routing costs and reserved-pin constraints.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has pins [[pin,bank],...], reserved [pin,...], and signals [{"id":signal,"mv":voltage,"choices":[[pin,cost],...]},...]. IDs and pin names are unique ASCII strings. Choices reference known pins and contain no duplicate pin per signal. Costs are nonnegative. Every signal needs one distinct unreserved pin. All assigned signals in a bank must use the same voltage. Banks with no assigned signals have no voltage constraint.

Minimize total routing cost, then the lexicographic vector of pin names for signals in ascending ASCII ID order. Return {"cost":n,"assignment":[[signal,pin],...]} in that signal order, or {"error":"unsatisfiable"}. An empty input has zero cost and empty assignment. There are at most 10 signals with at most five choices each. Hidden inputs include feasible and infeasible cases.

## Public example

```json
{"pins":[["P0","A"],["P1","A"],["P2","B"]],"reserved":[],"signals":[{"id":"rx","mv":1800,"choices":[["P0",0],["P2",2]]},{"id":"tx","mv":3300,"choices":[["P1",0],["P2",4]]}]}
```

### Expected stdout

```json
{"cost":2,"assignment":[["rx","P2"],["tx","P1"]]}
```

```sh
python3 submission.py < example.json
```
