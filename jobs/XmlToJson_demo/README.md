# XmlToJson_demo Module Reference

## Purpose

`XmlToJson_demo` is a small ETL-style Python module that converts shipment notification XML into a JSON array and prints the result to standard output. It is structured as a simple pipeline with logging around each processing stage.

The module is intended to:

- Read XML input from an environment variable or a built-in sample payload.
- Parse the XML and extract `<Shipment>` elements.
- Map each shipment into a JSON-compatible dictionary.
- Emit the final JSON array to stdout.

## Data Flow

The module processes data in the following sequence:

1. **Configuration load**
   - At import time, the module reads `INPUT_XML` from the environment.
   - If `INPUT_XML` is not set, a default sample XML payload is used.

2. **XML parsing**
   - `parse_xml_string_to_element_tree()` parses the XML string with `lxml.etree.fromstring()`.
   - It extracts all `.//Shipment` elements.

3. **Record mapping**
   - `convert_each_shipment_element_to_json_object()` transforms each XML element into a Python dictionary.
   - XML tags are mapped to camelCase JSON keys.

4. **Output**
   - `print_json_array_to_stdout()` serializes the list of dictionaries with `json.dumps(..., indent=2)`.
   - The JSON array is printed to stdout.

5. **Job orchestration**
   - `XmlToJson_demo()` coordinates the full flow and logs start/completion events.

## Function Reference

| Name | Signature | Description |
|---|---|---|
| `parse_xml_string_to_element_tree` | `(xml_string: str) -> List[etree._Element]` | Parses an XML string and returns all `Shipment` elements. |
| `convert_each_shipment_element_to_json_object` | `(shipment_elements: List[etree._Element]) -> List[Dict[str, Any]]` | Maps shipment XML elements into JSON-serializable dictionaries. |
| `print_json_array_to_stdout` | `(json_records: List[Dict[str, Any]]) -> None` | Prints the shipment records as a formatted JSON array. |
| `XmlToJson_demo` | `() -> None` | Runs the full XML-to-JSON conversion job. |

## XML-to-JSON Field Mapping

The transformation uses the following field mapping:

| XML Element | JSON Key |
|---|---|
| `ShipmentId` | `shipmentId` |
| `OrderId` | `orderId` |
| `CarrierCode` | `carrierCode` |
| `TrackingNumber` | `trackingNumber` |
| `Status` | `status` |
| `EstimatedDelivery` | `estimatedDelivery` |

## Configuration and Environment Variables

### `INPUT_XML`

- **Purpose:** Supplies the XML payload to process.
- **Type:** String
- **Required:** No
- **Default:** A built-in sample `<ShipmentNotifications>` XML document containing two shipments.

### Logging

The module configures logging globally using:

- **Level:** `INFO`
- **Format:** `%(asctime)s %(levelname)s %(name)s %(message)s`

Because `logging.basicConfig(...)` is executed at import time, importing this module may affect application-wide logging configuration in some environments.

## Error Handling

Each processing function wraps its logic in a `try/except` block that:

- Logs the exception with `logger.exception(...)`
- Re-raises the original exception

This preserves stack traces and allows tests or callers to validate error propagation.

## Notes and Operational Considerations

- The module uses `lxml.etree.fromstring()` directly on the input XML.
- It does not perform schema validation or business-rule validation.
- Missing XML child elements result in `None` values in the output JSON because `findtext()` returns `None` when a tag is absent.
- The environment variable is read once at import time, so changing `INPUT_XML` later will not update `input_xml` unless the module is reloaded.

## Usage Example

### Run with the built-in sample payload

```python
from xml_to_json_demo import XmlToJson_demo

XmlToJson_demo()
```

Example output:

```json
[
  {
    "shipmentId": "SHP-88901",
    "orderId": "ORD-2024-0042",
    "carrierCode": "FEDEX",
    "trackingNumber": "7489203847561",
    "status": "IN_TRANSIT",
    "estimatedDelivery": "2024-12-20"
  },
  {
    "shipmentId": "SHP-88902",
    "orderId": "ORD-2024-0043",
    "carrierCode": "UPS",
    "trackingNumber": "1Z999AA10123456784",
    "status": "DELIVERED",
    "estimatedDelivery": "2024-12-18"
  }
]
```

### Run with a custom XML payload

```python
import os
from xml_to_json_demo import XmlToJson_demo

os.environ["INPUT_XML"] = """
<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-10001</ShipmentId>
    <OrderId>ORD-10001</OrderId>
    <CarrierCode>DHL</CarrierCode>
    <TrackingNumber>TRACK-123</TrackingNumber>
    <Status>SHIPPED</Status>
    <EstimatedDelivery>2025-01-15</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>
"""

# Note: because INPUT_XML is read at import time in the module,
# set the environment variable before importing the module in real usage.
XmlToJson_demo()
```

### Use the lower-level functions directly

```python
from xml_to_json_demo import (
    parse_xml_string_to_element_tree,
    convert_each_shipment_element_to_json_object,
)

xml_payload = """
<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-10001</ShipmentId>
    <OrderId>ORD-10001</OrderId>
    <CarrierCode>DHL</CarrierCode>
    <TrackingNumber>TRACK-123</TrackingNumber>
    <Status>SHIPPED</Status>
    <EstimatedDelivery>2025-01-15</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>
"""

shipments = parse_xml_string_to_element_tree(xml_payload)
records = convert_each_shipment_element_to_json_object(shipments)
print(records)
```

## Execution Entry Point

When the module is executed as a script, it runs:

```python
if __name__ == "__main__":
    XmlToJson_demo()
```

This makes the file usable both as an importable module and as a standalone script.