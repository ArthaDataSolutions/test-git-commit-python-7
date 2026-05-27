# JsonToXml_demo Module Reference

## Purpose

`JsonToXml_demo` is a small Python integration script that converts an invoice represented as a JSON string into an XML document and prints the XML to standard output. It mirrors a simple Boomi-style process with explicit logging around each processing step.

The module is intended as a demonstration of:

- reading configuration from environment variables,
- parsing JSON input,
- transforming structured data into XML, and
- emitting the transformed payload to stdout.

## Data Flow

The module follows a linear transformation pipeline:

1. **Load input JSON**
   - Reads the `INPUT_JSON` environment variable.
   - Falls back to a built-in sample invoice payload if the variable is not set.

2. **Parse JSON**
   - Uses `json.loads()` to convert the input string into a Python dictionary.

3. **Build XML**
   - Creates an `Invoice` root element.
   - Maps top-level invoice fields into child elements:
     - `invoiceId` -> `InvoiceId`
     - `customerName` -> `Customer`
     - `invoiceTotal` -> `Total` text
     - `currency` -> `Total` `currency` attribute
   - Iterates over `lineItems` and creates one `Line` element per item under `Lines`.

4. **Write output**
   - Serializes the XML tree to a Unicode string.
   - Prints the XML string to stdout followed by a newline.

5. **Log progress and failures**
   - Logs the start of each shape-like step.
   - Logs exceptions with stack traces and re-raises them.

## XML Output Shape

A typical output document looks like this:

```xml
<Invoice>
  <InvoiceId>INV-2024-0042</InvoiceId>
  <Customer>Acme Corp</Customer>
  <Total currency="USD">1250.0</Total>
  <Lines>
    <Line sku="WIDGET-A" qty="10" unitPrice="50.0" />
    <Line sku="GADGET-B" qty="5" unitPrice="150.0" />
  </Lines>
</Invoice>
```

Actual formatting is emitted as a compact single-line XML string because `xml.etree.ElementTree.tostring()` is used without pretty-printing.

## Function Reference

| Name | Signature | Description |
|---|---|---|
| `json_to_xml_demo` | `() -> None` | Executes the full job: parse JSON, build XML, and print to stdout. |
| `JsonToXml_demo` | `() -> None` | Wrapper function preserving the original process-style name and delegating to `json_to_xml_demo()`. |

## Configuration / Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `INPUT_JSON` | No | Embedded sample invoice JSON | JSON string containing invoice data to transform. |

### Expected JSON Structure

The script expects a JSON object similar to:

```json
{
  "invoiceId": "INV-2024-0042",
  "customerName": "Acme Corp",
  "invoiceTotal": 1250.00,
  "currency": "USD",
  "lineItems": [
    {"sku": "WIDGET-A", "qty": 10, "unitPrice": 50.00},
    {"sku": "GADGET-B", "qty": 5, "unitPrice": 150.00}
  ]
}
```

### Field Mapping

| JSON Field | XML Target |
|---|---|
| `invoiceId` | `Invoice/InvoiceId` text |
| `customerName` | `Invoice/Customer` text |
| `invoiceTotal` | `Invoice/Total` text |
| `currency` | `Invoice/Total[@currency]` |
| `lineItems[].sku` | `Invoice/Lines/Line[@sku]` |
| `lineItems[].qty` | `Invoice/Lines/Line[@qty]` |
| `lineItems[].unitPrice` | `Invoice/Lines/Line[@unitPrice]` |

## Logging Behavior

The module configures root logging with:

- level: `INFO`
- format: `%(asctime)s %(levelname)s %(name)s %(message)s`

The following major steps are logged:

- job start
- start shape
- JSON parsing
- XML conversion
- stdout printing
- job completion

If an error occurs during parsing, conversion, or output, the module logs the exception with `logger.exception(...)` and re-raises it.

## Error Handling

The script uses broad exception handling around each major stage:

- **Parse JSON string to dict**: catches JSON parsing and related failures.
- **Convert dict to XML**: catches XML construction or unexpected data-shape issues.
- **Print XML to stdout**: catches output stream failures.

In all cases, the original exception is re-raised after logging.

## Usage Example

### Run with the default embedded payload

```bash
python json_to_xml_demo.py
```

### Run with a custom payload

```bash
export INPUT_JSON='{
  "invoiceId": "INV-1001",
  "customerName": "Globex",
  "invoiceTotal": 299.99,
  "currency": "USD",
  "lineItems": [
    {"sku": "ITEM-1", "qty": 2, "unitPrice": 99.99},
    {"sku": "ITEM-2", "qty": 1, "unitPrice": 100.01}
  ]
}'
python json_to_xml_demo.py
```

### Import and call from Python

```python
import os
from json_to_xml_demo import json_to_xml_demo

os.environ["INPUT_JSON"] = '{"invoiceId":"INV-1","customerName":"Acme","invoiceTotal":10,"currency":"USD","lineItems":[]}'
json_to_xml_demo()
```

## Notes

- The module reads `INPUT_JSON` at import time, not at function call time.
- Missing fields are converted to empty strings in the XML output.
- `lineItems` defaults to an empty list if not present.
- Output is written directly to stdout rather than returned from the function.
- The wrapper `JsonToXml_demo()` exists for naming compatibility with the original process identifier.
