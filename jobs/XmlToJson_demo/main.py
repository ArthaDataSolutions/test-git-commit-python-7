"""Process: XmlToJson_demo.

Source: Boomi.

This module converts an embedded shipment notification XML payload into a JSON
array and prints the result to standard output. The XML input is read from the
``INPUT_XML`` environment variable when available; otherwise, a built-in sample
payload is used.

The processing flow is:

1. Read the XML input string.
2. Parse the XML into an element tree and collect ``Shipment`` elements.
3. Map each shipment element into a JSON-serializable dictionary.
4. Print the resulting JSON array to stdout.

Inputs:
    Embedded XML string.

Outputs:
    JSON array printed to stdout.
"""

import json
import logging
import os
from typing import Any, Dict, List

from lxml import etree

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)

input_xml = os.environ.get(
    "INPUT_XML",
    """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-88901</ShipmentId>
    <OrderId>ORD-2024-0042</OrderId>
    <CarrierCode>FEDEX</CarrierCode>
    <TrackingNumber>7489203847561</TrackingNumber>
    <Status>IN_TRANSIT</Status>
    <EstimatedDelivery>2024-12-20</EstimatedDelivery>
  </Shipment>
  <Shipment>
    <ShipmentId>SHP-88902</ShipmentId>
    <OrderId>ORD-2024-0043</OrderId>
    <CarrierCode>UPS</CarrierCode>
    <TrackingNumber>1Z999AA10123456784</TrackingNumber>
    <Status>DELIVERED</Status>
    <EstimatedDelivery>2024-12-18</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>""",
)


def parse_xml_string_to_element_tree(xml_string: str) -> List[etree._Element]:
    """Parse an XML string and extract all ``Shipment`` elements.

    This function represents the XML parsing stage of the ETL flow. It converts
    the provided XML string into an lxml element tree, finds all descendant
    ``Shipment`` nodes, and returns them as a list for downstream mapping.

    Args:
        xml_string: The XML document as a Unicode string.

    Returns:
        A list of lxml element objects corresponding to each ``Shipment`` node
        found in the XML document.

    Raises:
        Exception: Propagates any parsing or XML-processing exception raised by
            ``lxml.etree.fromstring`` or subsequent tree traversal.
    """
    logger.info("Starting shape: Parse XML string to element tree")
    try:
        root = etree.fromstring(xml_string.encode("utf-8"))
        shipment_elements = root.findall(".//Shipment")
        logger.info("Parsed XML successfully; found %s Shipment elements", len(shipment_elements))
        return shipment_elements
    except Exception as exc:
        logger.exception("Error in connector/shape 'Parse XML string to element tree': %s", exc)
        raise


def convert_each_shipment_element_to_json_object(
    shipment_elements: List[etree._Element],
) -> List[Dict[str, Any]]:
    """Convert ``Shipment`` XML elements into JSON-serializable dictionaries.

    Each shipment element is mapped field-by-field from the source XML schema to
    the target JSON structure defined by the process. Missing child elements are
    represented as ``None`` because ``findtext`` returns ``None`` when a tag is
    not present.

    Args:
        shipment_elements: A list of lxml elements, where each element
            represents a single ``Shipment`` node.

    Returns:
        A list of dictionaries ready for JSON serialization. Each dictionary
        contains the keys ``shipmentId``, ``orderId``, ``carrierCode``,
        ``trackingNumber``, ``status``, and ``estimatedDelivery``.

    Raises:
        Exception: Propagates any unexpected error encountered while iterating
            over elements or reading child text values.
    """
    logger.info("Starting shape: Convert each Shipment element to JSON object")
    try:
        json_records: List[Dict[str, Any]] = []
        for shipment in shipment_elements:
            # Map source XML element names to target JSON field names from the Boomi map definition.
            json_record = {
                "shipmentId": shipment.findtext("ShipmentId"),
                "orderId": shipment.findtext("OrderId"),
                "carrierCode": shipment.findtext("CarrierCode"),
                "trackingNumber": shipment.findtext("TrackingNumber"),
                "status": shipment.findtext("Status"),
                "estimatedDelivery": shipment.findtext("EstimatedDelivery"),
            }
            json_records.append(json_record)
        logger.info("Mapped %s Shipment elements to JSON objects", len(json_records))
        return json_records
    except Exception as exc:
        logger.exception("Error in connector/shape 'Convert each Shipment element to JSON object': %s", exc)
        raise


def print_json_array_to_stdout(json_records: List[Dict[str, Any]]) -> None:
    """Serialize shipment records as formatted JSON and print them to stdout.

    This function is the output stage of the process. It converts the provided
    list of dictionaries into a human-readable JSON array using indentation and
    writes the result to standard output.

    Args:
        json_records: A list of JSON-serializable shipment dictionaries.

    Returns:
        None.

    Raises:
        Exception: Propagates any serialization or output error raised during
            JSON encoding or printing.
    """
    logger.info("Starting shape: Print JSON array to stdout")
    try:
        print(json.dumps(json_records, indent=2))
        logger.info("Printed JSON array to stdout successfully")
    except Exception as exc:
        logger.exception("Error in connector/shape 'Print JSON array to stdout': %s", exc)
        raise


def XmlToJson_demo() -> None:
    """Run the end-to-end XML-to-JSON conversion job.

    This orchestration function executes the full process in sequence:

    1. Log job start.
    2. Parse the configured XML input into shipment elements.
    3. Convert shipment elements into JSON-ready dictionaries.
    4. Print the resulting JSON array to stdout.
    5. Log job completion.

    The function relies on the module-level ``input_xml`` value, which is loaded
    from the ``INPUT_XML`` environment variable at import time or falls back to
    a built-in sample payload.

    Returns:
        None.

    Raises:
        Exception: Propagates any exception raised by the parsing, mapping, or
            output stages.
    """
    logger.info("Job started: XmlToJson_demo")

    logger.info("Start shape: Start")
    shipment_elements = parse_xml_string_to_element_tree(input_xml)
    json_records = convert_each_shipment_element_to_json_object(shipment_elements)
    print_json_array_to_stdout(json_records)

    logger.info("Job completed: XmlToJson_demo")


if __name__ == "__main__":
    XmlToJson_demo()