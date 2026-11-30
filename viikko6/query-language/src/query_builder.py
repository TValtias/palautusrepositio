import re

from matchers import All, And, HasAtLeast, HasFewerThan, Or, PlaysIn


class QueryBuilder:
    def __init__(self, matchers=()):
        self._matchers = tuple(matchers)

    def _with_matcher(self, matcher):
        return QueryBuilder(self._matchers + (matcher,))

    def plays_in(self, team):
        return self._with_matcher(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._with_matcher(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._with_matcher(HasFewerThan(value, attr))

    def one_of(self, *queries):
        return self._with_matcher(Or(*(query.build() for query in queries)))

    def build(self):
        if not self._matchers:
            return All()

        return And(*self._matchers)


def _add_condition(query, condition):
    team_match = re.fullmatch(r"team\s*=\s*([A-Za-z0-9]+)", condition)
    if team_match:
        return query.plays_in(team_match.group(1))

    attribute_match = re.fullmatch(
        r"([a-z]+)\s*(>=|<)\s*(-?\d+)", condition
    )
    if not attribute_match:
        raise ValueError(f"Invalid query condition: {condition}")

    attribute, operator, value = attribute_match.groups()
    if attribute not in ("goals", "assists", "points"):
        raise ValueError(f"Unknown player attribute: {attribute}")

    if operator == ">=":
        return query.has_at_least(int(value), attribute)

    return query.has_fewer_than(int(value), attribute)


def parse(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Query must be a non-empty string")

    parts = re.split(r"\s+(and|or)\s+", text.strip(), flags=re.IGNORECASE)
    queries = [QueryBuilder()]

    for index in range(0, len(parts), 2):
        condition = parts[index].strip()
        if not condition:
            raise ValueError("Query contains an empty condition")

        queries[-1] = _add_condition(queries[-1], condition)

        if index + 1 < len(parts) and parts[index + 1].lower() == "or":
            queries.append(QueryBuilder())

    if len(queries) == 1:
        return queries[0].build()

    return QueryBuilder().one_of(*queries).build()
