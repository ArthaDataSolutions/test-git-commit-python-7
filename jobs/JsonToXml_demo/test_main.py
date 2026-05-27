import importlib
import json
import sys
from unittest.mock import MagicMock, patch

import pytest


MODULE_NAME = "JsonToXml_demo"


def load_module():
    """Import and return the target module."""
    if MODULE_NAME in sys.modules:
        return importlib.reload(sys.modules[MODULE_NAME])
    return importlib.import_module(MODULE_NAME)


@pytest.fixture
def module():
    """Provide a freshly imported module for each test."""
    return load_module()


@pytest.fixture
def sample_invoice_json():
    """Provide a representative invoice JSON payload."""
    return json.dumps(
        {
            "invoiceId": "INV-1001",
            "customerName": "Test Customer",
            "invoiceTotal": 99.95,
            "currency": "USD",
            "lineItems": [
                {"sku": "SKU-1", "qty": 2, "unitPrice": 10.5},
                {"sku": "SKU-2", "qty": 1, "unitPrice": 78.95},
            ],
        }
    )


@pytest.fixture
def stdout_mocks(module):
    """Mock stdout write and flush operations."""
    with patch.object(module.sys.stdout, "write") as mock_write, patch.object(
        module.sys.stdout, "flush"
    ) as mock_flush:
        yield mock_write, mock_flush


def test_json_to_xml_demo_happy_path_writes_expected_xml(module, sample_invoice_json, stdout_mocks):
    """It converts valid invoice JSON into the expected XML and writes it to stdout."""
    mock_write, mock_flush = stdout_mocks

    with patch.object(module, "INPUT_JSON", sample_invoice_json):
        module.json_to_xml_demo()

    expected_xml = (
        '<Invoice><InvoiceId>INV-1001</InvoiceId><Customer>Test Customer</Customer>'
        '<Total currency="USD">99.95</Total><Lines>'
        '<Line sku="SKU-1" qty="2" unitPrice="10.5" />'
        '<Line sku="SKU-2" qty="1" unitPrice="78.95" />'
        '</Lines></Invoice>\n'
    )
    mock_write.assert_called_once_with(expected_xml)
    mock_flush.assert_called_once_with()


def test_json_to_xml_demo_with_empty_line_items_outputs_empty_lines_element(module, stdout_mocks):
    """It renders an empty Lines element when lineItems is an empty list."""
    mock_write, mock_flush = stdout_mocks
    payload = json.dumps(
        {
            "invoiceId": "INV-EMPTY",
            "customerName": "No Lines Inc",
            "invoiceTotal": 0,
            "currency": "USD",
            "lineItems": [],
        }
    )

    with patch.object(module, "INPUT_JSON", payload):
        module.json_to_xml_demo()

    expected_xml = (
        '<Invoice><InvoiceId>INV-EMPTY</InvoiceId><Customer>No Lines Inc</Customer>'
        '<Total currency="USD">0</Total><Lines /></Invoice>\n'
    )
    mock_write.assert_called_once_with(expected_xml)
    mock_flush.assert_called_once_with()


@pytest.mark.parametrize(
    "payload, expected_xml",
    [
        (
            json.dumps({}),
            '<Invoice><InvoiceId /><Customer /><Total currency="" /><Lines /></Invoice>\n',
        ),
        (
            json.dumps(
                {
                    "invoiceId": "INV-PARTIAL",
                    "customerName": "Partial Co",
                    "invoiceTotal": 10,
                    "currency": "EUR",
                }
            ),
            '<Invoice><InvoiceId>INV-PARTIAL</InvoiceId><Customer>Partial Co</Customer>'
            '<Total currency="EUR">10</Total><Lines /></Invoice>\n',
        ),
    ],
)
def test_json_to_xml_demo_handles_missing_optional_fields(module, stdout_mocks, payload, expected_xml):
    """It uses empty defaults for missing fields and still produces valid XML."""
    mock_write, mock_flush = stdout_mocks

    with patch.object(module, "INPUT_JSON", payload):
        module.json_to_xml_demo()

    mock_write.assert_called_once_with(expected_xml)
    mock_flush.assert_called_once_with()


def test_json_to_xml_demo_invalid_json_raises_and_logs_exception(module):
    """It raises an exception and logs when JSON parsing fails."""
    invalid_json = "{invalid json}"

    with patch.object(module, "INPUT_JSON", invalid_json), patch.object(
        module.logger, "exception"
    ) as mock_exception:
        with pytest.raises(Exception):
            module.json_to_xml_demo()

    mock_exception.assert_called_once_with("Failed in shape 'Parse JSON string to dict'")



def test_json_to_xml_demo_non_dict_json_raises_in_conversion_and_logs(module):
    """It raises and logs when parsed JSON is not a dict and lacks get()."""
    payload = json.dumps([{"sku": "A"}])

    with patch.object(module, "INPUT_JSON", payload), patch.object(
        module.logger, "exception"
    ) as mock_exception:
        with pytest.raises(AttributeError):
            module.json_to_xml_demo()

    mock_exception.assert_called_once_with("Failed in shape 'Convert dict to XML'")



def test_json_to_xml_demo_stdout_write_failure_raises_and_logs(module, sample_invoice_json):
    """It raises and logs when writing XML to stdout fails."""
    with patch.object(module, "INPUT_JSON", sample_invoice_json), patch.object(
        module.sys.stdout, "write", side_effect=OSError("write failed")
    ), patch.object(module.sys.stdout, "flush") as mock_flush, patch.object(
        module.logger, "exception"
    ) as mock_exception:
        with pytest.raises(OSError, match="write failed"):
            module.json_to_xml_demo()

    mock_flush.assert_not_called()
    mock_exception.assert_called_once_with("Failed in shape 'Print XML to stdout'")



def test_json_to_xml_demo_stdout_flush_failure_raises_and_logs(module, sample_invoice_json):
    """It raises and logs when flushing stdout fails after writing XML."""
    with patch.object(module, "INPUT_JSON", sample_invoice_json), patch.object(
        module.sys.stdout, "write"
    ) as mock_write, patch.object(
        module.sys.stdout, "flush", side_effect=OSError("flush failed")
    ), patch.object(module.logger, "exception") as mock_exception:
        with pytest.raises(OSError, match="flush failed"):
            module.json_to_xml_demo()

    mock_write.assert_called_once()
    mock_exception.assert_called_once_with("Failed in shape 'Print XML to stdout'")



def test_json_to_xml_demo_converts_non_string_values_to_strings(module, stdout_mocks):
    """It stringifies non-string and null-like values when building XML attributes and text."""
    mock_write, mock_flush = stdout_mocks
    payload = json.dumps(
        {
            "invoiceId": 12345,
            "customerName": None,
            "invoiceTotal": True,
            "currency": None,
            "lineItems": [
                {"sku": None, "qty": False, "unitPrice": 0},
            ],
        }
    )

    with patch.object(module, "INPUT_JSON", payload):
        module.json_to_xml_demo()

    expected_xml = (
        '<Invoice><InvoiceId>12345</InvoiceId><Customer>None</Customer>'
        '<Total currency="None">True</Total><Lines>'
        '<Line sku="None" qty="False" unitPrice="0" />'
        '</Lines></Invoice>\n'
    )
    mock_write.assert_called_once_with(expected_xml)
    mock_flush.assert_called_once_with()



def test_JsonToXml_demo_wrapper_calls_json_to_xml_demo(module):
    """The wrapper function delegates execution to json_to_xml_demo."""
    with patch.object(module, "json_to_xml_demo") as mock_inner:
        module.JsonToXml_demo()

    mock_inner.assert_called_once_with()
