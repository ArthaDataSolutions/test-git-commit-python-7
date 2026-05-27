"""Convert an invoice JSON payload into XML and print the result to stdout.

This module implements a small Boomi-style integration demo that reads an invoice
payload from the ``INPUT_JSON`` environment variable, parses it into a Python
mapping, transforms the data into an XML document, and writes the XML to
standard output.

The process is intentionally linear and logs each major shape-like step:

1. Read the input JSON string.
2. Parse the JSON into a dictionary.
3. Map invoice fields and line items into XML elements and attributes.
4. Print the generated XML to stdout.

Environment Variables:
    INPUT_JSON: JSON string representing an invoice payload. If not provided,
        a default sample invoice is used.

Outputs:
    XML text written to stdout.
"""

import json
import logging
import os
import sys
from typing import Any, Dict
from xml.etree.ElementTree import Element, SubElement, tostring


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

# Environment variables
INPUT_JSON = os.environ.get(
    "INPUT_JSON",
    '{\n  "invoiceId": "INV-2024-0042",\n  "customerName": "Acme Corp",\n  "invoiceTotal": 1250.00,\n  "currency": "USD",\n  "lineItems": [\n    {"sku": "WIDGET-A", "qty": 10, "unitPrice": 50.00},\n    {"sku": "GADGET-B", "qty": 5, "unitPrice": 150.00}\n  ]\n}',
)


def json_to_xml_demo() -> None:
    """Run the JSON-to-XML invoice transformation job.

    This function executes the full integration flow for the demo process. It
    reads the JSON payload from the module-level ``INPUT_JSON`` value, parses it
    into a dictionary, constructs an XML invoice document, and writes the XML
    string to standard output.

    The generated XML has the following high-level structure:

    - ``Invoice`` root element
    - ``InvoiceId`` child element
    - ``Customer`` child element
    - ``Total`` child element with a ``currency`` attribute
    - ``Lines`` container with repeated ``Line`` elements for each line item

    Logging is emitted before each major processing step. If parsing,
    transformation, or output fails, the exception is logged and re-raised.

    Raises:
        Exception: Re-raises any exception encountered during JSON parsing, XML
            construction, or stdout writing.
    """
    logger.info("Job started: JsonToXml_demo")

    logger.info("Shape start: Start")
    json_string = INPUT_JSON

    logger.info("Shape start: Parse JSON string to dict")
    try:
        invoice_data: Dict[str, Any] = json.loads(json_string)
    except Exception as exc:
        logger.exception("Failed in shape 'Parse JSON string to dict'")
        raise

    logger.info("Shape start: Convert dict to XML")
    try:
        invoice_element = Element("Invoice")

        invoice_id_element = SubElement(invoice_element, "InvoiceId")
        invoice_id_element.text = str(invoice_data.get("invoiceId", ""))

        customer_element = SubElement(invoice_element, "Customer")
        customer_element.text = str(invoice_data.get("customerName", ""))

        total_element = SubElement(invoice_element, "Total")
        total_element.text = str(invoice_data.get("invoiceTotal", ""))
        total_element.set("currency", str(invoice_data.get("currency", "")))

        lines_element = SubElement(invoice_element, "Lines")

        # Map each line item to a repeated Line element with attributes.
        for line_item in invoice_data.get("lineItems", []):
            line_element = SubElement(lines_element, "Line")
            line_element.set("sku", str(line_item.get("sku", "")))
            line_element.set("qty", str(line_item.get("qty", "")))
            line_element.set("unitPrice", str(line_item.get("unitPrice", "")))

        xml_output = tostring(invoice_element, encoding="unicode")
    except Exception as exc:
        logger.exception("Failed in shape 'Convert dict to XML'")
        raise

    logger.info("Shape start: Print XML to stdout")
    try:
        sys.stdout.write(xml_output + "\n")
        sys.stdout.flush()
    except Exception as exc:
        logger.exception("Failed in shape 'Print XML to stdout'")
        raise

    logger.info("Job completed: JsonToXml_demo")


def JsonToXml_demo() -> None:
    """Invoke the main JSON-to-XML demo job.

    This wrapper preserves the process-style naming convention used by the
    source integration while delegating execution to ``json_to_xml_demo()``.

    Returns:
        None: This function returns no value.
    """
    json_to_xml_demo()


if __name__ == "__main__":
    json_to_xml_demo()