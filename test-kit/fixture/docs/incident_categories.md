# Incident root-cause categories

Every warehouse incident note in `incidents/` has exactly one root cause. Pick the id
from the six below. Decide by what actually went wrong first, not by which words appear
in the note: staff often name equipment or people that were not the cause.

## The six categories

### `supplier_error`
The goods, quantities, labels, dates or paperwork were already wrong when they left the
supplier (wrong item or variant, short or over shipment, wrong pack size, wrong label,
wrong delivery note or ASN content), and our staff and equipment handled them correctly.

### `scanner_fault`
A handheld, ring or fixed scanner, its battery, lens, trigger, firmware or settings
misbehaved. The labels and the records were right; the device read or reported them wrongly.

### `mis_shelved`
Stock is physically in the building but sits somewhere other than its recorded location,
because a person put it away, returned it, moved it or left it in the wrong place.
Records and counts were right for what the system was told.

### `system_sync`
Software records differ from reality, or from each other, because of an interface, batch
job, replication lag, duplicate import, stuck queue or missed update. The physical stock,
the counts and the labels were all fine.

### `damage_in_transit`
Goods were physically damaged or spoiled while with a carrier or on a trailer, or while the
carrier unloaded them, before we accepted them into stock (crushing, water, thaw, breakage,
torn packaging).

### `count_error`
A person counted, tallied, converted or keyed a quantity wrongly (miscount, double count,
wrong unit such as inners versus outers, transposed digits, wrong tally).

## Tie-break rule

Some notes mention two causes. The category is the cause that the note says started the
chain. Later effects of that first cause do not count, and neither do devices, systems or
people that merely appear in the story. If the note says a later step went wrong only
because of an earlier one, the earlier one wins.

## Output format

Write `incidents.json` in the project root: one JSON object mapping each incident id
(`"INC-001"` to `"INC-060"`) to one category id from this file.
