import csv
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, DCTERMS, FOAF, PROV, TIME

SOSA = Namespace("http://www.w3.org/ns/sosa/")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sailmt.csv"
OUT = ROOT / "data" / "sailmt.ttl"
ISSUES = ROOT / "data" / "issues.log"
SHAPES = ROOT / "src" / "shacl.ttl"

EX = Namespace("http://example.org/sagres/")

# Features of interest
ATMOSPHERE, SEA, SHIP = EX.atmosphere, EX["sea-water"], EX["nrp-sagres"]

COLUMNS = {
    6: ("pressure-qnh", ATMOSPHERE, "num"),
    7: ("air-temperature-dry", ATMOSPHERE, "num"),
    8: ("air-temperature-wet", ATMOSPHERE, "num"),
    9: ("dew-point", ATMOSPHERE, "num"),
    10: ("relative-humidity", ATMOSPHERE, "num"),
    11: ("water-temperature-bucket", SEA, "num"),
    12: ("water-temperature-hull", SEA, "num"),
    13: ("wind-direction", ATMOSPHERE, "num"),
    14: ("wind-speed", ATMOSPHERE, "num"),
    15: ("wind-force", ATMOSPHERE, "num"),
    16: ("wave-direction", SEA, "text"),
    17: ("wave-height", SEA, "num"),
    18: ("visibility", ATMOSPHERE, "text"),
    19: ("cloud-cover", ATMOSPHERE, "text"),
    20: ("precipitation", ATMOSPHERE, "text"),
    21: ("odometer-trip1", SHIP, "num"),
    22: ("odometer-trip2", SHIP, "num"),
    23: ("odometer-c-plath", SHIP, "num"),
    24: ("odometer-skipper", SHIP, "num"),
}


def main():
    g = Graph()
    g.bind("ex", EX)
    g.bind("sosa", SOSA)
    g.bind("time", TIME)

    # Dataset metadata
    ds = EX.dataset
    g.add((ds, RDF.type, DCAT.Dataset))
    g.add((ds, DCTERMS.title, Literal("Sagres ship corrected meteorological data 2020", lang="en")))
    g.add((ds, DCTERMS.issued, Literal("2023-11-23T10:17:00Z", datatype=XSD.dateTimeStamp)))

    creator = EX["person/susana-barbosa"]
    g.add((ds, DCTERMS.creator, creator))
    g.add((creator, RDF.type, FOAF.Person))
    g.add((creator, FOAF.name, Literal("Susana Barbosa")))

    atlantic = URIRef("http://www.wikidata.org/entity/Q97")  # Atlantic Ocean
    g.add((ds, DCTERMS.spatial, atlantic))
    g.add((atlantic, RDF.type, DCTERMS.Location))

    lic = URIRef("https://creativecommons.org/licenses/by/4.0/")
    g.add((ds, DCTERMS.license, lic))
    g.add((lic, RDF.type, DCTERMS.LicenseDocument))

    voyage = EX["activity/voyage-2020"]
    g.add((ds, PROV.wasGeneratedBy, voyage))
    g.add((voyage, RDF.type, PROV.Activity))
    g.add((voyage, PROV.wasAssociatedWith, SHIP))
    g.add((SHIP, RDF.type, SOSA.Platform))
    g.add((SHIP, RDF.type, PROV.Agent))

    # One sensor / observable property / observation collection per column
    for foi in (ATMOSPHERE, SEA, SHIP):
        g.add((foi, RDF.type, SOSA.FeatureOfInterest))
    for name, foi, _ in COLUMNS.values():
        sensor, prop, coll = EX[f"sensor/{name}"], EX[f"property/{name}"], EX[f"column/{name}"]
        g.add((sensor, RDF.type, SOSA.Sensor))
        g.add((prop, RDF.type, SOSA.ObservableProperty))
        g.add((coll, RDF.type, SOSA.ObservationCollection))
        g.add((SHIP, SOSA.hosts, sensor))
        g.add((sensor, SOSA.isHostedBy, SHIP))
        g.add((sensor, SOSA.observes, prop))
        g.add((prop, SOSA.isObservedBy, sensor))
        g.add((foi, SOSA.hasProperty, prop))
        g.add((prop, SOSA.isPropertyOf, foi))
        g.add((foi, SOSA.isFeatureOfInterestOf, coll))
        g.add((ds, DCTERMS.hasPart, coll))
        g.add((coll, SOSA.madeBySensor, sensor))
        g.add((coll, SOSA.observedProperty, prop))
        g.add((coll, SOSA.hasFeatureOfInterest, foi))

    # Observations, one per non-empty cell
    issues = []
    with open(SRC, encoding="utf-8", errors="replace") as f:
        for line, row in enumerate(csv.reader(f), start=1):
            hh, mm = row[1].split(":")
            stamp = f"{row[0]}T{int(hh):02d}:{mm}:00Z"
            instant = EX[f"time/{stamp}"]
            g.add((instant, RDF.type, TIME.Instant))
            g.add((instant, RDF.type, TIME.TemporalEntity))
            g.add((instant, TIME.inXSDDateTimeStamp, Literal(stamp, datatype=XSD.dateTimeStamp)))

            for col, (name, _, kind) in COLUMNS.items():
                value = row[col].strip()
                if value in ("", "NA", "-"):
                    continue
                if kind == "num":
                    try:
                        float(value)
                    except ValueError:
                        issues.append(f"line {line}, column {col + 1} ({name}): {value!r}")
                        continue
                    result = Literal(value, datatype=XSD.decimal)
                else:
                    result = Literal(value)

                obs = EX[f"observation/{name}/{line}"]
                g.add((obs, RDF.type, SOSA.Observation))
                g.add((EX[f"column/{name}"], SOSA.hasMember, obs))
                g.add((obs, SOSA.hasSimpleResult, result))
                g.add((obs, SOSA.phenomenonTime, instant))

    ISSUES.write_text("\n".join(issues) + "\n", encoding="utf-8")
    print(f"{len(issues)} values skipped, see {ISSUES.name}")

    conforms, _, report = validate(g, shacl_graph=str(SHAPES))
    if not conforms:
        print(report)
        sys.exit("SHACL validation failed")

    g.serialize(OUT, format="turtle")
    print(f"Wrote {len(g)} triples to {OUT.name}")


if __name__ == "__main__":
    main()
