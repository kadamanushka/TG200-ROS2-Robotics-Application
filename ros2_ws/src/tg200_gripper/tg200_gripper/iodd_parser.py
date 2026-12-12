import json
import logging
import xml.etree.ElementTree as ET
from pathlib import Path

IODD_FILE = "/workspace/iodd/TwoGrip-TG200-IODD1.1.xml"

NS_URI = "http://www.io-link.com/IODD/2010/10"
XSI_URI = "http://www.w3.org/2001/XMLSchema-instance"

NS = {"iodd": NS_URI}

SUPPORTED_VARIABLE_TYPES = {"UIntegerT"}
SUPPORTED_PROCESS_TYPES = {"BooleanT"}


class IODDParser:

    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.root = None
        self.texts = {}

    def load_xml(self):
        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"IODD file not found: {self.file_path}"
            )

        try:
            tree = ET.parse(self.file_path)
        except ET.ParseError as error:
            raise ValueError(
                f"Malformed IODD XML: {error}"
            ) from error

        self.root = tree.getroot()

        if self.root.tag != f"{{{NS_URI}}}IODevice":
            raise ValueError("Invalid IODD root element")

        text_collection = self.root.find(
            ".//iodd:ExternalTextCollection/"
            "iodd:PrimaryLanguage", NS
        )

        if text_collection is not None:
            for element in text_collection.findall("iodd:Text", NS):
                text_id = element.get("id")
                value = element.get("value")

                if text_id and value:
                    self.texts[text_id] = value

    def resolve_text(self, text_id):
        if not text_id:
            return None

        if text_id not in self.texts:
            logging.warning("Unknown IODD text ID: %s", text_id)
            return text_id

        return self.texts[text_id]

    def get_data_type(self, element):
        if element is None:
            return None

        return element.get(f"{{{XSI_URI}}}type")

    def parse_identity(self):
        identity = self.root.find(
            ".//iodd:DeviceIdentity", NS
        )

        if identity is None:
            raise ValueError("DeviceIdentity missing")

        device_name = identity.find("iodd:DeviceName", NS)
        variant = identity.find(
            ".//iodd:DeviceVariant", NS
        )

        return {
            "vendor_id": int(identity.get("vendorId")),
            "vendor_name": identity.get("vendorName"),
            "device_id": int(identity.get("deviceId")),
            "product_id": (
                variant.get("productId")
                if variant is not None else None
            ),
            "device_name": (
                self.resolve_text(device_name.get("textId"))
                if device_name is not None else None
            )
        }

    def parse_variables(self):
        collection = self.root.find(
            ".//iodd:DeviceFunction/"
            "iodd:VariableCollection", NS
        )

        if collection is None:
            raise ValueError("VariableCollection missing")

        variables = {}
        used_indices = set()

        for variable in collection.findall("iodd:Variable", NS):
            variable_id = variable.get("id")
            index = variable.get("index")
            datatype = variable.find("iodd:Datatype", NS)
            name = variable.find("iodd:Name", NS)

            if not variable_id or index is None:
                raise ValueError("Variable missing ID or index")

            index = int(index)

            if index in used_indices:
                raise ValueError(f"Duplicate parameter index: {index}")

            used_indices.add(index)

            data_type = self.get_data_type(datatype)

            if data_type not in SUPPORTED_VARIABLE_TYPES:
                raise ValueError(
                    f"Unsupported parameter datatype: {data_type}"
                )

            access = variable.get("accessRights")

            if access not in ("ro", "wo", "rw"):
                raise ValueError(
                    f"Invalid access rights for {variable_id}: {access}"
                )

            bit_length = int(datatype.get("bitLength"))

            variables[variable_id] = {
                "index": index,
                "name": (
                    self.resolve_text(name.get("textId"))
                    if name is not None else variable_id
                ),
                "access": access,
                "default": (
                    int(variable.get("defaultValue"))
                    if variable.get("defaultValue") is not None
                    else None
                ),
                "bit_length": bit_length,
                "data_type": data_type
            }

        if not variables:
            raise ValueError("No custom variables found")

        return variables

    def parse_process_data(self, direction):
        if direction not in ("input", "output"):
            raise ValueError(f"Invalid direction: {direction}")

        tag = (
            "ProcessDataIn"
            if direction == "input"
            else "ProcessDataOut"
        )

        element = self.root.find(
            f".//iodd:ProcessDataCollection/"
            f"iodd:ProcessData/iodd:{tag}", NS
        )

        if element is None:
            raise ValueError(f"{tag} missing")

        datatype = element.find("iodd:Datatype", NS)

        if self.get_data_type(datatype) != "RecordT":
            raise ValueError(f"{tag} must use RecordT")

        bit_length = int(element.get("bitLength"))
        items = {}
        used_offsets = set()

        for item in datatype.findall("iodd:RecordItem", NS):
            offset = int(item.get("bitOffset"))
            subindex = int(item.get("subindex"))

            if offset < 0 or offset >= bit_length:
                raise ValueError(f"Invalid bit offset: {offset}")

            if offset in used_offsets:
                raise ValueError(f"Duplicate bit offset: {offset}")

            used_offsets.add(offset)

            simple_type = item.find(
                "iodd:SimpleDatatype", NS
            )

            data_type = self.get_data_type(simple_type)

            if data_type not in SUPPORTED_PROCESS_TYPES:
                raise ValueError(
                    f"Unsupported process-data datatype: {data_type}"
                )

            name_element = item.find("iodd:Name", NS)

            name = (
                self.resolve_text(name_element.get("textId"))
                if name_element is not None else f"bit_{offset}"
            )

            items[name] = {
                "subindex": subindex,
                "bit_offset": offset,
                "data_type": data_type
            }

        if not items:
            raise ValueError(f"No RecordItems found in {tag}")

        return {
            "direction": direction,
            "bit_length": bit_length,
            "byte_length": (bit_length + 7) // 8,
            "items": items
        }

    def parse_events(self):
        events = []

        for event in self.root.findall(
            ".//iodd:EventCollection/iodd:Event", NS
        ):
            name = event.find("iodd:Name", NS)

            events.append({
                "code": int(event.get("code")),
                "type": event.get("type"),
                "name": (
                    self.resolve_text(name.get("textId"))
                    if name is not None else None
                )
            })

        return events

    def parse(self):
        self.load_xml()

        return {
            "device": self.parse_identity(),
            "parameters": self.parse_variables(),
            "process_data_input": self.parse_process_data("input"),
            "process_data_output": self.parse_process_data("output"),
            "events": self.parse_events()
        }


def main():
    logging.basicConfig(level=logging.WARNING)

    parser = IODDParser(IODD_FILE)
    result = parser.parse()

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
