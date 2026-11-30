# Kyselykieli

Kyselykielen avulla pelaajatilastoja voi suodattaa merkkijonona annetulla kyselyllä. `parse` palauttaa matcher-olion, jonka voi antaa `Statistics.matches`-metodille.

## Käyttö

```python
from query_builder import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

Kysely valitsee New York Rangersin pelaajat, joilla on vähintään 10 mutta alle 20 maalia. Tehtävän esimerkkidatalla tulos on:

```text
Alexis Lafrenière    NYR          17 + 28 = 45
Jonny Brodzinski     NYR          12 + 7  = 19
Adam Fox             NYR          10 + 51 = 61
```

## Syntaksi

Kysely muodostetaan yhdestä tai useammasta ehdosta. Ehdot yhdistetään `and`- tai `or`-operaattorilla.

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = XXX` | Pelaajan joukkue on täsmälleen `XXX`. | `team = NYR` |
| `<attribuutti> >= <luku>` | Attribuutin arvo on vähintään annettu kokonaisluku. | `goals >= 10` |
| `<attribuutti> < <luku>` | Attribuutin arvo on pienempi kuin annettu kokonaisluku. | `assists < 20` |

Tuetut numeeriset attribuutit ovat `goals`, `assists` ja `points`. Luku voi olla myös negatiivinen kokonaisluku. Joukkueen nimi täsmää kirjainkoon suhteen.

`and` sitoo vahvemmin kuin `or`. Esimerkiksi:

```python
matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)
```

Kysely tulkitaan näin:

```text
(team = PHI and assists >= 10 and goals < 10)
or
(team = EDM and points >= 50)
```

Operaattorit `and` ja `or` voi kirjoittaa myös isoilla kirjaimilla. Niiden ympärillä täytyy olla välilyöntiä. Ehtojen sisällä välilyönnit operaattorin ympärillä ovat valinnaisia. Kyselyn pitää sisältää vähintään yksi ehto. Sulkeita tai `NOT`-operaattoria ei tueta. Virheellinen, tyhjä tai tuntemattoman attribuutin sisältävä kysely nostaa `ValueError`-poikkeuksen.

## Toteutuksen rakenne

Parseri sijaitsee tiedostossa `src/query_builder.py`. Se jakaa kyselyn loogisten operaattorien kohdalta, kokoaa `and`-ehdot yhteen ja käyttää `or`-ryhmien yhdistämiseen `QueryBuilder.one_of`-metodia. Yksittäiset ehdot muunnetaan olemassa oleviksi builder-kutsuiksi:

- `team = NYR` muunnetaan kutsuksi `plays_in("NYR")`.
- `goals >= 10` muunnetaan kutsuksi `has_at_least(10, "goals")`.
- `goals < 20` muunnetaan kutsuksi `has_fewer_than(20, "goals")`.

Näin ehtojen varsinainen vertailulogiikka pysyy olemassa olevissa matchereissa tiedostossa `src/matchers.py`. `QueryBuilder.build()` palauttaa yhden kyselyn `And`-matcherina; vaihtoehtoiset kyselyt yhdistetään `Or`-matcheriksi.

```mermaid
flowchart TD
    text["Kyselymerkkijono"] --> parse["parse(text)"]
    parse --> groups["Jaa OR-ryhmiin"]
    groups --> conditions["Jäsennä ryhmän ehdot"]
    conditions --> builder["QueryBuilder-metodit"]
    builder --> andGroup["build(): AND-ryhmä"]
    andGroup --> combine["one_of(): OR-ryhmien yhdistys"]
    combine --> matcher["Palautettu matcher"]
    matcher --> matches["stats.matches(matcher)"]
```

Esimerkin PHI/EDM-kyselyn matcher-rakenne on:

```mermaid
flowchart TD
    root["And: QueryBuilder.build()"] --> choice["Or: vaihtoehtoiset ryhmät"]
    choice --> phi["And: PHI-ehdot"]
    choice --> edm["And: EDM-ehdot"]
    phi --> phiTeam["PlaysIn(PHI)"]
    phi --> phiAssists["HasAtLeast(10, assists)"]
    phi --> phiGoals["HasFewerThan(10, goals)"]
    edm --> edmTeam["PlaysIn(EDM)"]
    edm --> edmPoints["HasAtLeast(50, points)"]
```

## Testit

Testit käyttävät Pythonin `unittest`-kirjastoa ja synteettisiä pelaajia. Ne tarkistavat ehtojen jäsentämisen, raja-arvot, `and`-operaattorin etusijan, virheelliset kyselyt ja esimerkin tulosterivit. Aja testit `src`-hakemistosta:

```sh
python3 -m unittest discover -s tests -v
```