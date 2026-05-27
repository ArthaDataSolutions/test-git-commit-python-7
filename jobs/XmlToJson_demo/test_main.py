import importlib
import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest
from lxml import etree


MODULE_NAME = "xmltojson_demo"


@pytest.fixture
def module_under_test():
    """Import the target module with a controlled environment value."""
    if MODULE_NAME in sys.modules:
        del sys.modules[MODULE_NAME]
    with patch.dict(os.environ, {"INPUT_XML": "<ShipmentNotifications></ShipmentNotifications>"}, clear=False):
        module = importlib.import_module(MODULE_NAME)
    return module


@pytest.fixture
def sample_xml():
    """Provide a representative XML payload with two shipments."""
    return """<ShipmentNotifications>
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
</ShipmentNotifications>"""


@pytest.fixture
def sample_shipment_elements(sample_xml):
    """Create parsed Shipment elements for mapping tests."""
    root = etree.fromstring(sample_xml.encode("utf-8"))
    return root.findall(".//Shipment")


def test_parse_xml_string_to_element_tree_returns_all_shipment_elements(module_under_test, sample_xml):
    """It should parse valid XML and return all Shipment elements."""
    result = module_under_test.parse_xml_string_to_element_tree(sample_xml)

    assert len(result) == 2
    assert all(element.tag == "Shipment" for element in result)
    assert result[0].findtext("ShipmentId") == "SHP-88901"
    assert result[1].findtext("ShipmentId") == "SHP-88902"


def test_parse_xml_string_to_element_tree_returns_empty_list_when_no_shipments(module_under_test):
    """It should return an empty list when the XML contains no Shipment nodes."""
    xml_without_shipments = "<ShipmentNotifications></ShipmentNotifications>"

    result = module_under_test.parse_xml_string_to_element_tree(xml_without_shipments)

    assert result == []


def test_parse_xml_string_to_element_tree_raises_and_logs_for_invalid_xml(module_under_test):
    """It should re-raise parsing errors and log the exception for malformed XML."""
    invalid_xml = "<ShipmentNotifications><Shipment></ShipmentNotifications>"

    with patch.object(module_under_test.logger, "exception") as mock_exception:
        with pytest.raises(Exception):
            module_under_test.parse_xml_string_to_element_tree(invalid_xml)

    mock_exception.assert_called_once()
    assert "Parse XML string to element tree" in mock_exception.call_args[0][0]


def test_convert_each_shipment_element_to_json_object_maps_fields_correctly(module_under_test, sample_shipment_elements):
    """It should map each Shipment XML element into the expected JSON object structure."""
    result = module_under_test.convert_each_shipment_element_to_json_object(sample_shipment_elements)

    assert result == [
        {
            "shipmentId": "SHP-88901",
            "orderId": "ORD-2024-0042",
            "carrierCode": "FEDEX",
            "trackingNumber": "7489203847561",
            "status": "IN_TRANSIT",
            "estimatedDelivery": "2024-12-20",
        },
        {
            "shipmentId": "SHP-88902",
            "orderId": "ORD-2024-0043",
            "carrierCode": "UPS",
            "trackingNumber": "1Z999AA10123456784",
            "status": "DELIVERED",
            "estimatedDelivery": "2024-12-18",
        },
    ]


def test_convert_each_shipment_element_to_json_object_returns_empty_list_for_no_elements(module_under_test):
    """It should return an empty list when given no Shipment elements."""
    result = module_under_test.convert_each_shipment_element_to_json_object([])

    assert result == []


def test_convert_each_shipment_element_to_json_object_sets_missing_fields_to_none(module_under_test):
    """It should map missing child elements to None values in the JSON output."""
    xml = """<Shipment>
        <ShipmentId>SHP-100</ShipmentId>
        <OrderId>ORD-100</OrderId>
    </Shipment>"""
    shipment = etree.fromstring(xml.encode("utf-8"))

    result = module_under_test.convert_each_shipment_element_to_json_object([shipment])

    assert result == [
        {
            "shipmentId": "SHP-100",
            "orderId": "ORD-100",
            "carrierCode": None,
            "trackingNumber": None,
            "status": None,
            "estimatedDelivery": None,
        }
    ]


def test_convert_each_shipment_element_to_json_object_raises_and_logs_when_element_access_fails(module_under_test):
    """It should re-raise and log errors when an invalid shipment-like object is provided."""
    bad_shipment = MagicMock()
    bad_shipment.findtext.side_effect = RuntimeError("findtext failed")

    with patch.object(module_under_test.logger, "exception") as mock_exception:
        with pytest.raises(RuntimeError, match="findtext failed"):
            module_under_test.convert_each_shipment_element_to_json_object([bad_shipment])

    mock_exception.assert_called_once()
    assert "Convert each Shipment element to JSON object" in mock_exception.call_args[0][0]


def test_print_json_array_to_stdout_prints_formatted_json(module_under_test, capsys):
    """It should print the JSON array to stdout in valid JSON format."""
    records = [{"shipmentId": "SHP-1", "status": "DELIVERED"}]

    module_under_test.print_json_array_to_stdout(records)

    captured = capsys.readouterr()
    assert json.loads(captured.out) == records
    assert captured.out.startswith("[\n")


def test_print_json_array_to_stdout_prints_empty_array_for_empty_input(module_under_test, capsys):
    """It should print an empty JSON array when given no records."""
    module_under_test.print_json_array_to_stdout([])

    captured = capsys.readouterr()
    assert json.loads(captured.out) == []


def test_print_json_array_to_stdout_raises_and_logs_when_print_fails(module_under_test):
    """It should re-raise and log exceptions when stdout printing fails."""
    with patch("builtins.print", side_effect=OSError("stdout unavailable")):
        with patch.object(module_under_test.logger, "exception") as mock_exception:
            with pytest.raises(OSError, match="stdout unavailable"):
                module_under_test.print_json_array_to_stdout([{"shipmentId": "SHP-1"}])

    mock_exception.assert_called_once()
    assert "Print JSON array to stdout" in mock_exception.call_args[0][0]


def test_xmltojson_demo_executes_pipeline_in_order(module_under_test):
    """It should orchestrate parsing, conversion, and printing in the expected order."""
    shipment_elements = [MagicMock()]
    json_records = [{"shipmentId": "SHP-1"}]

    with patch.object(module_under_test, "parse_xml_string_to_element_tree", return_value=shipment_elements) as mock_parse, \
         patch.object(module_under_test, "convert_each_shipment_element_to_json_object", return_value=json_records) as mock_convert, \
         patch.object(module_under_test, "print_json_array_to_stdout") as mock_print:
        module_under_test.XmlToJson_demo()

    mock_parse.assert_called_once_with(module_under_test.input_xml)
    mock_convert.assert_called_once_with(shipment_elements)
    mock_print.assert_called_once_with(json_records)


def test_xmltojson_demo_propagates_error_when_parse_step_fails(module_under_test):
    """It should stop execution and propagate the exception if parsing fails."""
    with patch.object(module_under_test, "parse_xml_string_to_element_tree", side_effect=ValueError("bad xml")) as mock_parse, \
         patch.object(module_under_test, "convert_each_shipment_element_to_json_object") as mock_convert, \
         patch.object(module_under_test, "print_json_array_to_stdout") as mock_print:
        with pytest.raises(ValueError, match="bad xml"):
            module_under_test.XmlToJson_demo()

    mock_parse.assert_called_once_with(module_under_test.input_xml)
    mock_convert.assert_not_called()
    mock_print.assert_not_called()


def test_xmltojson_demo_propagates_error_when_conversion_step_fails(module_under_test):
    """It should not print output and should propagate the exception if conversion fails."""
    shipment_elements = [MagicMock()]

    with patch.object(module_under_test, "parse_xml_string_to_element_tree", return_value=shipment_elements) as mock_parse, \
         patch.object(module_under_test, "convert_each_shipment_element_to_json_object", side_effect=RuntimeError("mapping failed")) as mock_convert, \
         patch.object(module_under_test, "print_json_array_to_stdout") as mock_print:
        with pytest.raises(RuntimeError, match="mapping failed"):
            module_under_test.XmlToJson_demo()

    mock_parse.assert_called_once_with(module_under_test.input_xml)
    mock_convert.assert_called_once_with(shipment_elements)
    mock_print.assert_not_called()


def test_xmltojson_demo_propagates_error_when_print_step_fails(module_under_test):
    """It should propagate the exception from the print step after successful parse and conversion."""
    shipment_elements = [MagicMock()]
    json_records = [{"shipmentId": "SHP-1"}]

    with patch.object(module_under_test, "parse_xml_string_to_element_tree", return_value=shipment_elements) as mock_parse, \
         patch.object(module_under_test, "convert_each_shipment_element_to_json_object", return_value=json_records) as mock_convert, \
         patch.object(module_under_test, "print_json_array_to_stdout", side_effect=OSError("print failed")) as mock_print:
        with pytest.raises(OSError, match="print failed"):
            module_under_test.XmlToJson_demo()

    mock_parse.assert_called_once_with(module_under_test.input_xml)
    mock_convert.assert_called_once_with(shipment_elements)
    mock_print.assert_called_once_with(json_records)
